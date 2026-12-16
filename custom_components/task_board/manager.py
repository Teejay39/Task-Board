"""Aufgabenverwaltung: Speicherung, Wiederholungen, Aufräumen, Benachrichtigungen."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any
from uuid import uuid4

from dateutil.relativedelta import relativedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_DEFAULT_DUE,
    CONF_LANGUAGE,
    CONF_LEAD_DAYS,
    CONF_NOTIFY,
    CONF_NOTIFY_ASSIGN,
    CONF_NOTIFY_DONE,
    CONF_PERSONS,
    CONF_REMIND_DUE_DAY,
    CONF_REMIND_OVERDUE,
    CONF_REMINDER_TIME,
    CONF_RETENTION_DAYS,
    DEFAULT_DUE,
    DEFAULT_LANGUAGE,
    DEFAULT_LEAD_DAYS,
    DEFAULT_REMINDER_TIME,
    DEFAULT_RETENTION_DAYS,
    DOMAIN,
    DUE_OFFSETS,
    EVENT_REMINDER,
    SIGNAL_UPDATED,
    STORAGE_VERSION,
)
from .i18n import format_date, message, resolve_language

_LOGGER = logging.getLogger(__name__)

REPEAT_UNITS = {"day": "days", "week": "weeks", "month": "months"}

TASK_DEFAULTS: dict[str, Any] = {
    "title": "",
    "due": None,  # "YYYY-MM-DD" oder "YYYY-MM-DDTHH:MM"
    "assignees": [],
    "done": False,
    "done_at": None,
    "created": None,
    "created_by": None,  # person.* der Person, die die Aufgabe angelegt hat
    "notified": False,  # Vorab-Erinnerung gesendet
    "notified_due": False,  # Erinnerung am Fälligkeitstag gesendet
    "last_overdue": None,  # Datum der letzten Überfällig-Meldung
    "repeat": None,  # {"unit": "day|week|month", "every": n}
    "next_id": None,  # Folgeaufgabe, die beim Erledigen erzeugt wurde
}


def _clean_repeat(value: Any) -> dict[str, Any] | None:
    if not isinstance(value, dict) or value.get("unit") not in REPEAT_UNITS:
        return None
    try:
        every = int(value.get("every", 1))
    except (TypeError, ValueError):
        return None
    return {"unit": value["unit"], "every": max(1, min(every, 365))}


def _normalize(raw: dict[str, Any]) -> dict[str, Any]:
    """Fehlende Felder ergänzen (ältere Versionen) und Typen absichern."""
    task = {k: (list(v) if isinstance(v, list) else v) for k, v in TASK_DEFAULTS.items()}
    task["id"] = str(raw.get("id") or uuid4().hex[:12])
    for key in TASK_DEFAULTS:
        if key in raw:
            task[key] = raw[key]
    task["title"] = str(task["title"])[:200]
    task["assignees"] = [str(a) for a in task["assignees"] if isinstance(a, str)]
    task["repeat"] = _clean_repeat(task["repeat"])
    task["created"] = task["created"] or dt_util.now().isoformat()
    return task


class TaskManager:
    """Hält alle Aufgaben und kümmert sich um Wiederholungen, Aufräumen und Erinnerungen."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._store: Store = Store(hass, STORAGE_VERSION, DOMAIN)
        self.tasks: dict[str, dict[str, Any]] = {}

    # ---------- Einstellungen (live aus den Optionen) ----------
    def _opt(self, key: str, default: Any) -> Any:
        return self.entry.options.get(key, default)

    @property
    def language(self) -> str:
        return resolve_language(self.hass, self._opt(CONF_LANGUAGE, DEFAULT_LANGUAGE))

    @property
    def retention_days(self) -> int:
        return int(self._opt(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS))

    @property
    def lead_days(self) -> int:
        return int(self._opt(CONF_LEAD_DAYS, DEFAULT_LEAD_DAYS))

    @property
    def reminder_time(self):
        raw = self._opt(CONF_REMINDER_TIME, DEFAULT_REMINDER_TIME)
        return dt_util.parse_time(raw) or dt_util.parse_time(DEFAULT_REMINDER_TIME)

    # ---------- Personen ----------
    def person_ids(self) -> list[str]:
        selected = self._opt(CONF_PERSONS, [])
        if selected:
            return list(selected)
        return [s.entity_id for s in self.hass.states.async_all("person")]

    def person_name(self, person_id: str | None) -> str | None:
        if not person_id:
            return None
        state = self.hass.states.get(person_id)
        return state.name if state else person_id

    # ---------- Laden / Speichern ----------
    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.tasks = {}
        for raw in data.get("tasks", []):
            task = _normalize(raw)
            self.tasks[task["id"]] = task

    def _data_to_save(self) -> dict[str, Any]:
        return {"tasks": list(self.tasks.values())}

    @callback
    def _changed(self) -> None:
        self._store.async_delay_save(self._data_to_save, 1)
        async_dispatcher_send(self.hass, SIGNAL_UPDATED)

    async def async_flush(self) -> None:
        await self._store.async_save(self._data_to_save())

    def snapshot(self) -> dict[str, Any]:
        return {
            "tasks": list(self.tasks.values()),
            "retention_days": self.retention_days,
            "persons": list(self._opt(CONF_PERSONS, [])),
            "language": self._opt(CONF_LANGUAGE, DEFAULT_LANGUAGE),
            "default_due_days": DUE_OFFSETS.get(self._opt(CONF_DEFAULT_DUE, DEFAULT_DUE), 1),
        }

    # ---------- Auswertungen (für Sensoren) ----------
    @staticmethod
    def _due_date(task: dict[str, Any]):
        return dt_util.parse_date(task["due"][:10]) if task.get("due") else None

    def open_tasks(self, person_id: str | None = None) -> list[dict[str, Any]]:
        return [
            t
            for t in self.tasks.values()
            if not t["done"] and (person_id is None or person_id in t["assignees"])
        ]

    def overdue_tasks(self, person_id: str | None = None) -> list[dict[str, Any]]:
        today = dt_util.now().date()
        return [
            t
            for t in self.open_tasks(person_id)
            if (due := self._due_date(t)) is not None and due < today
        ]

    # ---------- CRUD ----------
    def _create(self, title, due, assignees, repeat, created_by) -> dict[str, Any]:
        task = _normalize(
            {
                "title": title.strip(),
                "due": due or None,
                "assignees": list(assignees or []),
                "repeat": repeat,
                "created_by": created_by,
            }
        )
        self.tasks[task["id"]] = task
        return task

    @callback
    def add(self, title, due=None, assignees=None, repeat=None, actor=None) -> dict[str, Any]:
        task = self._create(title, due, assignees, repeat, actor)
        self._changed()
        self._notify_assigned(task, task["assignees"], actor)
        return task

    @callback
    def update(self, task_id: str, actor: str | None = None, **fields: Any) -> bool:
        task = self.tasks.get(task_id)
        if task is None:
            return False
        before = set(task["assignees"])
        for key in ("title", "due", "assignees", "repeat"):
            if key not in fields:
                continue
            value = fields[key]
            if key == "title":
                value = value.strip()
            if key == "repeat":
                value = _clean_repeat(value)
            if value != task[key]:
                task[key] = value
                if key in ("due", "assignees"):  # Erinnerungen neu planen
                    task["notified"] = task["notified_due"] = False
                    task["last_overdue"] = None
        added = [p for p in task["assignees"] if p not in before]
        self._changed()
        if added:
            self._notify_assigned(task, added, actor)
        return True

    @callback
    def set_done(self, task_id: str, done: bool, actor: str | None = None) -> bool:
        task = self.tasks.get(task_id)
        if task is None:
            return False
        if task["done"] == done:
            return True
        task["done"] = done
        if done:
            task["done_at"] = dt_util.now().isoformat()
            if task["repeat"] and not task["next_id"]:
                follow_up = self._create(
                    task["title"], self._next_due(task), task["assignees"], task["repeat"], task["created_by"]
                )
                task["next_id"] = follow_up["id"]
            self._notify_done(task, actor)
        else:
            task["done_at"] = None
            follow_up = self.tasks.get(task["next_id"] or "")
            if follow_up and not follow_up["done"]:
                del self.tasks[follow_up["id"]]
            task["next_id"] = None
        self._changed()
        return True

    @callback
    def delete(self, task_id: str) -> bool:
        if self.tasks.pop(task_id, None) is None:
            return False
        self._changed()
        return True

    @callback
    def restore(self, raw: dict[str, Any]) -> bool:
        """Gelöschte Aufgabe wiederherstellen (Rückgängig)."""
        task = _normalize(raw)
        if task["id"] in self.tasks:
            return False
        self.tasks[task["id"]] = task
        self._changed()
        return True

    def _next_due(self, task: dict[str, Any]) -> str:
        """Nächster Termin einer wiederkehrenden Aufgabe (nie in der Vergangenheit)."""
        repeat = task["repeat"]
        step = relativedelta(**{REPEAT_UNITS[repeat["unit"]]: repeat["every"]})
        today = dt_util.now().date()
        nxt = (self._due_date(task) or today) + step
        for _ in range(1000):
            if nxt >= today:
                break
            nxt += step
        time_part = task["due"][10:] if task.get("due") and len(task["due"]) > 10 else ""
        return nxt.isoformat() + time_part

    # ---------- Benachrichtigungen ----------
    async def _async_notify(self, person_ids, title: str, text: str, task_id: str) -> None:
        targets: dict[str, str] = self._opt(CONF_NOTIFY, {})
        for person_id in person_ids:
            service = (targets.get(person_id) or "").removeprefix("notify.")
            if not service:
                continue
            try:
                await self.hass.services.async_call(
                    "notify",
                    service,
                    {"title": title, "message": text, "data": {"tag": f"{DOMAIN}_{task_id}"}},
                    blocking=True,
                )
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Benachrichtigung an %s (%s) fehlgeschlagen", person_id, service)

    def _notify_assigned(self, task, persons, actor) -> None:
        if not self._opt(CONF_NOTIFY_ASSIGN, True):
            return
        recipients = [p for p in persons if p != actor]
        if not recipients:
            return
        lang, who = self.language, self.person_name(actor)
        text = (
            message(lang, "assigned", who=who, title=task["title"])
            if who
            else message(lang, "assigned_anon", title=task["title"])
        )
        self.hass.async_create_task(
            self._async_notify(recipients, message(lang, "assigned_title"), text, task["id"])
        )

    def _notify_done(self, task, actor) -> None:
        creator = task.get("created_by")
        if not self._opt(CONF_NOTIFY_DONE, True) or not creator or creator == actor:
            return
        lang, who = self.language, self.person_name(actor)
        text = (
            message(lang, "done", who=who, title=task["title"])
            if who
            else message(lang, "done_anon", title=task["title"])
        )
        self.hass.async_create_task(
            self._async_notify([creator], message(lang, "done_title"), text, task["id"])
        )

    async def _async_remind(self, task, due_date, today, kind: str) -> None:
        lang = self.language
        if kind == "overdue":
            days = (today - due_date).days
            title = message(lang, "overdue_title")
            text = message(lang, "overdue_1" if days == 1 else "overdue_n", title=task["title"], days=days)
        else:
            delta = (due_date - today).days
            title = message(lang, "reminder_title")
            key = "due_today" if delta == 0 else "due_tomorrow" if delta == 1 else "due_on"
            text = message(lang, key, title=task["title"], date=format_date(lang, due_date))
        await self._async_notify(task["assignees"], title, text, task["id"])
        self.hass.bus.async_fire(
            EVENT_REMINDER,
            {
                "task_id": task["id"],
                "title": task["title"],
                "due": task["due"],
                "assignees": task["assignees"],
                "kind": kind,
            },
        )

    # ---------- Hintergrundarbeit (alle 15 Minuten) ----------
    async def async_maintenance(self, _now: datetime | None = None) -> None:
        now = dt_util.now()
        today = now.date()
        changed = False

        def at_reminder_time(day) -> datetime:
            return datetime.combine(day, self.reminder_time, tzinfo=dt_util.DEFAULT_TIME_ZONE)

        # 1) Erledigte Aufgaben nach X Tagen entfernen
        cutoff = now - timedelta(days=self.retention_days)
        for task_id, task in list(self.tasks.items()):
            done_at = dt_util.parse_datetime(task["done_at"]) if task.get("done_at") else None
            if task["done"] and done_at and done_at <= cutoff:
                del self.tasks[task_id]
                changed = True

        # 2) Erinnerungen
        for task in list(self.tasks.values()):
            due_date = self._due_date(task)
            if task["done"] or due_date is None or not task["assignees"]:
                continue

            # Vorab-Erinnerung (z. B. 1 Tag vorher)
            if not task["notified"] and due_date >= today:
                if at_reminder_time(due_date - timedelta(days=self.lead_days)) <= now:
                    await self._async_remind(task, due_date, today, "reminder")
                    task["notified"] = True
                    if due_date == today:
                        task["notified_due"] = True  # nicht gleich noch einmal
                    changed = True

            # Zusätzlich am Fälligkeitstag selbst
            if (
                self._opt(CONF_REMIND_DUE_DAY, False)
                and self.lead_days > 0
                and not task["notified_due"]
                and due_date == today
                and at_reminder_time(today) <= now
            ):
                await self._async_remind(task, due_date, today, "reminder")
                task["notified_due"] = True
                changed = True

            # Täglich, solange überfällig
            if (
                self._opt(CONF_REMIND_OVERDUE, False)
                and due_date < today
                and task["last_overdue"] != today.isoformat()
                and at_reminder_time(today) <= now
            ):
                await self._async_remind(task, due_date, today, "overdue")
                task["last_overdue"] = today.isoformat()
                changed = True

        if changed:
            self._changed()
        else:
            async_dispatcher_send(self.hass, SIGNAL_UPDATED)  # Sensoren/Karten für neuen Tag auffrischen

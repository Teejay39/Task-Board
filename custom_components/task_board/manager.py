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
from .i18n import action_labels, build_notification, resolve_language

_LOGGER = logging.getLogger(__name__)

REPEAT_UNITS = {"day": "days", "week": "weeks", "month": "months"}
PRIORITIES = ("low", "normal", "high")
ACTION_KINDS = ("due", "overdue", "assigned", "snooze")  # Benachrichtigungen mit Knöpfen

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
    "notes": "",
    "priority": "normal",  # low | normal | high
    "category": "",
    "done_by": None,  # person.*, die die Aufgabe erledigt hat
    "snooze_until": None,  # ISO-Zeit einer verschobenen Erinnerung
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
    task["notes"] = str(task["notes"] or "")[:500]
    task["category"] = str(task["category"] or "").strip()[:40]
    if task["priority"] not in PRIORITIES:
        task["priority"] = "normal"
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
    def _create(
        self, title, due, assignees, repeat, created_by, notes="", priority="normal", category=""
    ) -> dict[str, Any]:
        task = _normalize(
            {
                "title": title.strip(),
                "due": due or None,
                "assignees": list(assignees or []),
                "repeat": repeat,
                "created_by": created_by,
                "notes": notes,
                "priority": priority,
                "category": category,
            }
        )
        self.tasks[task["id"]] = task
        return task

    @callback
    def add(
        self, title, due=None, assignees=None, repeat=None, actor=None, notes="", priority="normal", category=""
    ) -> dict[str, Any]:
        task = self._create(title, due, assignees, repeat, actor, notes, priority, category)
        self._changed()
        self._notify_assigned(task, task["assignees"], actor)
        return task

    @callback
    def update(self, task_id: str, actor: str | None = None, **fields: Any) -> bool:
        task = self.tasks.get(task_id)
        if task is None:
            return False
        before = set(task["assignees"])
        for key in ("title", "due", "assignees", "repeat", "notes", "priority", "category"):
            if key not in fields:
                continue
            value = fields[key]
            if key == "title":
                value = value.strip()
            elif key == "repeat":
                value = _clean_repeat(value)
            elif key == "notes":
                value = str(value or "")[:500]
            elif key == "category":
                value = str(value or "").strip()[:40]
            elif key == "priority" and value not in PRIORITIES:
                continue
            if value != task[key]:
                task[key] = value
                if key in ("due", "assignees"):  # Erinnerungen neu planen
                    task["notified"] = task["notified_due"] = False
                    task["last_overdue"] = task["snooze_until"] = None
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
            task["done_by"] = actor
            task["snooze_until"] = None
            if task["repeat"] and not task["next_id"]:
                follow_up = self._create(
                    task["title"],
                    self._next_due(task),
                    task["assignees"],
                    task["repeat"],
                    task["created_by"],
                    task["notes"],
                    task["priority"],
                    task["category"],
                )
                task["next_id"] = follow_up["id"]
            self._notify_done(task, actor)
            self.hass.async_create_task(self._async_clear(task))  # alte Meldungen vom Handy entfernen
        else:
            task["done_at"] = task["done_by"] = None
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
    async def _async_notify(self, person_ids, task: dict[str, Any], kind: str, **ctx: Any) -> None:
        """Pro Empfänger eine Nachricht bauen (z. B. „Zusammen mit …“) und verschicken."""
        targets: dict[str, str] = self._opt(CONF_NOTIFY, {})
        lang = self.language
        for person_id in person_ids:
            service = (targets.get(person_id) or "").removeprefix("notify.")
            if not service:
                continue
            others = [self.person_name(p) or p for p in task["assignees"] if p != person_id]
            title, text = build_notification(lang, kind, task, others=others, **ctx)
            data: dict[str, Any] = {"tag": f"{DOMAIN}_{task['id']}"}
            if service.startswith("mobile_app_"):
                data.update(
                    {
                        "group": DOMAIN,  # Android: Meldungen bündeln
                        "channel": "Task Board",
                        "color": "#0E8F6B",
                        "notification_icon": "mdi:clipboard-check-outline",
                        "push": {"thread-id": DOMAIN},  # iOS: Meldungen bündeln
                    }
                )
                if task["priority"] == "high":  # sofort zustellen
                    data.update({"ttl": 0, "priority": "high"})
                if kind in ACTION_KINDS:
                    done_label, snooze_label = action_labels(lang)
                    data["actions"] = [
                        {"action": f"TB_DONE:{task['id']}:{person_id}", "title": done_label},
                        {"action": f"TB_SNOOZE:{task['id']}:{person_id}", "title": snooze_label},
                    ]
            try:
                await self.hass.services.async_call(
                    "notify",
                    service,
                    {"title": title, "message": text, "data": data},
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
        self.hass.async_create_task(
            self._async_notify(recipients, task, "assigned", who=self.person_name(actor))
        )

    def _notify_done(self, task, actor) -> None:
        creator = task.get("created_by")
        if not self._opt(CONF_NOTIFY_DONE, True) or not creator or creator == actor:
            return
        self.hass.async_create_task(
            self._async_notify([creator], task, "done", who=self.person_name(actor))
        )

    async def _async_remind(self, task, due_date, today, kind: str) -> None:  # due_date darf None sein (snooze)
        if kind == "overdue":
            await self._async_notify(task["assignees"], task, "overdue", days=(today - due_date).days)
        elif kind == "snooze":
            await self._async_notify(task["assignees"], task, "snooze")
        else:
            await self._async_notify(task["assignees"], task, "due", today=today)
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

    async def _async_clear(self, task: dict[str, Any]) -> None:
        """Erledigt: Meldungen zu dieser Aufgabe auf den Handys entfernen."""
        targets: dict[str, str] = self._opt(CONF_NOTIFY, {})
        for person_id in task["assignees"]:
            service = (targets.get(person_id) or "").removeprefix("notify.")
            if not service.startswith("mobile_app_"):
                continue
            try:
                await self.hass.services.async_call(
                    "notify",
                    service,
                    {"message": "clear_notification", "data": {"tag": f"{DOMAIN}_{task['id']}"}},
                    blocking=True,
                )
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Meldung konnte nicht entfernt werden (%s)", service, exc_info=True)

    # ---------- Knöpfe in der Benachrichtigung ----------
    @callback
    def snooze(self, task_id: str) -> bool:
        """Erinnerung auf morgen zur eingestellten Uhrzeit verschieben."""
        task = self.tasks.get(task_id)
        if task is None or task["done"]:
            return False
        now = dt_util.now()
        tomorrow = now.date() + timedelta(days=1)
        target = datetime.combine(tomorrow, self.reminder_time, tzinfo=dt_util.DEFAULT_TIME_ZONE)
        task["snooze_until"] = target.isoformat()
        task["notified"] = task["notified_due"] = True  # heute nichts mehr
        task["last_overdue"] = tomorrow.isoformat()  # und morgen nicht doppelt
        self._changed()
        return True

    @callback
    def handle_action_event(self, event) -> None:
        """Companion-App: Knopf „Erledigt“ oder „Morgen erinnern“ in einer Meldung."""
        action = str(event.data.get("action", ""))
        if not action.startswith("TB_"):
            return
        parts = action.split(":", 2)
        if len(parts) != 3:
            return
        kind, task_id, person_id = parts
        if kind == "TB_DONE":
            self.set_done(task_id, True, person_id)
        elif kind == "TB_SNOOZE":
            self.snooze(task_id)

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

        # 1b) Verschobene Erinnerungen („Morgen erinnern“)
        for task in list(self.tasks.values()):
            until = dt_util.parse_datetime(task["snooze_until"]) if task.get("snooze_until") else None
            if until is None:
                continue
            if task["done"]:
                task["snooze_until"] = None
                changed = True
            elif until <= now:
                task["snooze_until"] = None
                changed = True
                if task["assignees"]:
                    await self._async_remind(task, self._due_date(task), today, "snooze")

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

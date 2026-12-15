"""Aufgabenverwaltung: Speicherung, Aufräumen, Erinnerungen."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Callable
from uuid import uuid4

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_LEAD_DAYS,
    CONF_NOTIFY,
    CONF_PERSONS,
    CONF_REMINDER_TIME,
    CONF_RETENTION_DAYS,
    DEFAULT_LEAD_DAYS,
    DEFAULT_REMINDER_TIME,
    DEFAULT_RETENTION_DAYS,
    DOMAIN,
    EVENT_REMINDER,
    STORAGE_VERSION,
)

_LOGGER = logging.getLogger(__name__)


class TaskManager:
    """Hält alle Aufgaben und kümmert sich um Aufräumen und Erinnerungen."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._store: Store = Store(hass, STORAGE_VERSION, DOMAIN)
        self.tasks: dict[str, dict[str, Any]] = {}
        self._listeners: list[Callable[[dict[str, Any]], None]] = []

    # ---------- Einstellungen (werden live aus den Optionen gelesen) ----------
    @property
    def retention_days(self) -> int:
        return int(self.entry.options.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS))

    @property
    def lead_days(self) -> int:
        return int(self.entry.options.get(CONF_LEAD_DAYS, DEFAULT_LEAD_DAYS))

    @property
    def reminder_time(self):
        raw = self.entry.options.get(CONF_REMINDER_TIME, DEFAULT_REMINDER_TIME)
        return dt_util.parse_time(raw) or dt_util.parse_time(DEFAULT_REMINDER_TIME)

    # ---------- Laden / Speichern ----------
    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.tasks = {t["id"]: t for t in data.get("tasks", [])}

    def _data_to_save(self) -> dict[str, Any]:
        return {"tasks": list(self.tasks.values())}

    @callback
    def _changed(self) -> None:
        self._store.async_delay_save(self._data_to_save, 1)
        payload = self.snapshot()
        for listener in list(self._listeners):
            listener(payload)

    async def async_flush(self) -> None:
        await self._store.async_save(self._data_to_save())

    # ---------- Abo für die Karte ----------
    def snapshot(self) -> dict[str, Any]:
        return {
            "tasks": list(self.tasks.values()),
            "retention_days": self.retention_days,
            "persons": list(self.entry.options.get(CONF_PERSONS, [])),
        }

    @callback
    def push_update(self) -> None:
        """Aktuellen Stand (z. B. nach Änderung der Optionen) an alle Karten senden."""
        payload = self.snapshot()
        for listener in list(self._listeners):
            listener(payload)

    @callback
    def subscribe(self, listener: Callable[[dict[str, Any]], None]) -> Callable[[], None]:
        self._listeners.append(listener)

        @callback
        def unsubscribe() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return unsubscribe

    # ---------- CRUD ----------
    @callback
    def add(self, title: str, due: str | None, assignees: list[str]) -> dict[str, Any]:
        task = {
            "id": uuid4().hex[:12],
            "title": title.strip(),
            "due": due or None,
            "assignees": list(assignees or []),
            "done": False,
            "done_at": None,
            "created": dt_util.now().isoformat(),
            "notified": False,
        }
        self.tasks[task["id"]] = task
        self._changed()
        return task

    @callback
    def update(self, task_id: str, **fields: Any) -> bool:
        task = self.tasks.get(task_id)
        if task is None:
            return False
        for key in ("title", "due", "assignees"):
            if key in fields and fields[key] != task[key]:
                task[key] = fields[key].strip() if key == "title" else fields[key]
                if key in ("due", "assignees"):
                    task["notified"] = False  # Erinnerung neu planen
        self._changed()
        return True

    @callback
    def set_done(self, task_id: str, done: bool) -> bool:
        task = self.tasks.get(task_id)
        if task is None:
            return False
        task["done"] = done
        task["done_at"] = dt_util.now().isoformat() if done else None
        self._changed()
        return True

    @callback
    def delete(self, task_id: str) -> bool:
        if self.tasks.pop(task_id, None) is None:
            return False
        self._changed()
        return True

    # ---------- Hintergrundarbeit: Aufräumen + Erinnern ----------
    async def async_maintenance(self, _now: datetime | None = None) -> None:
        now = dt_util.now()
        changed = False

        # 1) Erledigte Aufgaben nach X Tagen entfernen
        cutoff = now - timedelta(days=self.retention_days)
        for task_id, task in list(self.tasks.items()):
            done_at = dt_util.parse_datetime(task["done_at"]) if task.get("done_at") else None
            if task["done"] and done_at and done_at <= cutoff:
                del self.tasks[task_id]
                changed = True

        # 2) Erinnerungen versenden
        for task in self.tasks.values():
            if task["done"] or task["notified"] or not task["due"] or not task["assignees"]:
                continue
            due_date = dt_util.parse_date(task["due"][:10])
            if due_date is None:
                continue
            remind_at = datetime.combine(
                due_date - timedelta(days=self.lead_days),
                self.reminder_time,
                tzinfo=dt_util.DEFAULT_TIME_ZONE,
            )
            if remind_at <= now and due_date >= now.date():
                await self._async_send_reminder(task, due_date, now.date())
                task["notified"] = True
                changed = True

        if changed:
            self._changed()

    async def _async_send_reminder(self, task: dict[str, Any], due_date, today) -> None:
        delta = (due_date - today).days
        when = "heute" if delta == 0 else "morgen" if delta == 1 else f"am {due_date:%d.%m.%Y}"
        message = f"„{task['title']}“ ist {when} fällig."
        targets: dict[str, str] = self.entry.options.get(CONF_NOTIFY, {})

        for person_id in task["assignees"]:
            service = (targets.get(person_id) or "").removeprefix("notify.")
            if not service:
                continue
            try:
                await self.hass.services.async_call(
                    "notify",
                    service,
                    {
                        "title": "Aufgabe bald fällig",
                        "message": message,
                        "data": {"tag": f"{DOMAIN}_{task['id']}"},
                    },
                    blocking=True,
                )
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Benachrichtigung an %s (%s) fehlgeschlagen", person_id, service)

        # Zusätzlich ein Event, falls du eigene Automationen bauen willst
        self.hass.bus.async_fire(
            EVENT_REMINDER,
            {"task_id": task["id"], "title": task["title"], "due": task["due"], "assignees": task["assignees"]},
        )

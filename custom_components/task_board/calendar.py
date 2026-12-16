"""Kalender: offene Aufgaben mit Fälligkeit als Termine (Ganztägig oder mit Uhrzeit)."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DEFAULT_LIST, DOMAIN, SIGNAL_UPDATED
from .manager import TaskManager
from .todo import due_from_task

TIMED_LENGTH = timedelta(minutes=30)


def task_to_event(task: dict[str, Any], names: list[str], list_name: str | None = None) -> CalendarEvent | None:
    """Aufgabe -> Termin. Ohne Fälligkeit gibt es keinen Termin."""
    due = due_from_task(task.get("due"))
    if due is None:
        return None
    if isinstance(due, datetime):
        start, end = due, due + TIMED_LENGTH
    else:
        start, end = due, due + timedelta(days=1)
    lines = []
    if list_name:
        lines.append(list_name)
    if names:
        lines.append(", ".join(names))
    if task.get("notes"):
        lines.append(task["notes"])
    return CalendarEvent(
        start=start,
        end=end,
        summary=task["title"],
        description="\n".join(lines) or None,
        uid=task["id"],
    )


def _bounds(event: CalendarEvent) -> tuple[datetime, datetime]:
    """Beginn und Ende als zeitzonenbehaftete datetime (Ganztägige = lokale Mitternacht)."""
    def to_dt(value: date | datetime) -> datetime:
        if isinstance(value, datetime):
            return value
        return datetime.combine(value, datetime.min.time(), tzinfo=dt_util.DEFAULT_TIME_ZONE)

    return to_dt(event.start), to_dt(event.end)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([TaskBoardCalendar(hass.data[DOMAIN], entry)])


class TaskBoardCalendar(CalendarEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "tasks"
    _attr_icon = "mdi:calendar-check-outline"

    def __init__(self, mgr: TaskManager, entry: ConfigEntry) -> None:
        self._mgr = mgr
        self._attr_unique_id = f"{entry.entry_id}_calendar"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Task Board",
            entry_type=DeviceEntryType.SERVICE,
        )

    def _events(self) -> list[CalendarEvent]:
        events = []
        for task in self._mgr.open_tasks():
            list_id = self._mgr.list_of(task)
            event = task_to_event(
                task,
                [self._mgr.person_name(p) or p for p in task["assignees"]],
                self._mgr.list_name(list_id) if list_id != DEFAULT_LIST else None,
            )
            if event is not None:
                events.append(event)
        events.sort(key=lambda e: _bounds(e)[0])
        return events

    @property
    def event(self) -> CalendarEvent | None:
        """Laufender oder nächster Termin."""
        now = dt_util.now()
        return next((e for e in self._events() if _bounds(e)[1] > now), None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        result = []
        for event in self._events():
            begin, end = _bounds(event)
            if begin < end_date and end > start_date:
                result.append(event)
        return result

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_UPDATED, self.async_write_ha_state)
        )

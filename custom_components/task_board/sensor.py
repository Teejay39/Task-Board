"""Sensoren: offene und überfällige Aufgaben (gesamt und pro Person)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, SIGNAL_UPDATED
from .manager import TaskManager

MAX_LISTED = 20


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    mgr: TaskManager = hass.data[DOMAIN]
    entities: list[TaskSensor] = [
        TaskSensor(mgr, entry, "open", overdue=False),
        TaskSensor(mgr, entry, "overdue", overdue=True),
    ]
    for person_id in mgr.person_ids():
        entities.append(TaskSensor(mgr, entry, "person_open", overdue=False, person_id=person_id))
    entities.append(DoneSensor(mgr, entry, None))
    for person_id in mgr.person_ids():
        entities.append(DoneSensor(mgr, entry, person_id))
    async_add_entities(entities)


class TaskSensor(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self, mgr: TaskManager, entry: ConfigEntry, key: str, overdue: bool, person_id: str | None = None
    ) -> None:
        self._mgr = mgr
        self._overdue = overdue
        self._person_id = person_id
        suffix = f"_{person_id}" if person_id else ""
        self._attr_unique_id = f"{entry.entry_id}_{key}{suffix}"
        self._attr_translation_key = key
        self._attr_icon = "mdi:clipboard-alert-outline" if overdue else "mdi:clipboard-list-outline"
        if person_id:
            self._attr_translation_placeholders = {"person": mgr.person_name(person_id) or person_id}
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Task Board",
            entry_type=DeviceEntryType.SERVICE,
        )

    def _tasks(self) -> list[dict[str, Any]]:
        if self._overdue:
            return self._mgr.overdue_tasks(self._person_id)
        return self._mgr.open_tasks(self._person_id)

    @property
    def native_value(self) -> int:
        return len(self._tasks())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        tasks = sorted(self._tasks(), key=lambda t: t["due"] or "9999")[:MAX_LISTED]
        return {
            "tasks": [
                {
                    "title": t["title"],
                    "due": t["due"],
                    "assignees": [self._mgr.person_name(a) for a in t["assignees"]],
                }
                for t in tasks
            ]
        }

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_UPDATED, self.async_write_ha_state)
        )


class DoneSensor(SensorEntity):
    """Erledigte Aufgaben der letzten 7 Tage (zusätzlich als Attribute: 30 / 365 Tage)."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:check-all"

    def __init__(self, mgr: TaskManager, entry: ConfigEntry, person_id: str | None) -> None:
        self._mgr = mgr
        self._person_id = person_id
        self._attr_unique_id = f"{entry.entry_id}_done_{person_id or 'all'}"
        self._attr_translation_key = "done_person" if person_id else "done"
        if person_id:
            self._attr_translation_placeholders = {"person": mgr.person_name(person_id) or person_id}
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Task Board",
            entry_type=DeviceEntryType.SERVICE,
        )

    def _stats(self) -> dict[str, int]:
        stats = self._mgr.stats()
        if self._person_id is None:
            return stats["all"]
        return stats["persons"].get(self._person_id, {"week": 0, "month": 0, "year": 0})

    @property
    def native_value(self) -> int:
        return self._stats()["week"]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        stats = self._stats()
        return {"last_30_days": stats["month"], "last_365_days": stats["year"]}

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_UPDATED, self.async_write_ha_state)
        )

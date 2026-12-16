"""To-do-Liste: alle Aufgaben als Home-Assistant-Liste (für Sprachassistenten, Einkaufslisten-Karte usw.)."""
from __future__ import annotations

from datetime import date, datetime
from typing import Any

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DEFAULT_LIST, DOMAIN, SIGNAL_UPDATED
from .manager import TaskManager


_COMPLETED = getattr(TodoItemStatus, "COMPLETED", None) or getattr(TodoItemStatus, "COMPLETE")


def _feature(*names: str) -> TodoListEntityFeature:
    """Feature-Flag unter einem der bekannten Namen suchen (Namen änderten sich zwischen HA-Versionen)."""
    for name in names:
        flag = getattr(TodoListEntityFeature, name, None)
        if flag is not None:
            return flag
    return TodoListEntityFeature(0)


FEATURES = (
    TodoListEntityFeature.CREATE_TODO_ITEM
    | TodoListEntityFeature.DELETE_TODO_ITEM
    | TodoListEntityFeature.UPDATE_TODO_ITEM
    | _feature("SET_DUE_DATE_ON_ITEM", "DUE_DATE")
    | _feature("SET_DUE_DATETIME_ON_ITEM", "DUE_DATETIME")
    | _feature("SET_DESCRIPTION_ON_ITEM", "DESCRIPTION")
)


def due_to_task(value: date | datetime | None) -> str | None:
    """Fälligkeit der To-do-Liste -> Format der Aufgabe („YYYY-MM-DD“ bzw. „YYYY-MM-DDTHH:MM“)."""
    if value is None:
        return None
    if isinstance(value, datetime):
        local = dt_util.as_local(value) if value.tzinfo else value
        return local.strftime("%Y-%m-%dT%H:%M")
    return value.isoformat()


def due_from_task(value: str | None) -> date | datetime | None:
    """Fälligkeit der Aufgabe -> date oder zeitzonenbehaftetes datetime."""
    if not value:
        return None
    if len(value) > 10:
        parsed = dt_util.parse_datetime(value)
        if parsed is not None:
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt_util.DEFAULT_TIME_ZONE)
    return dt_util.parse_date(value[:10])


def task_to_item(task: dict[str, Any]) -> TodoItem:
    return TodoItem(
        uid=task["id"],
        summary=task["title"],
        status=_COMPLETED if task["done"] else TodoItemStatus.NEEDS_ACTION,
        due=due_from_task(task["due"]),
        description=task["notes"] or None,
    )


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    mgr: TaskManager = hass.data[DOMAIN]
    lists = mgr.list_defs()
    entities = [TaskBoardTodo(mgr, entry, item) for item in lists]
    # Entitäten von Listen, die es nicht mehr gibt, aus der Registry entfernen
    valid = {entity.unique_id for entity in entities}
    registry = er.async_get(hass)
    for entry_ in er.async_entries_for_config_entry(registry, entry.entry_id):
        if entry_.domain == "todo" and entry_.unique_id not in valid:
            registry.async_remove(entry_.entity_id)
    async_add_entities(entities)


class TaskBoardTodo(TodoListEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_icon = "mdi:clipboard-check-outline"
    _attr_supported_features = FEATURES

    def __init__(self, mgr: TaskManager, entry: ConfigEntry, list_def: dict[str, str]) -> None:
        self._mgr = mgr
        self._list_id = list_def["id"]
        if self._list_id == DEFAULT_LIST:
            self._attr_translation_key = "tasks"  # Name kommt aus den Übersetzungen
            self._attr_unique_id = f"{entry.entry_id}_todo"  # wie bisher, damit nichts verloren geht
        else:
            self._attr_name = list_def["name"]
            self._attr_unique_id = f"{entry.entry_id}_todo_{self._list_id}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Task Board",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def todo_items(self) -> list[TodoItem]:
        tasks = sorted(self._mgr.tasks_of_list(self._list_id), key=lambda t: (t["done"], t["due"] or "9999", t["created"]))
        return [task_to_item(t) for t in tasks]

    async def async_create_todo_item(self, item: TodoItem) -> None:
        self._mgr.add(
            item.summary or "", due_to_task(item.due), notes=item.description or "", list_id=self._list_id
        )

    async def async_update_todo_item(self, item: TodoItem) -> None:
        task = self._mgr.tasks.get(item.uid or "")
        if task is None or self._mgr.list_of(task) != self._list_id:
            return
        fields: dict[str, Any] = {"title": item.summary or task["title"], "due": due_to_task(item.due)}
        if item.description is not None or task["notes"]:
            fields["notes"] = item.description or ""
        self._mgr.update(task["id"], **fields)
        self._mgr.set_done(task["id"], item.status == _COMPLETED)

    async def async_delete_todo_items(self, uids: list[str]) -> None:
        for uid in uids:
            task = self._mgr.tasks.get(uid)
            if task is not None and self._mgr.list_of(task) == self._list_id:
                self._mgr.delete(uid)

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_UPDATED, self.async_write_ha_state)
        )

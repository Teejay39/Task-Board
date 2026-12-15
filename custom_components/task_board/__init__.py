"""Task Board – Aufgabenliste mit Fälligkeit, Personen und Erinnerungen."""
from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.typing import ConfigType

from .const import CARD_URL, DOMAIN, FRONTEND_VERSION
from .manager import TaskManager

DUE = vol.Any(None, cv.string)


def _manager(hass: HomeAssistant) -> TaskManager:
    mgr = hass.data.get(DOMAIN)
    if mgr is None:
        raise ServiceValidationError("Die Task-Board-Integration ist nicht eingerichtet.")
    return mgr


# ---------------------------- WebSocket-API für die Karte ----------------------------
@websocket_api.websocket_command({vol.Required("type"): "task_board/subscribe"})
@callback
def ws_subscribe(hass, connection, msg):
    mgr = _manager(hass)

    @callback
    def forward(payload):
        connection.send_message(websocket_api.event_message(msg["id"], payload))

    connection.subscriptions[msg["id"]] = mgr.subscribe(forward)
    connection.send_result(msg["id"])
    forward(mgr.snapshot())


@websocket_api.websocket_command(
    {
        vol.Required("type"): "task_board/add",
        vol.Required("title"): vol.All(cv.string, vol.Length(min=1, max=200)),
        vol.Optional("due"): DUE,
        vol.Optional("assignees", default=[]): [cv.entity_id],
    }
)
@callback
def ws_add(hass, connection, msg):
    task = _manager(hass).add(msg["title"], msg.get("due"), msg["assignees"])
    connection.send_result(msg["id"], {"id": task["id"]})


@websocket_api.websocket_command(
    {
        vol.Required("type"): "task_board/update",
        vol.Required("task_id"): cv.string,
        vol.Optional("title"): vol.All(cv.string, vol.Length(min=1, max=200)),
        vol.Optional("due"): DUE,
        vol.Optional("assignees"): [cv.entity_id],
    }
)
@callback
def ws_update(hass, connection, msg):
    fields = {k: msg[k] for k in ("title", "due", "assignees") if k in msg}
    if _manager(hass).update(msg["task_id"], **fields):
        connection.send_result(msg["id"])
    else:
        connection.send_error(msg["id"], "not_found", "Aufgabe nicht gefunden")


@websocket_api.websocket_command(
    {
        vol.Required("type"): "task_board/set_done",
        vol.Required("task_id"): cv.string,
        vol.Required("done"): cv.boolean,
    }
)
@callback
def ws_set_done(hass, connection, msg):
    if _manager(hass).set_done(msg["task_id"], msg["done"]):
        connection.send_result(msg["id"])
    else:
        connection.send_error(msg["id"], "not_found", "Aufgabe nicht gefunden")


@websocket_api.websocket_command(
    {vol.Required("type"): "task_board/delete", vol.Required("task_id"): cv.string}
)
@callback
def ws_delete(hass, connection, msg):
    if _manager(hass).delete(msg["task_id"]):
        connection.send_result(msg["id"])
    else:
        connection.send_error(msg["id"], "not_found", "Aufgabe nicht gefunden")


# ---------------------------- Einrichtung ----------------------------
async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Karte ausliefern, WebSocket-Befehle und Dienst registrieren (einmalig)."""
    card_file = Path(__file__).parent / "frontend" / "task-board-card.js"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL, str(card_file), False)]
    )
    # Karte wird automatisch in jedes Dashboard geladen – keine Ressource nötig
    add_extra_js_url(hass, f"{CARD_URL}?v={FRONTEND_VERSION}")

    for command in (ws_subscribe, ws_add, ws_update, ws_set_done, ws_delete):
        websocket_api.async_register_command(hass, command)

    async def handle_add_task(call: ServiceCall) -> None:
        _manager(hass).add(call.data["title"], call.data.get("due"), call.data.get("assignees", []))

    hass.services.async_register(
        DOMAIN,
        "add_task",
        handle_add_task,
        schema=vol.Schema(
            {
                vol.Required("title"): cv.string,
                vol.Optional("due"): DUE,
                vol.Optional("assignees", default=[]): cv.entity_ids,
            }
        ),
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    mgr = TaskManager(hass, entry)
    await mgr.async_load()
    hass.data[DOMAIN] = mgr

    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    entry.async_on_unload(
        async_track_time_interval(hass, mgr.async_maintenance, timedelta(minutes=15))
    )
    await mgr.async_maintenance()  # direkt beim Start einmal prüfen
    return True


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Optionen geändert: Karten sofort aktualisieren (kein Neuladen nötig)."""
    mgr = hass.data.get(DOMAIN)
    if mgr:
        mgr.push_update()


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    mgr: TaskManager | None = hass.data.pop(DOMAIN, None)
    if mgr:
        await mgr.async_flush()
    return True

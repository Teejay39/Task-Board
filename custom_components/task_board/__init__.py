"""Task Board – Aufgabenliste mit Fälligkeit, Personen, Wiederholungen und Erinnerungen."""
from __future__ import annotations

import asyncio
import hashlib
from datetime import timedelta
from pathlib import Path

import voluptuous as vol
from aiohttp import web

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType

from .const import CARD_URL, DOMAIN, FRONTEND_VERSION, LOADER_URL, PLATFORMS, SIGNAL_UPDATED, TEXTS_URL
from .manager import PRIORITIES, REPEAT_UNITS, TaskManager

DUE = vol.Any(None, cv.string)
REPEAT = vol.Any(
    None,
    vol.Schema(
        {
            vol.Required("unit"): vol.In(list(REPEAT_UNITS)),
            vol.Required("every"): vol.All(int, vol.Range(min=1, max=365)),
            vol.Optional("from"): vol.In(["due", "done"]),
        }
    ),
)
TITLE = vol.All(cv.string, vol.Length(min=1, max=200))
NOTES = vol.All(cv.string, vol.Length(max=500))
CATEGORY = vol.All(cv.string, vol.Length(max=40))
PRIORITY = vol.In(list(PRIORITIES))


def _file_hash(path: Path) -> str:
    return hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest()[:8]


class CardLoaderView(HomeAssistantView):
    """Winziges Skript mit fester Adresse, das immer die aktuelle Karte lädt.

    Home Assistant merkt sich im Browser die Startseite samt der darin eingetragenen Skript-Adressen.
    Stünde dort die Karte mit Versionsnummer, käme nach einem Update erst einmal wieder die alte.
    """

    url = LOADER_URL
    name = "api:task_board:card"
    requires_auth = False  # Skripte lädt der Browser ohne Anmeldung (wie die Karte selbst)

    def __init__(self, card_url: str) -> None:
        self._body = f'import "{card_url}";\n'

    async def get(self, request: web.Request) -> web.Response:
        return web.Response(text=self._body, content_type="text/javascript", headers={"Cache-Control": "no-store"})


def _manager(hass: HomeAssistant) -> TaskManager:
    mgr = hass.data.get(DOMAIN)
    if mgr is None:
        raise ServiceValidationError("Task Board ist nicht eingerichtet.")
    return mgr


def _actor(hass: HomeAssistant, connection) -> str | None:
    """Welche person.* gehört zum angemeldeten Benutzer?"""
    user = connection.user
    if user is None:
        return None
    for state in hass.states.async_all("person"):
        if state.attributes.get("user_id") == user.id:
            return state.entity_id
    return None


# ---------------------------- WebSocket-API für die Karte ----------------------------
@websocket_api.websocket_command({vol.Required("type"): "task_board/version"})
@callback
def ws_version(hass, connection, msg):
    """Damit erkennt eine offene Seite nach einem Neustart, dass es eine neue Karte gibt."""
    connection.send_result(msg["id"], {"version": FRONTEND_VERSION})


@websocket_api.websocket_command({vol.Required("type"): "task_board/subscribe"})
@callback
def ws_subscribe(hass, connection, msg):
    @callback
    def forward():
        mgr = hass.data.get(DOMAIN)
        if mgr is not None:
            connection.send_message(websocket_api.event_message(msg["id"], mgr.snapshot()))

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL_UPDATED, forward)
    connection.send_result(msg["id"])
    forward()


@websocket_api.websocket_command(
    {
        vol.Required("type"): "task_board/add",
        vol.Required("title"): TITLE,
        vol.Optional("due"): DUE,
        vol.Optional("assignees", default=[]): [cv.entity_id],
        vol.Optional("repeat"): REPEAT,
        vol.Optional("notes", default=""): NOTES,
        vol.Optional("priority", default="normal"): PRIORITY,
        vol.Optional("category", default=""): CATEGORY,
        vol.Optional("rotation", default=[]): [cv.entity_id],
        vol.Optional("list", default=""): cv.string,
    }
)
@callback
def ws_add(hass, connection, msg):
    task = _manager(hass).add(
        msg["title"],
        msg.get("due"),
        msg["assignees"],
        msg.get("repeat"),
        _actor(hass, connection),
        msg["notes"],
        msg["priority"],
        msg["category"],
        msg["rotation"],
        msg["list"],
    )
    connection.send_result(msg["id"], {"id": task["id"]})


@websocket_api.websocket_command(
    {
        vol.Required("type"): "task_board/update",
        vol.Required("task_id"): cv.string,
        vol.Optional("title"): TITLE,
        vol.Optional("due"): DUE,
        vol.Optional("assignees"): [cv.entity_id],
        vol.Optional("repeat"): REPEAT,
        vol.Optional("notes"): NOTES,
        vol.Optional("priority"): PRIORITY,
        vol.Optional("category"): CATEGORY,
        vol.Optional("rotation"): [cv.entity_id],
        vol.Optional("list"): cv.string,
    }
)
@callback
def ws_update(hass, connection, msg):
    keys = ("title", "due", "assignees", "repeat", "notes", "priority", "category", "rotation", "list")
    fields = {k: msg[k] for k in keys if k in msg}
    if _manager(hass).update(msg["task_id"], actor=_actor(hass, connection), **fields):
        connection.send_result(msg["id"])
    else:
        connection.send_error(msg["id"], "not_found", "Task not found")


@websocket_api.websocket_command(
    {
        vol.Required("type"): "task_board/set_done",
        vol.Required("task_id"): cv.string,
        vol.Required("done"): cv.boolean,
    }
)
@callback
def ws_set_done(hass, connection, msg):
    if _manager(hass).set_done(msg["task_id"], msg["done"], _actor(hass, connection)):
        connection.send_result(msg["id"])
    else:
        connection.send_error(msg["id"], "not_found", "Task not found")


@websocket_api.websocket_command({vol.Required("type"): "task_board/lists"})
@callback
def ws_lists(hass, connection, msg):
    """Die vorhandenen Listen (für den Karten-Editor)."""
    connection.send_result(msg["id"], {"lists": _manager(hass).list_defs()})


@websocket_api.websocket_command(
    {vol.Required("type"): "task_board/delete", vol.Required("task_id"): cv.string}
)
@callback
def ws_delete(hass, connection, msg):
    if _manager(hass).delete(msg["task_id"]):
        connection.send_result(msg["id"])
    else:
        connection.send_error(msg["id"], "not_found", "Task not found")


@websocket_api.websocket_command(
    {vol.Required("type"): "task_board/restore", vol.Required("task"): dict}
)
@callback
def ws_restore(hass, connection, msg):
    if _manager(hass).restore(msg["task"]):
        connection.send_result(msg["id"])
    else:
        connection.send_error(msg["id"], "exists", "Task already exists")


# ---------------------------- Einrichtung ----------------------------
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Karte ausliefern, WebSocket-Befehle und Dienst registrieren (einmalig)."""
    card_file = Path(__file__).parent / "frontend" / "task-board-card.js"
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(CARD_URL, str(card_file), False),
            # Texte der Karte (de.json, en.json, ...)
            StaticPathConfig(TEXTS_URL, str(card_file.parent / "translations"), False),
        ]
    )
    # Karte wird automatisch in jedes Dashboard geladen – keine Ressource nötig.
    # Eingetragen wird nur der Lader; er verweist auf die Karte mit Datei-Hash, also nach jeder Änderung auf die neue Datei.
    digest = await hass.async_add_executor_job(_file_hash, card_file)
    hass.http.register_view(CardLoaderView(f"{CARD_URL}?v={FRONTEND_VERSION}-{digest}"))
    add_extra_js_url(hass, LOADER_URL)

    for command in (ws_version, ws_subscribe, ws_lists, ws_add, ws_update, ws_set_done, ws_delete, ws_restore):
        websocket_api.async_register_command(hass, command)

    async def handle_add_task(call: ServiceCall) -> None:
        repeat = None
        if call.data.get("repeat_unit"):
            repeat = {"unit": call.data["repeat_unit"], "every": int(call.data.get("repeat_every", 1)), "from": call.data.get("repeat_from", "due")}
        _manager(hass).add(
            call.data["title"],
            call.data.get("due"),
            call.data.get("assignees", []),
            repeat,
            None,
            call.data.get("notes", ""),
            call.data.get("priority", "normal"),
            call.data.get("category", ""),
            call.data.get("assignees", []) if call.data.get("rotate") else [],
            call.data.get("list"),
        )

    async def handle_complete_task(call: ServiceCall) -> None:
        mgr = _manager(hass)
        task_id = call.data.get("task_id")
        title = (call.data.get("title") or "").strip().casefold()
        if not task_id and not title:
            raise ServiceValidationError("Bitte task_id oder title angeben.")
        if not task_id:
            task_id = next(
                (t["id"] for t in mgr.open_tasks() if t["title"].strip().casefold() == title), None
            )
        if not task_id or not mgr.set_done(task_id, True):
            raise ServiceValidationError("Aufgabe nicht gefunden.")

    hass.services.async_register(
        DOMAIN,
        "add_task",
        handle_add_task,
        schema=vol.Schema(
            {
                vol.Required("title"): cv.string,
                vol.Optional("due"): DUE,
                vol.Optional("assignees", default=[]): cv.entity_ids,
                vol.Optional("repeat_unit"): vol.In(list(REPEAT_UNITS)),
                vol.Optional("repeat_every", default=1): vol.All(vol.Coerce(int), vol.Range(min=1, max=365)),
                vol.Optional("repeat_from", default="due"): vol.In(["due", "done"]),
                vol.Optional("notes", default=""): NOTES,
                vol.Optional("priority", default="normal"): PRIORITY,
                vol.Optional("category", default=""): CATEGORY,
                vol.Optional("rotate", default=False): cv.boolean,
                vol.Optional("list"): cv.string,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        "complete_task",
        handle_complete_task,
        schema=vol.Schema({vol.Optional("task_id"): cv.string, vol.Optional("title"): cv.string}),
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    mgr = TaskManager(hass, entry)
    await mgr.async_load()
    hass.data[DOMAIN] = mgr

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Knöpfe in Benachrichtigungen der Companion-App (Erledigt / Morgen erinnern)
    entry.async_on_unload(
        hass.bus.async_listen("mobile_app_notification_action", mgr.handle_action_event)
    )

    # Optionen geändert (Personen, Sprache, …): sauber neu laden
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    entry.async_on_unload(
        async_track_time_interval(hass, mgr.async_maintenance, timedelta(minutes=15))
    )
    # Erste Prüfung erst, wenn Home Assistant ganz gestartet ist: vorher sind die
    # Benachrichtigungsdienste der Handys (mobile_app) evtl. noch nicht da und Erinnerungen gingen verloren.
    # Läuft Home Assistant schon (z. B. Neuladen nach geänderten Optionen), geht es sofort los.
    async def _first_check(_hass: HomeAssistant) -> None:
        await mgr.async_maintenance()  # aktualisiert auch offene Karten

    entry.async_on_unload(async_at_started(hass, _first_check))
    return True


async def _async_reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    # Erst nach dem laufenden Befehl neu laden: beim Anlegen einer neuen Liste ändern sich die Optionen,
    # bevor die Aufgabe gespeichert ist. Sofortiges Neuladen würde sie verlieren.
    await asyncio.sleep(0)
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        mgr: TaskManager | None = hass.data.pop(DOMAIN, None)
        if mgr:
            await mgr.async_flush()
    return unloaded

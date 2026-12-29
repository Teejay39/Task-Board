"""Einrichtung und Einstellungsmenü."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.task_board.const import DOMAIN
from custom_components.task_board.manager import TaskManager
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

CATEGORIES = ["general", "notifications", "tasks", "lists_persons"]
MENU = [*CATEGORIES, "rename_list", "finish"]
OPTIONS = {
    "language": "de",
    "card_design": "modern",
    "retention_days": 10,
    "default_due": "today",
    "reminder_lead_days": 2,
    "reminder_time": "07:30:00",
    "remind_on_due_day": True,
    "remind_overdue_daily": True,
    "notify_on_assign": False,
    "notify_on_done": False,
    "persons": ["person.anna", "person.ben"],
    "lists": ["Garten"],
    "notify_targets": {"person.anna": "notify.mobile_app_a", "person.clara": "notify.mobile_app_c"},
}


@pytest.fixture
def entry(hass: HomeAssistant) -> MockConfigEntry:
    hass.states.async_set("person.anna", "home", {"friendly_name": "Anna"})
    hass.states.async_set("person.ben", "home", {"friendly_name": "Ben"})
    entry = MockConfigEntry(domain=DOMAIN, title="Task Board", data={}, options=OPTIONS)
    entry.add_to_hass(hass)
    return entry


async def _open(hass: HomeAssistant, entry: MockConfigEntry, step: str):
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "menu"
    assert result["menu_options"] == (MENU if entry.options.get("lists") else [*CATEGORIES, "finish"])
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": step})
    assert result["type"] == "form"
    return result


def _shown(result) -> dict:
    """Vorbelegte Werte des Formulars. Leere Felder schickt Home Assistant nicht mit."""
    values = {
        str(key): key.description["suggested_value"] if key.description else key.default()
        for key in result["data_schema"].schema
    }
    return {key: value for key, value in values.items() if value is not None}


async def test_setup_stores_language_and_design(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"language": "en", "card_design": "modern"})
    assert result["type"] == "create_entry"
    assert result["options"] == {"language": "en", "card_design": "modern"}


@pytest.mark.parametrize("step", CATEGORIES)
async def test_saving_unchanged_keeps_every_setting(hass: HomeAssistant, entry, step: str) -> None:
    """Auch bestehende Installationen: jede Kategorie zeigt die gespeicherten Werte und verliert keine anderen."""
    result = await _open(hass, entry, step)
    result = await hass.config_entries.options.async_configure(result["flow_id"], _shown(result))
    assert result["type"] == "menu"
    assert dict(entry.options) == OPTIONS


async def test_phones(hass: HomeAssistant, entry) -> None:
    result = await _open(hass, entry, "notifications")
    values = _shown(result)
    assert values["Handy von Anna"] == "notify.mobile_app_a"
    assert "Handy von Ben" not in values
    del values["Handy von Anna"]  # geleert = keine Benachrichtigung
    values["Handy von Ben"] = "notify.mobile_app_b"
    await hass.config_entries.options.async_configure(result["flow_id"], values)
    # Clara ist gerade nicht zur Auswahl, ihr Handy bleibt trotzdem gespeichert
    assert entry.options["notify_targets"] == {"person.ben": "notify.mobile_app_b", "person.clara": "notify.mobile_app_c"}
    assert set(entry.options) == set(OPTIONS)


async def test_lists_and_persons_can_be_cleared(hass: HomeAssistant, entry) -> None:
    result = await _open(hass, entry, "lists_persons")
    await hass.config_entries.options.async_configure(result["flow_id"], {})
    assert dict(entry.options) == {**OPTIONS, "lists": [], "persons": []}

    result = await _open(hass, entry, "lists_persons")
    await hass.config_entries.options.async_configure(result["flow_id"], {"lists": [" Garten ", "Garten", " ", "Haus"]})
    assert entry.options["lists"] == ["Garten", "Haus"]


@pytest.mark.parametrize("language", ["de", "en"])
async def test_every_field_has_a_text(hass: HomeAssistant, entry, language: str) -> None:
    path = Path(__file__).parent.parent / "custom_components" / "task_board" / "translations" / f"{language}.json"
    steps = json.loads(path.read_text(encoding="utf-8"))["options"]["step"]
    assert list(steps["init"]["menu_options"]) == MENU
    for step in CATEGORIES:
        fields = {name for name in _shown(await _open(hass, entry, step)) if not name.startswith("Handy von")}
        assert fields == set(steps[step]["data"])


async def test_several_categories_in_one_dialog(hass: HomeAssistant, entry) -> None:
    """Nach jeder Kategorie zurück ins Menü. Jede ist sofort gespeichert, obwohl Task Board dabei neu lädt."""
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    configure = hass.config_entries.options.async_configure
    flow_id = (await _open(hass, entry, "general"))["flow_id"]

    result = await configure(flow_id, {"language": "en", "card_design": "classic"})
    assert result["type"] == "menu"
    assert result["menu_options"] == MENU
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    expected = {**OPTIONS, "language": "en", "card_design": "classic"}
    assert dict(entry.options) == expected  # auch wenn der Dialog jetzt mit dem X geschlossen wird

    await configure(flow_id, {"next_step_id": "tasks"})
    result = await configure(flow_id, {"default_due": "none", "retention_days": 5})
    assert result["type"] == "menu"
    await hass.async_block_till_done()

    result = await configure(flow_id, {"next_step_id": "finish"})
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    assert dict(entry.options) == {**expected, "default_due": "none", "retention_days": 5}
    assert entry.state is ConfigEntryState.LOADED


async def _rename(hass: HomeAssistant, entry, list_id: str, name: str):
    result = await _open(hass, entry, "rename_list")
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"list": list_id})
    assert result["step_id"] == "rename_name"
    return await hass.config_entries.options.async_configure(result["flow_id"], {"name": name})


async def test_rename_list_keeps_tasks_and_todo_entity(hass: HomeAssistant, entry) -> None:
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    registry = er.async_get(hass)
    unique_id = f"{entry.entry_id}_todo_garten"
    entity_id = registry.async_get_entity_id("todo", DOMAIN, unique_id)
    hass.data[DOMAIN].add("Rasen", list_id="Garten")

    result = await _rename(hass, entry, "garten", "🌳 Draußen")
    await hass.async_block_till_done()
    assert result["type"] == "menu"
    assert entry.options["lists"] == ["🌳 Draußen"]
    assert entry.options["list_ids"] == {"🌳 Draußen": "garten"}
    assert registry.async_get_entity_id("todo", DOMAIN, unique_id) == entity_id
    assert hass.states.get(entity_id).name.endswith("🌳 Draußen")
    assert hass.states.get(entity_id).state == "1"
    mgr = hass.data[DOMAIN]
    # alter und neuer Name, mit und ohne Emoji, führen zur selben Liste
    for text in ("Garten", "garten", "Draußen", "🌳 Draußen"):
        assert mgr.find_list(text) == "garten"

    # Der alte Name legt nichts Neues an (Automationen, Karten) ...
    assert mgr.ensure_list("Garten") == "garten"
    # ... wer ihn in den Einstellungen neu anlegt, bekommt aber eine eigene Liste
    result = await _open(hass, entry, "lists_persons")
    await hass.config_entries.options.async_configure(result["flow_id"], {"lists": ["🌳 Draußen", "Garten"]})
    await hass.async_block_till_done()
    mgr = hass.data[DOMAIN]
    assert mgr.find_list("Garten") == "garten_2"
    assert mgr.find_list("🌳 Draußen") == "garten"
    assert mgr.find_list("garten_2") == "garten_2"


async def test_rename_list_rejects_taken_and_empty_names(hass: HomeAssistant, entry) -> None:
    hass.config_entries.async_update_entry(entry, options={**entry.options, "lists": ["Garten", "Auto"]})
    for name, error in (("auto", "name_taken"), ("🚗 Auto", "name_taken"), ("Allgemein", "name_taken"), (" ", "name_empty")):
        result = await _rename(hass, entry, "garten", name)
        assert result["errors"] == {"name": error}, name
    assert entry.options["lists"] == ["Garten", "Auto"]


async def test_emoji_only_lists_stay_apart(hass: HomeAssistant, entry) -> None:
    result = await _open(hass, entry, "lists_persons")
    await hass.config_entries.options.async_configure(result["flow_id"], {"lists": ["🏠", "🚗", "Küche", "Kueche"]})
    mgr = TaskManager(hass, entry)
    assert [(i["id"], i["name"]) for i in mgr.list_defs()[1:]] == [("list", "🏠"), ("list_2", "🚗"), ("kueche", "Küche")]


async def test_emoji_added_in_list_field_keeps_the_list(hass: HomeAssistant, entry) -> None:
    result = await _open(hass, entry, "lists_persons")
    await hass.config_entries.options.async_configure(result["flow_id"], {"lists": ["🌳 Garten"]})
    assert "list_ids" not in entry.options
    assert TaskManager(hass, entry).find_list("Garten") == "garten"

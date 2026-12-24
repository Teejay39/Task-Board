"""Einrichtung und Einstellungsmenü."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.task_board.const import DOMAIN
from homeassistant.core import HomeAssistant

MENU = ["general", "notifications", "tasks", "lists_persons"]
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
    assert result["menu_options"] == MENU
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


@pytest.mark.parametrize("step", MENU)
async def test_saving_unchanged_keeps_every_setting(hass: HomeAssistant, entry, step: str) -> None:
    """Auch bestehende Installationen: jede Kategorie zeigt die gespeicherten Werte und verliert keine anderen."""
    result = await _open(hass, entry, step)
    result = await hass.config_entries.options.async_configure(result["flow_id"], _shown(result))
    assert result["type"] == "create_entry"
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
    for step in MENU:
        fields = {name for name in _shown(await _open(hass, entry, step)) if not name.startswith("Handy von")}
        assert fields == set(steps[step]["data"])

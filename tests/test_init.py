"""Smoke-Test: Integration einrichten, benutzen und wieder entladen."""
from __future__ import annotations

from unittest.mock import AsyncMock, patch

from custom_components.task_board.const import DOMAIN
from custom_components.task_board.manager import TaskManager
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, HomeAssistant


async def test_setup_and_unload(hass: HomeAssistant, config_entry) -> None:
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.LOADED

    # Dienste und Entitäten sind da
    assert hass.services.has_service(DOMAIN, "add_task")
    assert hass.services.has_service(DOMAIN, "complete_task")
    domains = {state.domain for state in hass.states.async_all() if state.entity_id.split(".", 1)[1].startswith(DOMAIN)}
    assert {"sensor", "todo", "calendar"} <= domains

    # Aufgabe per Dienst anlegen und wieder erledigen
    await hass.services.async_call(DOMAIN, "add_task", {"title": "Müll rausbringen", "due": "2030-01-01"}, blocking=True)
    mgr = hass.data[DOMAIN]
    assert [t["title"] for t in mgr.open_tasks()] == ["Müll rausbringen"]
    await hass.services.async_call(DOMAIN, "complete_task", {"title": "müll rausbringen"}, blocking=True)
    assert mgr.open_tasks() == []

    assert await hass.config_entries.async_unload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.NOT_LOADED
    assert DOMAIN not in hass.data


async def test_config_flow_single_instance(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] == "form"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] == "create_entry"

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] == "abort"
    assert result["reason"] == "single_instance_allowed"


async def test_first_check_waits_for_home_assistant_start(hass: HomeAssistant, config_entry) -> None:
    """Erinnerungen erst nach dem Start prüfen, sonst fehlen evtl. noch die Handy-Dienste."""
    hass.set_state(CoreState.not_running)
    with patch.object(TaskManager, "async_maintenance", AsyncMock()) as maintenance:
        assert await hass.config_entries.async_setup(config_entry.entry_id)
        await hass.async_block_till_done()
        maintenance.assert_not_called()

        hass.set_state(CoreState.running)
        hass.bus.async_fire(EVENT_HOMEASSISTANT_STARTED)
        await hass.async_block_till_done()
        maintenance.assert_called_once()


async def test_maintenance_does_not_overlap(hass: HomeAssistant, config_entry) -> None:
    mgr = TaskManager(hass, config_entry)
    with patch.object(TaskManager, "_async_maintenance", AsyncMock()) as inner:
        async with mgr._maintenance_lock:  # ein Lauf hängt noch
            await mgr.async_maintenance()
        inner.assert_not_called()
        await mgr.async_maintenance()
        inner.assert_called_once()


async def test_card_design_reaches_the_cards(hass: HomeAssistant, config_entry, hass_ws_client) -> None:
    """Ohne Einstellung bleibt es beim klassischen Design; eine Änderung kommt bei den Karten an."""
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "task_board/subscribe"})
    assert (await client.receive_json())["success"]
    assert (await client.receive_json())["event"]["card_design"] == "classic"

    hass.config_entries.async_update_entry(config_entry, options={"card_design": "modern"})
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "task_board/subscribe"})
    assert (await client.receive_json())["success"]
    assert (await client.receive_json())["event"]["card_design"] == "modern"


async def test_first_task_of_a_new_list_is_kept(hass: HomeAssistant, config_entry, hass_ws_client) -> None:
    """Eine neue Liste lädt die Integration neu; die Aufgabe, die sie angelegt hat, muss dabei erhalten bleiben."""
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "task_board/add", "title": "Mow the lawn", "list": "Garden"})
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    assert [t["title"] for t in hass.data["task_board"].tasks.values()] == ["Mow the lawn"]

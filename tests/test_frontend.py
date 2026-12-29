"""Auslieferung der Karte: nach einem Update (und Neuladen) muss der Browser die neue Datei bekommen."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from custom_components.task_board.const import CARD_URL, FRONTEND_VERSION, LOADER_URL
from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.core import HomeAssistant

COMPONENT = Path(__file__).parent.parent / "custom_components" / "task_board"


def test_versions_match() -> None:
    """Bei jedem Release alle drei Stellen gemeinsam erhöhen, sonst erscheint der Hinweis „Neu laden“ nicht (oder unnötig)."""
    card = (COMPONENT / "frontend" / "task-board-card.js").read_text(encoding="utf-8")
    assert re.search(r'const FALLBACK_VERSION = "([^"]+)"', card)[1] == FRONTEND_VERSION
    assert json.loads((COMPONENT / "manifest.json").read_text(encoding="utf-8"))["version"] == FRONTEND_VERSION


async def test_loader_points_to_current_card(hass: HomeAssistant, config_entry, hass_client_no_auth) -> None:
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    # In der (zwischengespeicherten) Startseite steht nur die feste Adresse, nie eine Version
    urls = [url for url in hass.data[DATA_EXTRA_MODULE_URL].urls if "task_board" in url]
    assert urls == [LOADER_URL]

    client = await hass_client_no_auth()
    response = await client.get(LOADER_URL)
    assert response.status == 200
    assert response.content_type == "text/javascript"
    assert response.headers["Cache-Control"] == "no-store"
    card_url = re.fullmatch(r'import "([^"]+)";\n', await response.text())[1]
    assert card_url.startswith(f"{CARD_URL}?v={FRONTEND_VERSION}-")
    assert (await client.get(card_url)).status == 200


async def test_version_command(hass: HomeAssistant, config_entry, hass_ws_client) -> None:
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "task_board/version"})
    assert (await client.receive_json())["result"] == {"version": FRONTEND_VERSION}


def test_card_registers_after_home_assistant() -> None:
    """Home Assistant ersetzt beim Start window.customElements: eine frühere Anmeldung ginge verloren."""
    card = (COMPONENT / "frontend" / "task-board-card.js").read_text(encoding="utf-8")
    assert 'customElements.whenDefined("home-assistant").then(register)' in card
    assert card.count("customElements.define(") == card.split("const register = () => {")[1].count("customElements.define(")


def test_page_reloads_only_on_click() -> None:
    """Kein automatisches Neuladen (Vorgabe aus der HACS-Prüfung): nur der Knopf lädt neu."""
    card = (COMPONENT / "frontend" / "task-board-card.js").read_text(encoding="utf-8")
    assert card.count("location.reload(") == 1
    assert "onclick: () => location.reload()" in card


@pytest.mark.parametrize("language", ["de", "en"])
def test_update_texts(language: str) -> None:
    texts = json.loads((COMPONENT / "frontend" / "translations" / f"{language}.json").read_text(encoding="utf-8"))
    assert texts["update_available"] and texts["update_reload"]

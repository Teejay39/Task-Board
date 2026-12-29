"""Wiederholungen, Reihum und Erledigen/Rückgängig im TaskManager."""
from __future__ import annotations

from datetime import date

import pytest
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.task_board.const import CONF_LISTS, CONF_NOTIFY
from custom_components.task_board.i18n import build_notification
from custom_components.task_board.manager import TaskManager, _clean_repeat, slugify
from homeassistant.core import HomeAssistant

TODAY = "2026-03-10"  # Dienstag


@pytest.fixture
def mgr(hass: HomeAssistant, config_entry, freezer) -> TaskManager:
    freezer.move_to(f"{TODAY} 12:00:00")
    return TaskManager(hass, config_entry)


def _next_due(mgr: TaskManager, due: str | None, **repeat) -> str:
    task = mgr.add("Test", due=due, repeat={"every": 1, **repeat})
    return mgr._next_due(task)


# ---------- _next_due ----------
@pytest.mark.parametrize(
    ("due", "repeat", "expected"),
    [
        # ab Fälligkeit (Standard)
        ("2026-03-10", {"unit": "day"}, "2026-03-11"),
        ("2026-03-10", {"unit": "week", "every": 2}, "2026-03-24"),
        ("2026-03-10", {"unit": "month"}, "2026-04-10"),
        ("2026-03-10", {"unit": "year"}, "2027-03-10"),
        # Monatsende: überfällig seit 31. Januar -> 28. Februar ist vorbei -> wieder am 31. (nicht am 28.)
        ("2026-01-31", {"unit": "month"}, "2026-03-31"),
        # gemerkter Monatstag: nach dem 28. Februar geht es am 31. weiter
        ("2026-02-28", {"unit": "month", "day": 31}, "2026-03-31"),
        # Schaltjahr: 29. Februar -> im nächsten Jahr 28. Februar
        ("2024-02-29", {"unit": "year"}, "2027-02-28"),
        # überfällig: so lange weiterzählen, bis der Termin nicht mehr in der Vergangenheit liegt
        ("2026-02-20", {"unit": "week"}, "2026-03-13"),
        ("2026-03-03", {"unit": "week"}, "2026-03-10"),
        # Uhrzeit bleibt erhalten
        ("2026-03-10T18:30", {"unit": "day"}, "2026-03-11T18:30"),
        # ohne Datum: ab heute
        (None, {"unit": "day", "every": 3}, "2026-03-13"),
        # ab Erledigung: zählt immer ab heute, egal wann die Aufgabe fällig war
        ("2026-02-01", {"unit": "day", "every": 10, "from": "done"}, "2026-03-20"),
        ("2026-04-01", {"unit": "week", "from": "done"}, "2026-03-17"),
        ("2026-03-01T07:00", {"unit": "month", "from": "done"}, "2026-04-10T07:00"),
    ],
)
def test_next_due(mgr: TaskManager, due, repeat, expected) -> None:
    assert _next_due(mgr, due, **repeat) == expected


# ---------- _clean_repeat ----------
@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, None),
        ({"unit": "fortnight", "every": 1}, None),
        ({"unit": "day", "every": "abc"}, None),
        ({"unit": "day"}, {"unit": "day", "every": 1}),
        ({"unit": "day", "every": 0}, {"unit": "day", "every": 1}),
        ({"unit": "day", "every": 1000}, {"unit": "day", "every": 365}),
        ({"unit": "week", "every": "2", "from": "due"}, {"unit": "week", "every": 2}),
        ({"unit": "week", "every": 2, "from": "done"}, {"unit": "week", "every": 2, "from": "done"}),
        # Monatstag nur bei Monat/Jahr ab Fälligkeit
        ({"unit": "month", "every": 1, "day": 31}, {"unit": "month", "every": 1, "day": 31}),
        ({"unit": "month", "every": 1, "day": 40}, {"unit": "month", "every": 1}),
        ({"unit": "week", "every": 1, "day": 31}, {"unit": "week", "every": 1}),
        ({"unit": "month", "every": 1, "day": 31, "from": "done"}, {"unit": "month", "every": 1, "from": "done"}),
    ],
)
def test_clean_repeat(raw, expected) -> None:
    assert _clean_repeat(raw) == expected


def test_slugify() -> None:
    assert slugify("Küche & Bad") == "kueche_bad"
    assert slugify("  Straße ") == "strasse"
    assert slugify("!!!") == "list"


# ---------- Erledigen erzeugt Folgeaufgabe ----------
async def test_done_creates_follow_up_and_undo_removes_it(hass: HomeAssistant, mgr: TaskManager) -> None:
    task = mgr.add("Blumen gießen", due="2026-03-10", repeat={"unit": "week", "every": 1}, priority="high", category="Garten")
    assert mgr.set_done(task["id"], True, "person.till")
    await hass.async_block_till_done()

    follow_up = mgr.tasks[task["next_id"]]
    assert follow_up["due"] == "2026-03-17"
    assert not follow_up["done"]
    assert (follow_up["title"], follow_up["priority"], follow_up["category"]) == ("Blumen gießen", "high", "Garten")
    assert mgr.history[-1]["by"] == "person.till"

    # Nochmal erledigen erzeugt keine zweite Folgeaufgabe
    mgr.set_done(task["id"], True)
    assert len(mgr.tasks) == 2

    # Rückgängig: Folgeaufgabe und Statistik-Eintrag verschwinden
    assert mgr.set_done(task["id"], False)
    assert task["next_id"] is None
    assert list(mgr.tasks) == [task["id"]]
    assert mgr.history == []


async def test_done_without_repeat_has_no_follow_up(hass: HomeAssistant, mgr: TaskManager) -> None:
    task = mgr.add("Einmalig", due="2026-03-10")
    mgr.set_done(task["id"], True)
    await hass.async_block_till_done()
    assert task["next_id"] is None
    assert len(mgr.tasks) == 1


async def test_monthly_on_31st_keeps_its_day(hass: HomeAssistant, mgr: TaskManager, freezer) -> None:
    """31. Januar -> 28. Februar -> 31. März -> 30. April -> 31. Mai (früher: dauerhaft am 28.)."""
    freezer.move_to("2026-01-31 12:00:00")
    task = mgr.add("Miete", due="2026-01-31", repeat={"unit": "month", "every": 1})
    dues = []
    for _ in range(4):
        freezer.move_to(f"{task['due']} 12:00:00")
        mgr.set_done(task["id"], True)
        task = mgr.tasks[task["next_id"]]
        dues.append(task["due"])
    await hass.async_block_till_done()
    assert dues == ["2026-02-28", "2026-03-31", "2026-04-30", "2026-05-31"]


def test_edit_keeps_month_day_unless_date_changes(mgr: TaskManager) -> None:
    task = mgr.add("Miete", due="2026-04-30", repeat={"unit": "month", "every": 1, "day": 31})
    # Karte schickt die Wiederholung ohne Monatstag mit: bleibt erhalten
    mgr.update(task["id"], title="Miete zahlen", repeat={"unit": "month", "every": 1})
    assert task["repeat"]["day"] == 31
    # neues Datum: neuer Monatstag
    mgr.update(task["id"], due="2026-05-15", repeat={"unit": "month", "every": 1})
    assert "day" not in task["repeat"]
    assert mgr._next_due(task) == "2026-06-15"


def test_no_dateutil_needed() -> None:
    import custom_components.task_board.manager as manager_module

    assert "dateutil" not in open(manager_module.__file__, encoding="utf-8").read()


# ---------- Reihum ----------
async def test_rotation_passes_to_next_person(hass: HomeAssistant, mgr: TaskManager) -> None:
    rotation = ["person.a", "person.b", "person.c"]
    task = mgr.add("Bad putzen", due="2026-03-10", repeat={"unit": "week", "every": 1}, rotation=rotation)
    assert task["assignees"] == ["person.a"]  # ohne Zuständigen fängt die erste Person an

    seen = []
    for _ in range(4):
        seen.append(task["assignees"][0])
        mgr.set_done(task["id"], True, task["assignees"][0])
        task = mgr.tasks[task["next_id"]]
    await hass.async_block_till_done()
    assert seen == ["person.a", "person.b", "person.c", "person.a"]


def test_rotation_needs_repeat_and_two_people(mgr: TaskManager) -> None:
    no_repeat = mgr.add("A", rotation=["person.a", "person.b"])
    assert no_repeat["rotation"] == []
    one_person = mgr.add("B", repeat={"unit": "day", "every": 1}, rotation=["person.a"])
    assert one_person["rotation"] == []
    outsider = mgr.add("C", assignees=["person.x"], repeat={"unit": "day", "every": 1}, rotation=["person.a", "person.b"])
    assert outsider["assignees"] == ["person.a"]  # Zuständige Person muss in der Runde sein


# ---------- Listen ----------
async def test_follow_up_in_deleted_list_does_not_recreate_it(hass: HomeAssistant, mgr: TaskManager, config_entry) -> None:
    hass.config_entries.async_update_entry(config_entry, options={CONF_LISTS: ["Küche"]})
    task = mgr.add("Abwaschen", due="2026-03-10", repeat={"unit": "day", "every": 1}, list_id="Küche")
    assert task["list"] == "kueche"

    hass.config_entries.async_update_entry(config_entry, options={CONF_LISTS: []})  # Liste gelöscht
    mgr.set_done(task["id"], True)
    await hass.async_block_till_done()

    assert config_entry.options[CONF_LISTS] == []  # früher: neue Liste „kueche“
    assert mgr.tasks[task["next_id"]]["list"] == "general"


def test_unknown_list_falls_back_to_default(mgr: TaskManager) -> None:
    assert mgr.resolve_list("") == "general"
    assert mgr.resolve_list("gibt es nicht") == "general"


# ---------- Benachrichtigung beim Erledigen ----------
@pytest.mark.parametrize(
    ("created_by", "assignees", "actor", "expected"),
    [
        # jemand anderes erledigt: Zuständige und Ersteller erfahren es
        ("person.till", ["person.anna"], "person.ben", ["person.till", "person.anna"]),
        # Zuständige erledigt selbst: nur der Ersteller
        ("person.till", ["person.anna"], "person.anna", ["person.till"]),
        # mehrere Zuständige: die anderen erfahren es, niemand doppelt
        ("person.anna", ["person.anna", "person.ben"], "person.ben", ["person.anna"]),
        # ohne Person (z. B. Sprachbefehl): alle bekommen eine Nachricht
        ("person.till", ["person.anna"], None, ["person.till", "person.anna"]),
        (None, ["person.anna"], "person.anna", None),
    ],
)
async def test_done_notifies_others(
    hass: HomeAssistant, mgr: TaskManager, created_by, assignees, actor, expected
) -> None:
    task = mgr.add("Müll rausbringen", assignees=assignees, actor=created_by)
    sent = []

    async def fake_notify(person_ids, task, kind, **ctx):
        sent.append((list(person_ids), kind))

    mgr._async_notify = fake_notify
    mgr.set_done(task["id"], True, actor)
    await hass.async_block_till_done()
    assert sent == ([(expected, "done")] if expected else [])



@pytest.mark.parametrize("lang", ["de", "en"])
def test_done_without_person_is_plain(lang) -> None:
    from custom_components.task_board.i18n import build_notification

    title, text = build_notification(lang, "done", {"title": "Müll"}, who=None)
    assert "Müll" in title
    assert text == "Müll"  # keine Zusatzzeile, nur der Aufgabentitel als Fallback


@pytest.mark.parametrize(
    ("language", "every", "label"),
    [("de", 1, "Jährlich"), ("de", 2, "Alle 2 Jahre"), ("en", 1, "Yearly"), ("en", 2, "Every 2 years")],
)
def test_yearly_notification(language: str, every: int, label: str) -> None:
    from custom_components.task_board.i18n import build_notification

    task = {"title": "TÜV", "repeat": {"unit": "year", "every": every}}
    assert f"🔁 {label}" in build_notification(language, "snooze", task)[1]


@pytest.mark.parametrize("language", ["de", "en"])
def test_every_repeat_unit_has_a_text(language: str) -> None:
    from custom_components.task_board.i18n import build_notification
    from custom_components.task_board.manager import REPEAT_UNITS

    for unit in REPEAT_UNITS:
        for every in (1, 2, 3):
            build_notification(language, "snooze", {"title": "x", "repeat": {"unit": unit, "every": every}})


@pytest.mark.parametrize("language", ["de", "en"])
@pytest.mark.parametrize(
    ("kind", "ctx"),
    [
        ("due", {"today": date(2026, 3, 10)}),  # heute fällig
        ("due", {"today": date(2026, 3, 9)}),  # morgen
        ("due", {"today": date(2026, 3, 1)}),  # bald
        ("overdue", {"days": 1}),
        ("overdue", {"days": 3}),
        ("assigned", {"who": "Anna"}),
        ("assigned", {}),
        ("snooze", {}),
        ("turn", {"who": "Anna"}),
        ("turn", {}),
        ("done", {"who": "Anna"}),
        ("done", {}),
    ],
)
def test_every_notification_kind_builds(language: str, kind: str, ctx: dict) -> None:
    """Jede Art von Nachricht in jeder Sprache, mit allen Zusatzzeilen."""
    from custom_components.task_board.i18n import build_notification

    task = {
        "title": "Müll",
        "due": "2026-03-10T18:30",
        "repeat": {"unit": "week", "every": 2},
        "rotation": ["person.a", "person.b"],
        "category": "Haushalt",
        "priority": "high",
        "notes": "Gelbe Tonne",
    }
    title, text = build_notification(
        language, kind, task, others=["Ben", "Cleo"], list_name="Küche", **ctx
    )
    assert title and text
    assert "{" not in title + text


def test_languages_have_the_same_texts() -> None:
    from custom_components.task_board.i18n import MESSAGES, action_labels

    assert set(MESSAGES) == {"de", "en"}
    assert set(MESSAGES["de"]) == set(MESSAGES["en"])
    for language in MESSAGES:
        assert all(action_labels(language))


async def test_broken_task_does_not_stop_other_notifications(
    hass: HomeAssistant, mgr: TaskManager, monkeypatch
) -> None:
    """Scheitert schon der Bau einer Nachricht, bekommen die übrigen Empfänger und Aufgaben ihre trotzdem."""
    from custom_components.task_board import manager

    calls = async_mock_service(hass, "notify", "mobile_app_a")
    opt = mgr._opt
    targets = {"person.a": "notify.mobile_app_a"}
    monkeypatch.setattr(mgr, "_opt", lambda key, default=None: targets if key == CONF_NOTIFY else opt(key, default))
    real = manager.build_notification

    def build(lang, kind, task, **ctx):
        if task["title"] == "kaputt":
            raise KeyError("r_custom_year")
        return real(lang, kind, task, **ctx)

    monkeypatch.setattr(manager, "build_notification", build)
    for title in ("kaputt", "heil"):
        task = manager._normalize({"title": title, "assignees": ["person.a"]})
        await mgr._async_notify(["person.a"], task, "snooze")
    assert len(calls) == 1


@pytest.mark.parametrize(("name", "line"), [("Haushalt", "📂 Haushalt"), ("🏠 Haushalt", "🏠 Haushalt"), ("1️⃣ Erstes", "1️⃣ Erstes")])
def test_list_line_uses_own_emoji(name: str, line: str) -> None:
    _title, body = build_notification("de", "assigned", {"title": "Saugen"}, list_name=name)
    assert line in body.split("\n")

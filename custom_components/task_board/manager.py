"""Aufgabenverwaltung: Speicherung, Wiederholungen, Aufräumen, Benachrichtigungen."""
from __future__ import annotations

import asyncio
import calendar
import logging
import re
import unicodedata
from datetime import date, datetime, timedelta
from typing import Any
from uuid import uuid4

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CARD_DESIGN,
    CONF_DEFAULT_DUE,
    CONF_LANGUAGE,
    CONF_LEAD_DAYS,
    CONF_LIST_IDS,
    CONF_LISTS,
    CONF_NOTIFY,
    CONF_NOTIFY_ASSIGN,
    CONF_NOTIFY_DONE,
    CONF_PERSONS,
    CONF_REMIND_DUE_DAY,
    CONF_REMIND_OVERDUE,
    CONF_REMINDER_TIME,
    CONF_RETENTION_DAYS,
    DEFAULT_CARD_DESIGN,
    DEFAULT_DUE,
    DEFAULT_LANGUAGE,
    DEFAULT_LEAD_DAYS,
    DEFAULT_LIST,
    DEFAULT_REMINDER_TIME,
    DEFAULT_RETENTION_DAYS,
    DOMAIN,
    DUE_OFFSETS,
    EVENT_REMINDER,
    FRONTEND_VERSION,
    SIGNAL_UPDATED,
    STORAGE_VERSION,
)
from .i18n import action_labels, build_notification, general_list_name, resolve_language

_LOGGER = logging.getLogger(__name__)

REPEAT_UNITS = {"day": "days", "week": "weeks", "month": "months", "year": "years"}
MONTHS_PER_UNIT = {"month": 1, "year": 12}
PRIORITIES = ("low", "normal", "high")
HISTORY_DAYS = 365  # so lange werden erledigte Aufgaben für die Auswertung gezählt
HISTORY_MAX = 5000
ACTION_KINDS = ("due", "overdue", "snooze")  # Erinnerungen haben Knöpfe; „neu zugewiesen“ und „du bist dran“ nicht

TASK_DEFAULTS: dict[str, Any] = {
    "title": "",
    "due": None,  # "YYYY-MM-DD" oder "YYYY-MM-DDTHH:MM"
    "assignees": [],
    "done": False,
    "done_at": None,
    "created": None,
    "created_by": None,  # person.* der Person, die die Aufgabe angelegt hat
    "notified": False,  # Vorab-Erinnerung gesendet
    "notified_due": False,  # Erinnerung am Fälligkeitstag gesendet
    "last_overdue": None,  # Datum der letzten Überfällig-Meldung
    "repeat": None,  # {"unit": "day|week|month|year", "every": n, "from": "done" (optional), "day": 1–31 (optional)}
    "next_id": None,  # Folgeaufgabe, die beim Erledigen erzeugt wurde
    "notes": "",
    "priority": "normal",  # low | normal | high
    "category": "",
    "done_by": None,  # person.*, die die Aufgabe erledigt hat
    "snooze_until": None,  # ISO-Zeit einer verschobenen Erinnerung
    "rotation": [],  # Reihum: Personen in fester Reihenfolge (nur mit Wiederholung)
    "list": DEFAULT_LIST,  # id der Liste (siehe TaskManager.list_defs)
}


def slugify(name: str) -> str:
    """Stabile Listen-ID aus dem Namen („Küche & Bad“ -> „kueche_bad“)."""
    text = str(name).strip().casefold()
    for src, dst in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(src, dst)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", text).strip("_") or "list"


def assign_list_ids(names: list[str], ids: dict[str, str], reserved: set[str]) -> dict[str, str]:
    """Die zu speichernden IDs: bekannte bleiben, neue Namen bekommen bei Bedarf eine freie ID.

    Nötig, wenn die ID aus dem Namen schon zu einer umbenannten Liste gehört („Auto“ heißt jetzt „Wagen“
    und es kommt ein neues „Auto“ dazu) oder der Name nur aus Emojis besteht.
    """
    names = [str(n).strip() for n in names]
    result = {n: ids[n] for n in names if n in ids}
    owners = {result.get(n) or slugify(n): n for n in names if n in result}
    for name in names:
        if not name or name in result:
            continue
        base = slugify(name)
        owner = owners.get(base)
        if owner is None and base not in reserved:
            owners[base] = name
            continue
        # Gleiche Schreibweise wie eine vorhandene Liste („Kueche“ / „Küche“): wie bisher keine zweite Liste
        if base in reserved or (base != "list" and slugify(owner) == base) or owner.casefold() == name.casefold():
            continue
        number = 2
        while f"{base}_{number}" in owners:
            number += 1
        result[name] = f"{base}_{number}"
        owners[result[name]] = name
    return result


def _clean_repeat(value: Any) -> dict[str, Any] | None:
    if not isinstance(value, dict) or value.get("unit") not in REPEAT_UNITS:
        return None
    try:
        every = int(value.get("every", 1))
    except (TypeError, ValueError):
        return None
    cleaned: dict[str, Any] = {"unit": value["unit"], "every": max(1, min(every, 365))}
    if value.get("from") == "done":  # Standard (ab Fälligkeit) wird nicht gespeichert
        cleaned["from"] = "done"
    elif cleaned["unit"] in MONTHS_PER_UNIT:
        # Ursprünglicher Monatstag (z. B. 31), damit „monatlich am 31.“ nach dem Februar wieder am 31. landet
        try:
            day = int(value.get("day") or 0)
        except (TypeError, ValueError):
            day = 0
        if 1 <= day <= 31:
            cleaned["day"] = day
    return cleaned


def _add_months(start: date, months: int, day: int) -> date:
    """Monate addieren; der Tag wird auf das Monatsende begrenzt (31. -> 30. / 28. / 29.)."""
    years, month_index = divmod(start.month - 1 + months, 12)
    year, month = start.year + years, month_index + 1
    return date(year, month, min(day, calendar.monthrange(year, month)[1]))


def _step(start: date, repeat: dict[str, Any], times: int, day: int) -> date:
    """start + times × Wiederholungsschritt."""
    every = repeat["every"] * times
    unit = repeat["unit"]
    if unit in MONTHS_PER_UNIT:
        return _add_months(start, every * MONTHS_PER_UNIT[unit], day)
    return start + timedelta(days=every * (7 if unit == "week" else 1))


def _normalize(raw: dict[str, Any]) -> dict[str, Any]:
    """Fehlende Felder ergänzen (ältere Versionen) und Typen absichern."""
    task = {k: (list(v) if isinstance(v, list) else v) for k, v in TASK_DEFAULTS.items()}
    task["id"] = str(raw.get("id") or uuid4().hex[:12])
    for key in TASK_DEFAULTS:
        if key in raw:
            task[key] = raw[key]
    task["title"] = str(task["title"])[:200]
    task["assignees"] = [str(a) for a in task["assignees"] if isinstance(a, str)]
    task["rotation"] = list(dict.fromkeys(str(a) for a in task["rotation"] if isinstance(a, str)))
    task["repeat"] = _clean_repeat(task["repeat"])
    task["notes"] = str(task["notes"] or "")[:500]
    task["category"] = str(task["category"] or "").strip()[:40]
    task["list"] = str(task["list"] or DEFAULT_LIST)
    if task["priority"] not in PRIORITIES:
        task["priority"] = "normal"
    task["created"] = task["created"] or dt_util.now().isoformat()
    _apply_rotation(task)
    return task


def _apply_rotation(task: dict[str, Any]) -> None:
    """Reihum gilt nur mit Wiederholung und mindestens zwei Personen; genau eine ist gerade dran."""
    if not task["repeat"] or len(task["rotation"]) < 2:
        task["rotation"] = []
        return
    current = task["assignees"][0] if task["assignees"] else None
    task["assignees"] = [current if current in task["rotation"] else task["rotation"][0]]


def _next_in_rotation(task: dict[str, Any]) -> list[str]:
    """Wer ist nach der aktuellen Person dran?"""
    rotation = task.get("rotation") or []
    if len(rotation) < 2:
        return list(task["assignees"])
    current = task["assignees"][0] if task["assignees"] else None
    index = rotation.index(current) if current in rotation else -1
    return [rotation[(index + 1) % len(rotation)]]


class TaskManager:
    """Hält alle Aufgaben und kümmert sich um Wiederholungen, Aufräumen und Erinnerungen."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._store: Store = Store(hass, STORAGE_VERSION, DOMAIN)
        self.tasks: dict[str, dict[str, Any]] = {}
        self.history: list[dict[str, Any]] = []  # erledigte Aufgaben: {"id", "by", "at"}
        self._maintenance_lock = asyncio.Lock()

    # ---------- Einstellungen (live aus den Optionen) ----------
    def _opt(self, key: str, default: Any) -> Any:
        return self.entry.options.get(key, default)

    @property
    def language(self) -> str:
        return resolve_language(self.hass, self._opt(CONF_LANGUAGE, DEFAULT_LANGUAGE))

    @property
    def retention_days(self) -> int:
        return int(self._opt(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS))

    @property
    def lead_days(self) -> int:
        return int(self._opt(CONF_LEAD_DAYS, DEFAULT_LEAD_DAYS))

    @property
    def reminder_time(self):
        raw = self._opt(CONF_REMINDER_TIME, DEFAULT_REMINDER_TIME)
        return dt_util.parse_time(raw) or dt_util.parse_time(DEFAULT_REMINDER_TIME)

    # ---------- Personen ----------
    def person_ids(self) -> list[str]:
        selected = self._opt(CONF_PERSONS, [])
        if selected:
            return list(selected)
        return [s.entity_id for s in self.hass.states.async_all("person")]

    def person_name(self, person_id: str | None) -> str | None:
        if not person_id:
            return None
        state = self.hass.states.get(person_id)
        return state.name if state else person_id

    # ---------- Listen ----------
    def list_defs(self) -> list[dict[str, str]]:
        """Alle Listen: zuerst die Standardliste, dann die in den Einstellungen angelegten."""
        general = general_list_name(self.language)
        defs = [{"id": DEFAULT_LIST, "name": general}]
        seen = {DEFAULT_LIST, slugify(general)}  # „Allgemein“/„General“ gibt es schon
        ids = self._opt(CONF_LIST_IDS, {})
        for name in self._opt(CONF_LISTS, []) or []:
            name = str(name).strip()
            list_id = (ids.get(name) or slugify(name)) if name else ""
            if list_id and list_id not in seen:
                seen.add(list_id)
                defs.append({"id": list_id, "name": name[:40]})
        return defs

    def find_list(self, value: Any) -> str | None:
        """ID oder Name einer vorhandenen Liste -> ID, sonst None."""
        text = str(value or "").strip()
        if not text:
            return None
        folded = text.casefold()
        lists = self.list_defs()
        slug = slugify(text)
        # Genauer Name vor ID vor ähnlicher Schreibweise („Haushalt“ findet „🏠 Haushalt“)
        for matches in (
            lambda i: folded == i["name"].casefold(),
            lambda i: folded == i["id"],
            lambda i: slug != "list" and slug == i["id"],
            lambda i: slug != "list" and slug == slugify(i["name"]),
        ):
            for item in lists:
                if matches(item):
                    return item["id"]
        return None

    def list_options(self, names: list[str], ids: dict[str, str] | None = None) -> dict[str, Any]:
        """Optionen für diese Listennamen (mit den IDs, die sich nicht aus dem Namen ergeben)."""
        reserved = {DEFAULT_LIST, slugify(general_list_name(self.language))}
        ids = self._opt(CONF_LIST_IDS, {}) if ids is None else ids
        result: dict[str, Any] = {CONF_LISTS: names}
        new_ids = assign_list_ids(names, ids, reserved)
        if new_ids or CONF_LIST_IDS in self.entry.options:
            result[CONF_LIST_IDS] = new_ids
        return result

    def rename_list(self, list_id: str, name: str) -> str | None:
        """Liste umbenennen. Die ID bleibt, damit Aufgaben, To-do-Liste und Karten weiterlaufen.

        Gibt None zurück, sonst den Fehler: "name_empty" oder "name_taken".
        """
        name = str(name).strip()[:40]
        if not name:
            return "name_empty"
        lists = self.list_defs()
        old = next((i["name"] for i in lists if i["id"] == list_id and list_id != DEFAULT_LIST), None)
        if old is None:
            return None
        slug = slugify(name)
        for item in lists:
            if item["id"] != list_id and (
                item["name"].casefold() == name.casefold() or (slug != "list" and slugify(item["name"]) == slug)
            ):
                return "name_taken"
        stored = [str(n).strip() for n in self._opt(CONF_LISTS, []) or []]
        names = list(dict.fromkeys(name if n[:40] == old else n for n in stored))
        ids = {n: i for n, i in self._opt(CONF_LIST_IDS, {}).items() if n[:40] != old}
        if list_id != slugify(name):
            ids[name] = list_id
        self.hass.config_entries.async_update_entry(
            self.entry, options={**self.entry.options, **self.list_options(names, ids)}
        )
        return None

    def resolve_list(self, value: Any) -> str:
        """ID oder Name einer Liste -> ID. Leeres/Unbekanntes ergibt die Standardliste."""
        return self.find_list(value) or DEFAULT_LIST

    def ensure_list(self, value: Any) -> str:
        """Wie resolve_list, legt aber eine neue Liste an, wenn es den Namen noch nicht gibt.

        Die Liste landet in den Optionen der Integration (dort lässt sie sich auch wieder löschen);
        das Neuladen der Integration legt die zugehörige To-do-Entität an.
        """
        found = self.find_list(value)
        if found:
            return found
        name = str(value or "").strip()[:40]
        if not name:
            return DEFAULT_LIST
        names = [*(self._opt(CONF_LISTS, []) or []), name]
        self.hass.config_entries.async_update_entry(
            self.entry, options={**self.entry.options, **self.list_options(names)}
        )
        return self.find_list(name) or DEFAULT_LIST

    def list_of(self, task: dict[str, Any]) -> str:
        """Liste der Aufgabe (gelöschte Listen -> Standardliste)."""
        return task["list"] if task["list"] in {i["id"] for i in self.list_defs()} else DEFAULT_LIST

    def list_name(self, list_id: str) -> str:
        return next((i["name"] for i in self.list_defs() if i["id"] == list_id), list_id)

    # ---------- Laden / Speichern ----------
    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.tasks = {}
        for raw in data.get("tasks", []):
            task = _normalize(raw)
            self.tasks[task["id"]] = task
        self.history = [
            {"id": str(h.get("id", "")), "by": h.get("by"), "at": str(h["at"])}
            for h in data.get("history", [])
            if isinstance(h, dict) and h.get("at")
        ]

    def _data_to_save(self) -> dict[str, Any]:
        return {"tasks": list(self.tasks.values()), "history": self.history}

    @callback
    def _changed(self) -> None:
        self._store.async_delay_save(self._data_to_save, 1)
        async_dispatcher_send(self.hass, SIGNAL_UPDATED)

    async def async_flush(self) -> None:
        await self._store.async_save(self._data_to_save())

    def snapshot(self) -> dict[str, Any]:
        return {
            "tasks": [{**t, "list": self.list_of(t)} for t in self.tasks.values()],
            "lists": self.list_defs(),
            "retention_days": self.retention_days,
            "persons": list(self._opt(CONF_PERSONS, [])),
            "language": self._opt(CONF_LANGUAGE, DEFAULT_LANGUAGE),
            "card_design": self._opt(CONF_CARD_DESIGN, DEFAULT_CARD_DESIGN),
            "default_due_days": DUE_OFFSETS.get(self._opt(CONF_DEFAULT_DUE, DEFAULT_DUE), 1),
            "stats": self.stats(),
            "version": FRONTEND_VERSION,  # nur noch für offene Karten bis v0.9.7, die damit ihren Hinweis zum Neuladen zeigen
        }

    # ---------- Statistik ----------
    def stats(self) -> dict[str, Any]:
        """Erledigte Aufgaben pro Person: letzte 7 / 30 / 365 Tage. "all" = alle zusammen."""
        now = dt_util.now()
        limits = {"week": now - timedelta(days=7), "month": now - timedelta(days=30), "year": now - timedelta(days=365)}
        empty = lambda: {"week": 0, "month": 0, "year": 0}  # noqa: E731
        persons: dict[str, dict[str, int]] = {p: empty() for p in self.person_ids()}
        total = empty()
        for record in self.history:
            at = dt_util.parse_datetime(record["at"])
            if at is None:
                continue
            bucket = persons.setdefault(record["by"], empty()) if record.get("by") else None
            for period, limit in limits.items():
                if at >= limit:
                    total[period] += 1
                    if bucket is not None:
                        bucket[period] += 1
        return {"persons": persons, "all": total}

    # ---------- Auswertungen (für Sensoren) ----------
    @staticmethod
    def _due_date(task: dict[str, Any]):
        return dt_util.parse_date(task["due"][:10]) if task.get("due") else None

    def open_tasks(self, person_id: str | None = None) -> list[dict[str, Any]]:
        return [
            t
            for t in self.tasks.values()
            if not t["done"] and (person_id is None or person_id in t["assignees"])
        ]

    def tasks_of_list(self, list_id: str) -> list[dict[str, Any]]:
        return [t for t in self.tasks.values() if self.list_of(t) == list_id]

    def overdue_tasks(self, person_id: str | None = None) -> list[dict[str, Any]]:
        today = dt_util.now().date()
        return [
            t
            for t in self.open_tasks(person_id)
            if (due := self._due_date(t)) is not None and due < today
        ]

    # ---------- CRUD ----------
    def _create(
        self,
        title,
        due,
        assignees,
        repeat,
        created_by,
        notes="",
        priority="normal",
        category="",
        rotation=None,
        list_id=None,
    ) -> dict[str, Any]:
        task = _normalize(
            {
                "title": title.strip(),
                "due": due or None,
                "assignees": list(assignees or []),
                "repeat": repeat,
                "created_by": created_by,
                "notes": notes,
                "priority": priority,
                "category": category,
                "rotation": list(rotation or []),
                "list": self.ensure_list(list_id),
            }
        )
        self.tasks[task["id"]] = task
        return task

    @callback
    def add(
        self,
        title,
        due=None,
        assignees=None,
        repeat=None,
        actor=None,
        notes="",
        priority="normal",
        category="",
        rotation=None,
        list_id=None,
    ) -> dict[str, Any]:
        task = self._create(title, due, assignees, repeat, actor, notes, priority, category, rotation, list_id)
        self._changed()
        self._notify_assigned(task, task["assignees"], actor)
        return task

    @callback
    def update(self, task_id: str, actor: str | None = None, **fields: Any) -> bool:
        task = self.tasks.get(task_id)
        if task is None:
            return False
        before = set(task["assignees"])
        due_before = task["due"]
        for key in ("title", "due", "assignees", "repeat", "notes", "priority", "category", "rotation", "list"):
            if key not in fields:
                continue
            value = fields[key]
            if key == "title":
                value = value.strip()
            elif key == "repeat":
                value = _clean_repeat(value)
                old = task["repeat"] or {}
                if (
                    value
                    and "day" not in value
                    and old.get("day")
                    and old.get("unit") == value["unit"]
                    and value.get("from") != "done"
                    and fields.get("due", due_before) == due_before
                ):
                    value["day"] = old["day"]  # Monatstag bleibt, solange das Datum nicht geändert wird
            elif key == "rotation":
                value = list(dict.fromkeys(str(p) for p in value or []))
            elif key == "list":
                value = self.ensure_list(value)
            elif key == "notes":
                value = str(value or "")[:500]
            elif key == "category":
                value = str(value or "").strip()[:40]
            elif key == "priority" and value not in PRIORITIES:
                continue
            if value != task[key]:
                task[key] = value
                if key in ("due", "assignees"):  # Erinnerungen neu planen
                    task["notified"] = task["notified_due"] = False
                    task["last_overdue"] = task["snooze_until"] = None
                if key == "due" and task["repeat"] and "day" in task["repeat"] and "repeat" not in fields:
                    # neues Datum = neuer Monatstag
                    task["repeat"] = {k: v for k, v in task["repeat"].items() if k != "day"}
        _apply_rotation(task)
        if set(task["assignees"]) != before:  # Erinnerungen für den neuen Zuständigen neu planen
            task["notified"] = task["notified_due"] = False
            task["last_overdue"] = task["snooze_until"] = None
        added = [p for p in task["assignees"] if p not in before]
        self._changed()
        if added:
            self._notify_assigned(task, added, actor)
        return True

    @callback
    def set_done(self, task_id: str, done: bool, actor: str | None = None) -> bool:
        task = self.tasks.get(task_id)
        if task is None:
            return False
        if task["done"] == done:
            return True
        task["done"] = done
        if done:
            task["done_at"] = dt_util.now().isoformat()
            task["done_by"] = actor
            task["snooze_until"] = None
            self.history.append(
                {"id": task["id"], "by": actor or (task["assignees"][0] if len(task["assignees"]) == 1 else None), "at": task["done_at"]}
            )
            follow_up = None
            if task["repeat"] and not task["next_id"]:
                follow_up = self._create(
                    task["title"],
                    self._next_due(task),
                    _next_in_rotation(task),
                    self._follow_up_repeat(task),
                    task["created_by"],
                    task["notes"],
                    task["priority"],
                    task["category"],
                    task["rotation"],
                    self.list_of(task),  # gelöschte Liste -> Standardliste (nicht neu anlegen)
                )
                task["next_id"] = follow_up["id"]
            self._notify_done(task, actor)
            if follow_up and follow_up["rotation"]:  # Reihum: die nächste Person informieren
                self._notify_turn(follow_up, actor)
            self.hass.async_create_task(self._async_clear(task))  # alte Meldungen vom Handy entfernen
        else:
            task["done_at"] = task["done_by"] = None
            self.history = [h for h in self.history if h["id"] != task_id]
            follow_up = self.tasks.get(task["next_id"] or "")
            if follow_up and not follow_up["done"]:
                del self.tasks[follow_up["id"]]
            task["next_id"] = None
        self._changed()
        return True

    @callback
    def delete(self, task_id: str) -> bool:
        if self.tasks.pop(task_id, None) is None:
            return False
        self._changed()
        return True

    @callback
    def restore(self, raw: dict[str, Any]) -> bool:
        """Gelöschte Aufgabe wiederherstellen (Rückgängig)."""
        task = _normalize(raw)
        if task["id"] in self.tasks:
            return False
        self.tasks[task["id"]] = task
        self._changed()
        return True

    def _anchor_day(self, task: dict[str, Any]) -> int:
        """Monatstag, an dem eine monatliche/jährliche Aufgabe fällig sein soll."""
        return task["repeat"].get("day") or (self._due_date(task) or dt_util.now().date()).day

    def _follow_up_repeat(self, task: dict[str, Any]) -> dict[str, Any]:
        """Wiederholung der Folgeaufgabe: merkt sich den ursprünglichen Monatstag."""
        repeat = dict(task["repeat"])
        if repeat["unit"] in MONTHS_PER_UNIT and repeat.get("from") != "done" and self._due_date(task):
            repeat["day"] = self._anchor_day(task)
        return repeat

    def _next_due(self, task: dict[str, Any]) -> str:
        """Nächster Termin einer wiederkehrenden Aufgabe (nie in der Vergangenheit)."""
        repeat = task["repeat"]
        today = dt_util.now().date()
        if repeat.get("from") == "done":  # „X Tage nach dem Erledigen“: ab heute zählen
            nxt = _step(today, repeat, 1, today.day)
        else:
            start = self._due_date(task) or today
            day = self._anchor_day(task)
            # immer vom Ausgangsdatum aus rechnen, damit der Monatstag nicht wandert
            for times in range(1, 10000):
                nxt = _step(start, repeat, times, day)
                if nxt >= today:
                    break
        time_part = task["due"][10:] if task.get("due") and len(task["due"]) > 10 else ""
        return nxt.isoformat() + time_part

    # ---------- Benachrichtigungen ----------
    async def _async_notify(self, person_ids, task: dict[str, Any], kind: str, **ctx: Any) -> None:
        """Pro Empfänger eine Nachricht bauen (z. B. „Zusammen mit …“) und verschicken."""
        targets: dict[str, str] = self._opt(CONF_NOTIFY, {})
        lang = self.language
        for person_id in person_ids:
            service = (targets.get(person_id) or "").removeprefix("notify.")
            if not service:
                continue
            # Alles im try: eine fehlerhafte Aufgabe darf die übrigen Erinnerungen nicht aufhalten
            try:
                others = [self.person_name(p) or p for p in task["assignees"] if p != person_id]
                names = {p: self.person_name(p) or p for p in task.get("rotation", [])}
                list_id = self.list_of(task)
                list_name = self.list_name(list_id) if list_id != DEFAULT_LIST else None
                title, text = build_notification(
                    lang, kind, task, others=others, rotation_names=names, list_name=list_name, **ctx
                )
                data: dict[str, Any] = {"tag": f"{DOMAIN}_{task['id']}"}
                if service.startswith("mobile_app_"):
                    data.update(
                        {
                            "group": DOMAIN,  # Android: Meldungen bündeln
                            "channel": "Task Board",
                            "color": "#0E8F6B",
                            "notification_icon": "mdi:clipboard-check-outline",
                            "push": {"thread-id": DOMAIN},  # iOS: Meldungen bündeln
                        }
                    )
                    if task["priority"] == "high":  # sofort zustellen
                        data.update({"ttl": 0, "priority": "high"})
                    if kind in ACTION_KINDS:
                        done_label, snooze_label = action_labels(lang)
                        data["actions"] = [
                            {"action": f"TB_DONE:{task['id']}:{person_id}", "title": done_label},
                            {"action": f"TB_SNOOZE:{task['id']}:{person_id}", "title": snooze_label},
                        ]
                await self.hass.services.async_call(
                    "notify",
                    service,
                    {"title": title, "message": text, "data": data},
                    blocking=True,
                )
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Benachrichtigung an %s (%s) fehlgeschlagen", person_id, service)

    def _notify_assigned(self, task, persons, actor) -> None:
        if not self._opt(CONF_NOTIFY_ASSIGN, True):
            return
        recipients = [p for p in persons if p != actor]
        if not recipients:
            return
        self.hass.async_create_task(
            self._async_notify(recipients, task, "assigned", who=self.person_name(actor))
        )

    def _notify_turn(self, task, actor) -> None:
        """Reihum: der nächsten Person Bescheid geben (nicht, wenn sie die Runde selbst erledigt hat)."""
        recipients = [p for p in task["assignees"] if p != actor]
        if recipients:
            self.hass.async_create_task(
                self._async_notify(recipients, task, "turn", who=self.person_name(actor))
            )

    def _notify_done(self, task, actor) -> None:
        """Ersteller und Zuständige informieren, wenn jemand anderes die Aufgabe erledigt hat."""
        if not self._opt(CONF_NOTIFY_DONE, True):
            return
        # ohne Person (z. B. Sprachbefehl) bekommen alle eine Nachricht mit Hinweis darauf
        recipients = [task["created_by"]] if task.get("created_by") else []
        recipients = [p for p in dict.fromkeys(recipients + task["assignees"]) if p != actor]
        if not recipients:
            return
        self.hass.async_create_task(
            self._async_notify(recipients, task, "done", who=self.person_name(actor))
        )

    async def _async_remind(self, task, due_date, today, kind: str) -> None:  # due_date darf None sein (snooze)
        if kind == "overdue":
            await self._async_notify(task["assignees"], task, "overdue", days=(today - due_date).days)
        elif kind == "snooze":
            await self._async_notify(task["assignees"], task, "snooze")
        else:
            await self._async_notify(task["assignees"], task, "due", today=today)
        self.hass.bus.async_fire(
            EVENT_REMINDER,
            {
                "task_id": task["id"],
                "title": task["title"],
                "due": task["due"],
                "assignees": task["assignees"],
                "kind": kind,
            },
        )

    async def _async_clear(self, task: dict[str, Any]) -> None:
        """Erledigt: Meldungen zu dieser Aufgabe auf den Handys entfernen."""
        targets: dict[str, str] = self._opt(CONF_NOTIFY, {})
        for person_id in task["assignees"]:
            service = (targets.get(person_id) or "").removeprefix("notify.")
            if not service.startswith("mobile_app_"):
                continue
            try:
                await self.hass.services.async_call(
                    "notify",
                    service,
                    {"message": "clear_notification", "data": {"tag": f"{DOMAIN}_{task['id']}"}},
                    blocking=True,
                )
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Meldung konnte nicht entfernt werden (%s)", service, exc_info=True)

    # ---------- Knöpfe in der Benachrichtigung ----------
    @callback
    def snooze(self, task_id: str) -> bool:
        """Erinnerung auf morgen zur eingestellten Uhrzeit verschieben."""
        task = self.tasks.get(task_id)
        if task is None or task["done"]:
            return False
        now = dt_util.now()
        tomorrow = now.date() + timedelta(days=1)
        target = datetime.combine(tomorrow, self.reminder_time, tzinfo=dt_util.DEFAULT_TIME_ZONE)
        task["snooze_until"] = target.isoformat()
        task["notified"] = task["notified_due"] = True  # heute nichts mehr
        task["last_overdue"] = tomorrow.isoformat()  # und morgen nicht doppelt
        self._changed()
        return True

    @callback
    def handle_action_event(self, event) -> None:
        """Companion-App: Knopf „Erledigt“ oder „Morgen erinnern“ in einer Meldung."""
        action = str(event.data.get("action", ""))
        if not action.startswith("TB_"):
            return
        parts = action.split(":", 2)
        if len(parts) != 3:
            return
        kind, task_id, person_id = parts
        if kind == "TB_DONE":
            self.set_done(task_id, True, person_id)
        elif kind == "TB_SNOOZE":
            self.snooze(task_id)

    # ---------- Hintergrundarbeit (alle 15 Minuten) ----------
    async def async_maintenance(self, _now: datetime | None = None) -> None:
        if self._maintenance_lock.locked():  # vorheriger Lauf hängt noch (z. B. langsamer Dienst): nicht doppelt erinnern
            return
        async with self._maintenance_lock:
            await self._async_maintenance()

    async def _async_maintenance(self) -> None:
        now = dt_util.now()
        today = now.date()
        changed = False

        def at_reminder_time(day) -> datetime:
            return datetime.combine(day, self.reminder_time, tzinfo=dt_util.DEFAULT_TIME_ZONE)

        # 1) Erledigte Aufgaben nach X Tagen entfernen
        cutoff = now - timedelta(days=self.retention_days)
        for task_id, task in list(self.tasks.items()):
            done_at = dt_util.parse_datetime(task["done_at"]) if task.get("done_at") else None
            if task["done"] and done_at and done_at <= cutoff:
                del self.tasks[task_id]
                changed = True

        # 1a) Alte Einträge der Auswertung entfernen
        keep_after = (now - timedelta(days=HISTORY_DAYS)).isoformat()
        pruned = [h for h in self.history if h["at"] >= keep_after][-HISTORY_MAX:]
        if len(pruned) != len(self.history):
            self.history = pruned
            changed = True

        # 1b) Verschobene Erinnerungen („Morgen erinnern“)
        for task in list(self.tasks.values()):
            until = dt_util.parse_datetime(task["snooze_until"]) if task.get("snooze_until") else None
            if until is None:
                continue
            if task["done"]:
                task["snooze_until"] = None
                changed = True
            elif until <= now:
                task["snooze_until"] = None
                changed = True
                if task["assignees"]:
                    await self._async_remind(task, self._due_date(task), today, "snooze")

        # 2) Erinnerungen
        for task in list(self.tasks.values()):
            due_date = self._due_date(task)
            if task["done"] or due_date is None or not task["assignees"]:
                continue

            # Vorab-Erinnerung (z. B. 1 Tag vorher)
            if not task["notified"] and due_date >= today:
                if at_reminder_time(due_date - timedelta(days=self.lead_days)) <= now:
                    await self._async_remind(task, due_date, today, "reminder")
                    task["notified"] = True
                    if due_date == today:
                        task["notified_due"] = True  # nicht gleich noch einmal
                    changed = True

            # Zusätzlich am Fälligkeitstag selbst
            if (
                self._opt(CONF_REMIND_DUE_DAY, False)
                and self.lead_days > 0
                and not task["notified_due"]
                and due_date == today
                and at_reminder_time(today) <= now
            ):
                await self._async_remind(task, due_date, today, "reminder")
                task["notified_due"] = True
                changed = True

            # Täglich, solange überfällig
            if (
                self._opt(CONF_REMIND_OVERDUE, False)
                and due_date < today
                and task["last_overdue"] != today.isoformat()
                and at_reminder_time(today) <= now
            ):
                await self._async_remind(task, due_date, today, "overdue")
                task["last_overdue"] = today.isoformat()
                changed = True

        if changed:
            self._changed()
        else:
            async_dispatcher_send(self.hass, SIGNAL_UPDATED)  # Sensoren/Karten für neuen Tag auffrischen

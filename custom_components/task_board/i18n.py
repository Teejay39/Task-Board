"""Texte der Benachrichtigungen (Deutsch / Englisch)."""
from __future__ import annotations

import unicodedata
from datetime import date
from typing import Any

from homeassistant.core import HomeAssistant

WEEKDAYS = {
    "de": ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"],
    "en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
}
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

MESSAGES: dict[str, dict[str, str]] = {
    "de": {
        # Fälligkeit
        "today_title": "🔔 Heute fällig: {title}",
        "today_body": "",
        "tomorrow_title": "⏰ Morgen fällig: {title}",
        "tomorrow_body": "",
        "soon_title": "📌 Bald fällig: {title}",
        "soon_body": "",
        "overdue_title": "⚠️ Überfällig: {title}",
        "overdue_1_body": "Seit gestern offen",
        "overdue_n_body": "Seit {days} Tagen offen",
        # Zuweisung / Erledigt
        "assigned_title": "📋 Neue Aufgabe von {who}",
        "assigned_anon_title": "📋 Neue Aufgabe für dich",
        "done_title": "✅ Erledigt: {title}",
        "done_body": "Von {who}",
        "done_anon_body": "",
        "snooze_title": "🔔 Erinnerung: {title}",
        "snooze_body": "Wie gewünscht erinnert",
        "list_general": "Allgemein",
        "line_list": "{list}",
        "turn_title": "🔄 Du bist dran: {title}",
        "turn_body": "",
        "turn_who_body": "{who} war zuletzt dran",
        "line_rotation": "🔄 Reihum: {names}",
        "act_done": "✅ Erledigt",
        "act_snooze": "⏰ Morgen erinnern",
        "line_priority": "❗ Hohe Priorität",
        "line_category": "🏷️ {category}",
        "line_notes": "📝 {notes}",
        # Zeilen
        "line_date": "📅 {date}{time}",
        "line_due": "📅 Fällig: {date}{time}",
        "line_was": "📅 Fällig war: {date}{time}",
        "line_time": " · 🕐 {time} Uhr",
        "line_others": "👥 Zusammen mit {names}",
        "line_repeat": "🔁 {label}",
        "and": "und",
        "r_day": "Täglich",
        "r_week": "Wöchentlich",
        "r_week2": "Alle 2 Wochen",
        "r_month": "Monatlich",
        "r_year": "Jährlich",
        "r_custom_day": "Alle {n} Tage",
        "r_custom_week": "Alle {n} Wochen",
        "r_custom_month": "Alle {n} Monate",
        "r_custom_year": "Alle {n} Jahre",
    },
    "en": {
        "today_title": "🔔 Due today: {title}",
        "today_body": "",
        "tomorrow_title": "⏰ Due tomorrow: {title}",
        "tomorrow_body": "",
        "soon_title": "📌 Due soon: {title}",
        "soon_body": "",
        "overdue_title": "⚠️ Overdue: {title}",
        "overdue_1_body": "Open since yesterday",
        "overdue_n_body": "Open for {days} days",
        "assigned_title": "📋 New task from {who}",
        "assigned_anon_title": "📋 New task for you",
        "done_title": "✅ Done: {title}",
        "done_body": "By {who}",
        "done_anon_body": "",
        "snooze_title": "🔔 Reminder: {title}",
        "snooze_body": "Reminder as requested",
        "list_general": "General",
        "line_list": "{list}",
        "turn_title": "🔄 Your turn: {title}",
        "turn_body": "",
        "turn_who_body": "{who} did the last round",
        "line_rotation": "🔄 In turns: {names}",
        "act_done": "✅ Done",
        "act_snooze": "⏰ Remind tomorrow",
        "line_priority": "❗ High priority",
        "line_category": "🏷️ {category}",
        "line_notes": "📝 {notes}",
        "line_date": "📅 {date}{time}",
        "line_due": "📅 Due: {date}{time}",
        "line_was": "📅 Was due: {date}{time}",
        "line_time": " · 🕐 {time}",
        "line_others": "👥 Together with {names}",
        "line_repeat": "🔁 {label}",
        "and": "and",
        "r_day": "Daily",
        "r_week": "Weekly",
        "r_week2": "Every 2 weeks",
        "r_month": "Monthly",
        "r_year": "Yearly",
        "r_custom_day": "Every {n} days",
        "r_custom_week": "Every {n} weeks",
        "r_custom_month": "Every {n} months",
        "r_custom_year": "Every {n} years",
    },
}


def resolve_language(hass: HomeAssistant, setting: str) -> str:
    """'auto' folgt der Sprache von Home Assistant."""
    if setting in MESSAGES:
        return setting
    return "de" if (hass.config.language or "en").lower().startswith("de") else "en"


def _t(lang: str, key: str, **values: Any) -> str:
    return MESSAGES.get(lang, MESSAGES["en"])[key].format(**values)


def action_labels(lang: str) -> tuple[str, str]:
    """Beschriftung der Knöpfe in der Benachrichtigung: (Erledigt, Morgen erinnern)."""
    return _t(lang, "act_done"), _t(lang, "act_snooze")


def format_date(lang: str, value: date) -> str:
    """Kurz mit Wochentag, z. B. „Mi., 16.12.2026“ bzw. „Wed, Dec 16“."""
    weekday = WEEKDAYS.get(lang, WEEKDAYS["en"])[value.weekday()]
    if lang == "de":
        return f"{weekday}., {value:%d.%m.%Y}"
    return f"{weekday}, {MONTHS_EN[value.month - 1]} {value.day}"


def has_emoji(name: str) -> bool:
    """Beginnt der Name mit einem eigenen Symbol? Dann ersetzt es den Ordner. (Wie EMOJI in der Karte.)"""
    return bool(name) and (unicodedata.category(name[0]) in ("So", "Cn") or "\u20e3" in name[1:3])


def general_list_name(lang: str) -> str:
    """Name der Standardliste in der jeweiligen Sprache."""
    return _t(lang, "list_general")


def _names(lang: str, names: list[str]) -> str:
    if len(names) <= 1:
        return "".join(names)
    return f"{', '.join(names[:-1])} {_t(lang, 'and')} {names[-1]}"


def _repeat_label(lang: str, repeat: dict[str, Any]) -> str:
    key = f"{repeat['unit']}:{repeat['every']}"
    preset = {"day:1": "r_day", "week:1": "r_week", "week:2": "r_week2", "month:1": "r_month", "year:1": "r_year"}.get(key)
    if preset:
        return _t(lang, preset)
    return _t(lang, f"r_custom_{repeat['unit']}", n=repeat["every"])


def build_notification(
    lang: str,
    kind: str,
    task: dict[str, Any],
    *,
    today: date | None = None,
    who: str | None = None,
    others: list[str] | None = None,
    days: int = 0,
    rotation_names: dict[str, str] | None = None,
    list_name: str | None = None,
) -> tuple[str, str]:
    """Titel und Text einer Benachrichtigung. kind: due | overdue | assigned | snooze | turn | done."""
    title = task["title"]
    due_date = None
    time_part = ""
    if task.get("due"):
        try:
            due_date = date.fromisoformat(task["due"][:10])
        except ValueError:
            due_date = None
        if len(task["due"]) > 10:
            time_part = _t(lang, "line_time", time=task["due"][11:16])
    date_text = format_date(lang, due_date) if due_date else None

    lines: list[str] = []
    if kind == "due" and due_date and today:
        delta = (due_date - today).days
        key = "today" if delta == 0 else "tomorrow" if delta == 1 else "soon"
        heading = _t(lang, f"{key}_title", title=title)
        lines.append(_t(lang, f"{key}_body"))
        lines.append(_t(lang, "line_date", date=date_text, time=time_part))
    elif kind == "overdue":
        heading = _t(lang, "overdue_title", title=title)
        lines.append(_t(lang, "overdue_1_body" if days == 1 else "overdue_n_body", days=days))
        if date_text:
            lines.append(_t(lang, "line_was", date=date_text, time=time_part))
    elif kind == "snooze":
        heading = _t(lang, "snooze_title", title=title)
        lines.append(_t(lang, "snooze_body"))
        if date_text:
            lines.append(_t(lang, "line_due", date=date_text, time=time_part))
    elif kind == "assigned":
        heading = (
            _t(lang, "assigned_title", who=who) if who else _t(lang, "assigned_anon_title")
        )
        lines.append(title)
        if date_text:
            lines.append(_t(lang, "line_due", date=date_text, time=time_part))
    elif kind == "turn":
        heading = _t(lang, "turn_title", title=title)
        lines.append(_t(lang, "turn_who_body", who=who) if who else _t(lang, "turn_body"))
        if date_text:
            lines.append(_t(lang, "line_due", date=date_text, time=time_part))
    else:  # done
        heading = _t(lang, "done_title", title=title)
        lines.append(_t(lang, "done_body", who=who) if who else _t(lang, "done_anon_body"))

    if task.get("rotation") and kind != "done":
        names = [rotation_names.get(p, p) for p in task["rotation"]] if rotation_names else task["rotation"]
        lines.append(_t(lang, "line_rotation", names=" → ".join(names)))
    if others and kind != "done":
        lines.append(_t(lang, "line_others", names=_names(lang, others)))
    if task.get("repeat") and kind != "done":
        lines.append(_t(lang, "line_repeat", label=_repeat_label(lang, task["repeat"])))
    if kind != "done":
        if list_name:
            label = _t(lang, "line_list", list=list_name)
            lines.append(label if has_emoji(list_name) else f"📂 {label}")
        if task.get("category"):
            lines.append(_t(lang, "line_category", category=task["category"]))
        if task.get("priority") == "high":
            lines.append(_t(lang, "line_priority"))
        if task.get("notes"):
            notes = task["notes"].strip().replace("\n", " ")
            lines.append(_t(lang, "line_notes", notes=notes if len(notes) <= 120 else notes[:117] + "…"))
    # Leere Zeilen (z. B. ohne Untertitel) weglassen. Ganz leer darf die Meldung nicht sein,
    # sonst zeigen manche Handys sie nicht an: dann steht der Aufgabentitel darunter.
    body = "\n".join(line for line in lines if line)
    return heading, body or title

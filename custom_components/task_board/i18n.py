"""Texte der Benachrichtigungen (Deutsch / Englisch)."""
from __future__ import annotations

from datetime import date

from homeassistant.core import HomeAssistant

MESSAGES: dict[str, dict[str, str]] = {
    "de": {
        "reminder_title": "Aufgabe bald fällig",
        "due_today": "„{title}“ ist heute fällig.",
        "due_tomorrow": "„{title}“ ist morgen fällig.",
        "due_on": "„{title}“ ist am {date} fällig.",
        "overdue_title": "Aufgabe überfällig",
        "overdue_1": "„{title}“ ist seit gestern überfällig.",
        "overdue_n": "„{title}“ ist seit {days} Tagen überfällig.",
        "assigned_title": "Neue Aufgabe",
        "assigned": "{who} hat dir „{title}“ zugewiesen.",
        "assigned_anon": "Dir wurde „{title}“ zugewiesen.",
        "done_title": "Aufgabe erledigt",
        "done": "{who} hat „{title}“ erledigt.",
        "done_anon": "„{title}“ wurde erledigt.",
    },
    "en": {
        "reminder_title": "Task due soon",
        "due_today": "“{title}” is due today.",
        "due_tomorrow": "“{title}” is due tomorrow.",
        "due_on": "“{title}” is due on {date}.",
        "overdue_title": "Task overdue",
        "overdue_1": "“{title}” has been overdue since yesterday.",
        "overdue_n": "“{title}” has been overdue for {days} days.",
        "assigned_title": "New task",
        "assigned": "{who} assigned “{title}” to you.",
        "assigned_anon": "“{title}” was assigned to you.",
        "done_title": "Task completed",
        "done": "{who} completed “{title}”.",
        "done_anon": "“{title}” was completed.",
    },
}


def resolve_language(hass: HomeAssistant, setting: str) -> str:
    """'auto' folgt der Sprache von Home Assistant."""
    if setting in MESSAGES:
        return setting
    return "de" if (hass.config.language or "en").lower().startswith("de") else "en"


def message(lang: str, key: str, **values) -> str:
    return MESSAGES.get(lang, MESSAGES["en"])[key].format(**values)


def format_date(lang: str, value: date) -> str:
    return value.strftime("%d.%m.%Y") if lang == "de" else value.strftime("%Y-%m-%d")

"""Konstanten für Task Board."""

DOMAIN = "task_board"

CONF_LANGUAGE = "language"
CONF_RETENTION_DAYS = "retention_days"
CONF_LEAD_DAYS = "reminder_lead_days"
CONF_REMINDER_TIME = "reminder_time"
CONF_REMIND_DUE_DAY = "remind_on_due_day"
CONF_REMIND_OVERDUE = "remind_overdue_daily"
CONF_NOTIFY_ASSIGN = "notify_on_assign"
CONF_NOTIFY_DONE = "notify_on_done"
CONF_DEFAULT_DUE = "default_due"
CONF_PERSONS = "persons"
CONF_NOTIFY = "notify_targets"
CONF_LISTS = "lists"
CONF_LIST_IDS = "list_ids"  # Name -> ID, nur wo die ID nicht aus dem Namen folgt (umbenannte Listen)
CONF_CARD_DESIGN = "card_design"

DEFAULT_LIST = "general"  # immer vorhandene Standardliste
DEFAULT_LANGUAGE = "auto"
DEFAULT_CARD_DESIGN = "classic"
DEFAULT_RETENTION_DAYS = 3
DEFAULT_LEAD_DAYS = 1
DEFAULT_REMINDER_TIME = "09:00:00"
DEFAULT_DUE = "tomorrow"

# Vorbelegung des Datums in der Karte (Tage ab heute, None = leer)
DUE_OFFSETS = {"none": None, "today": 0, "tomorrow": 1, "in_3_days": 3, "in_1_week": 7}

STORAGE_VERSION = 1
SIGNAL_UPDATED = f"{DOMAIN}_updated"
EVENT_REMINDER = f"{DOMAIN}_reminder"

PLATFORMS = ["sensor", "todo", "calendar"]

# Bei jedem Release zusammen mit manifest.json und FALLBACK_VERSION in task-board-card.js erhöhen (ein Test prüft das)
FRONTEND_VERSION = "0.12.0"
CARD_URL = "/task_board_static/task-board-card.js"
# Unter /api/, weil der Service Worker von Home Assistant dort nie etwas zwischenspeichert
LOADER_URL = "/api/task_board/card.js"
TEXTS_URL = "/task_board_static/translations"

"""Konstanten für Task Board."""

DOMAIN = "task_board"

CONF_RETENTION_DAYS = "retention_days"
CONF_LEAD_DAYS = "reminder_lead_days"
CONF_REMINDER_TIME = "reminder_time"
CONF_NOTIFY = "notify_targets"
CONF_PERSONS = "persons"

DEFAULT_RETENTION_DAYS = 3
DEFAULT_LEAD_DAYS = 1
DEFAULT_REMINDER_TIME = "09:00:00"

STORAGE_VERSION = 1
EVENT_REMINDER = f"{DOMAIN}_reminder"

FRONTEND_VERSION = "0.2.0"
CARD_URL = "/task_board_static/task-board-card.js"

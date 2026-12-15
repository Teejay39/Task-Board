"""Einrichtung und Optionen für Task Board."""
from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
    TimeSelector,
)

from .const import (
    CONF_LEAD_DAYS,
    CONF_NOTIFY,
    CONF_PERSONS,
    CONF_REMINDER_TIME,
    CONF_RETENTION_DAYS,
    DEFAULT_LEAD_DAYS,
    DEFAULT_REMINDER_TIME,
    DEFAULT_RETENTION_DAYS,
    DOMAIN,
)


def _number(minimum: int, maximum: int) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(min=minimum, max=maximum, step=1, mode=NumberSelectorMode.BOX)
    )


class TaskBoardConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            return self.async_create_entry(title="Task Board", data={})
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return TaskBoardOptionsFlow()


class TaskBoardOptionsFlow(OptionsFlow):
    """Schritt 1: allgemeine Einstellungen und Personen. Schritt 2: Benachrichtigungsdienste."""

    def __init__(self) -> None:
        self._options: dict = {}

    async def async_step_init(self, user_input=None):
        opts = self.config_entry.options

        if user_input is not None:
            self._options = {
                CONF_RETENTION_DAYS: int(user_input[CONF_RETENTION_DAYS]),
                CONF_LEAD_DAYS: int(user_input[CONF_LEAD_DAYS]),
                CONF_REMINDER_TIME: user_input[CONF_REMINDER_TIME],
                CONF_PERSONS: user_input.get(CONF_PERSONS, []),
            }
            return await self.async_step_notify()

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_RETENTION_DAYS,
                    default=opts.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS),
                ): _number(1, 365),
                vol.Required(
                    CONF_LEAD_DAYS, default=opts.get(CONF_LEAD_DAYS, DEFAULT_LEAD_DAYS)
                ): _number(0, 30),
                vol.Required(
                    CONF_REMINDER_TIME,
                    default=opts.get(CONF_REMINDER_TIME, DEFAULT_REMINDER_TIME),
                ): TimeSelector(),
                vol.Optional(
                    CONF_PERSONS, default=opts.get(CONF_PERSONS, [])
                ): EntitySelector(EntitySelectorConfig(domain="person", multiple=True)),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)

    async def async_step_notify(self, user_input=None):
        # Nur die ausgewählten Personen (leer = alle) bekommen ein Feld
        selected = self._options.get(CONF_PERSONS) or [
            s.entity_id for s in self.hass.states.async_all("person")
        ]
        labels: dict[str, str] = {}  # Feldbeschriftung -> entity_id
        for entity_id in selected:
            state = self.hass.states.get(entity_id)
            name = state.name if state else entity_id
            label = f"{name} – Benachrichtigungsdienst"
            if label in labels:  # doppelte Namen unterscheidbar halten
                label = f"{name} ({entity_id}) – Benachrichtigungsdienst"
            labels[label] = entity_id

        known: dict[str, str] = dict(self.config_entry.options.get(CONF_NOTIFY, {}))

        if user_input is not None:
            notify = dict(known)
            for label, entity_id in labels.items():
                value = (user_input.get(label) or "").strip()
                if value:
                    notify[entity_id] = value
                else:
                    notify.pop(entity_id, None)
            return self.async_create_entry(data={**self._options, CONF_NOTIFY: notify})

        schema = vol.Schema(
            {
                vol.Optional(label, default=known.get(entity_id, "")): TextSelector()
                for label, entity_id in labels.items()
            }
        )
        return self.async_show_form(step_id="notify", data_schema=schema)

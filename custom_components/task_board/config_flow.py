"""Einrichtung und Optionen für Task Board."""
from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
    TimeSelector,
)

from .const import (
    CONF_LEAD_DAYS,
    CONF_NOTIFY,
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
    async def async_step_init(self, user_input=None):
        persons = self.hass.states.async_all("person")

        if user_input is not None:
            notify = {}
            for state in persons:
                value = (user_input.pop(f"notify_{state.object_id}", "") or "").strip()
                if value:
                    notify[state.entity_id] = value
            user_input[CONF_RETENTION_DAYS] = int(user_input[CONF_RETENTION_DAYS])
            user_input[CONF_LEAD_DAYS] = int(user_input[CONF_LEAD_DAYS])
            return self.async_create_entry(data={**user_input, CONF_NOTIFY: notify})

        opts = self.config_entry.options
        known = opts.get(CONF_NOTIFY, {})
        schema = {
            vol.Required(
                CONF_RETENTION_DAYS, default=opts.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS)
            ): _number(1, 365),
            vol.Required(
                CONF_LEAD_DAYS, default=opts.get(CONF_LEAD_DAYS, DEFAULT_LEAD_DAYS)
            ): _number(0, 30),
            vol.Required(
                CONF_REMINDER_TIME, default=opts.get(CONF_REMINDER_TIME, DEFAULT_REMINDER_TIME)
            ): TimeSelector(),
        }
        for state in persons:
            schema[
                vol.Optional(f"notify_{state.object_id}", default=known.get(state.entity_id, ""))
            ] = TextSelector()

        return self.async_show_form(step_id="init", data_schema=vol.Schema(schema))

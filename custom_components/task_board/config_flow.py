"""Einrichtung und Optionen für Task Board."""
from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TimeSelector,
)

from .const import (
    CONF_CARD_DESIGN,
    CONF_DEFAULT_DUE,
    CONF_LANGUAGE,
    CONF_LEAD_DAYS,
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
    DEFAULT_REMINDER_TIME,
    DEFAULT_RETENTION_DAYS,
    DOMAIN,
    DUE_OFFSETS,
)
from .i18n import resolve_language

NO_SERVICE = "none"
HIDDEN_NOTIFY = {"send_message", "persistent_notification"}


def _number(minimum: int, maximum: int) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(min=minimum, max=maximum, step=1, mode=NumberSelectorMode.BOX)
    )


def _select(options: list[str], translation_key: str) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=options, mode=SelectSelectorMode.DROPDOWN, translation_key=translation_key
        )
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
    """Schritt 1: Einstellungen. Schritt 2: Benachrichtigungsdienste der Personen."""

    def __init__(self) -> None:
        self._options: dict = {}

    async def async_step_init(self, user_input=None):
        opts = self.config_entry.options

        if user_input is not None:
            self._options = {
                **user_input,
                CONF_RETENTION_DAYS: int(user_input[CONF_RETENTION_DAYS]),
                CONF_LEAD_DAYS: int(user_input[CONF_LEAD_DAYS]),
                CONF_PERSONS: user_input.get(CONF_PERSONS, []),
                CONF_LISTS: list(
                    dict.fromkeys(n.strip()[:40] for n in user_input.get(CONF_LISTS, []) if n and n.strip())
                ),
            }
            return await self.async_step_notify()

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_LANGUAGE, default=opts.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)
                ): _select(["auto", "de", "en"], "language"),
                vol.Required(
                    CONF_CARD_DESIGN, default=opts.get(CONF_CARD_DESIGN, DEFAULT_CARD_DESIGN)
                ): _select(["classic", "modern"], "card_design"),
                vol.Required(
                    CONF_RETENTION_DAYS,
                    default=opts.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS),
                ): _number(1, 365),
                vol.Required(
                    CONF_DEFAULT_DUE, default=opts.get(CONF_DEFAULT_DUE, DEFAULT_DUE)
                ): _select(list(DUE_OFFSETS), "default_due"),
                vol.Required(
                    CONF_LEAD_DAYS, default=opts.get(CONF_LEAD_DAYS, DEFAULT_LEAD_DAYS)
                ): _number(0, 30),
                vol.Required(
                    CONF_REMINDER_TIME,
                    default=opts.get(CONF_REMINDER_TIME, DEFAULT_REMINDER_TIME),
                ): TimeSelector(),
                vol.Required(
                    CONF_REMIND_DUE_DAY, default=opts.get(CONF_REMIND_DUE_DAY, False)
                ): BooleanSelector(),
                vol.Required(
                    CONF_REMIND_OVERDUE, default=opts.get(CONF_REMIND_OVERDUE, False)
                ): BooleanSelector(),
                vol.Required(
                    CONF_NOTIFY_ASSIGN, default=opts.get(CONF_NOTIFY_ASSIGN, True)
                ): BooleanSelector(),
                vol.Required(
                    CONF_NOTIFY_DONE, default=opts.get(CONF_NOTIFY_DONE, True)
                ): BooleanSelector(),
                vol.Optional(
                    CONF_PERSONS,
                    description={"suggested_value": opts.get(CONF_PERSONS, [])},
                ): EntitySelector(EntitySelectorConfig(domain="person", multiple=True)),
                vol.Optional(
                    CONF_LISTS,
                    description={"suggested_value": opts.get(CONF_LISTS, [])},
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=[], custom_value=True, multiple=True, mode=SelectSelectorMode.DROPDOWN
                    )
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)

    def _notify_service_options(self) -> list[dict[str, str]]:
        try:
            names = list(self.hass.services.async_services_for_domain("notify"))
        except AttributeError:  # ältere Home-Assistant-Versionen
            names = list(self.hass.services.async_services().get("notify", {}))
        names = sorted(
            (n for n in names if n not in HIDDEN_NOTIFY),
            key=lambda n: (not n.startswith("mobile_app_"), n),  # Handys zuerst
        )
        none_label = (
            "Keine Benachrichtigung"
            if resolve_language(self.hass, self._options.get(CONF_LANGUAGE, "auto")) == "de"
            else "No notification"
        )
        return [{"value": NO_SERVICE, "label": none_label}] + [
            {"value": f"notify.{n}", "label": f"notify.{n}"} for n in names
        ]

    async def async_step_notify(self, user_input=None):
        # Nur die ausgewählten Personen (leer = alle) bekommen ein Feld
        selected = self._options.get(CONF_PERSONS) or [
            s.entity_id for s in self.hass.states.async_all("person")
        ]
        labels: dict[str, str] = {}  # Feldbeschriftung -> entity_id
        suffix = (
            "Benachrichtigungsdienst"
            if resolve_language(self.hass, self._options.get(CONF_LANGUAGE, "auto")) == "de"
            else "notification service"
        )
        for entity_id in selected:
            state = self.hass.states.get(entity_id)
            name = state.name if state else entity_id
            label = f"{name} – {suffix}"
            if label in labels:  # doppelte Namen unterscheidbar halten
                label = f"{name} ({entity_id}) – {suffix}"
            labels[label] = entity_id

        known: dict[str, str] = dict(self.config_entry.options.get(CONF_NOTIFY, {}))

        if user_input is not None:
            notify = dict(known)
            for label, entity_id in labels.items():
                value = (user_input.get(label) or "").strip()
                if value and value != NO_SERVICE:
                    notify[entity_id] = value
                else:
                    notify.pop(entity_id, None)
            return self.async_create_entry(data={**self._options, CONF_NOTIFY: notify})

        options = self._notify_service_options()
        selector = SelectSelector(
            SelectSelectorConfig(options=options, custom_value=True, mode=SelectSelectorMode.DROPDOWN)
        )
        schema = vol.Schema(
            {
                vol.Optional(
                    label, description={"suggested_value": known.get(entity_id, NO_SERVICE)}
                ): selector
                for label, entity_id in labels.items()
            }
        )
        return self.async_show_form(step_id="notify", data_schema=schema)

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
    TextSelector,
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
    DEFAULT_LIST,
    DEFAULT_REMINDER_TIME,
    DEFAULT_RETENTION_DAYS,
    DOMAIN,
    DUE_OFFSETS,
)
from .i18n import resolve_language
from .manager import TaskManager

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


def _general_schema(options: dict) -> vol.Schema:
    """Sprache und Design: dieselben Felder bei der Einrichtung und unter „Allgemein“."""
    return vol.Schema(
        {
            vol.Required(CONF_LANGUAGE, default=options.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)): _select(
                ["auto", "de", "en"], "language"
            ),
            vol.Required(CONF_CARD_DESIGN, default=options.get(CONF_CARD_DESIGN, DEFAULT_CARD_DESIGN)): _select(
                ["classic", "modern"], "card_design"
            ),
        }
    )


class TaskBoardConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            return self.async_create_entry(title="Task Board", data={}, options=user_input)
        return self.async_show_form(step_id="user", data_schema=_general_schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return TaskBoardOptionsFlow()


class TaskBoardOptionsFlow(OptionsFlow):
    """Menü mit Kategorien: erst Allgemein und Benachrichtigungen (wie bei allen Integrationen), dann das Eigene."""

    async def async_step_init(self, user_input=None):
        options = ["general", "notifications", "tasks", "lists_persons"]
        if self._own_lists():
            options.append("rename_list")
        return self.async_show_menu(step_id="init", menu_options=[*options, "finish"])

    def _manager(self) -> TaskManager:
        # Nur für die Listen: liest und schreibt die Optionen, braucht keine geladenen Aufgaben
        return TaskManager(self.hass, self.config_entry)

    def _own_lists(self) -> list[dict[str, str]]:
        return [i for i in self._manager().list_defs() if i["id"] != DEFAULT_LIST]

    async def _save(self, changes: dict):
        """Sofort speichern und zurück ins Menü. Nur die Werte dieser Kategorie ändern sich, alle anderen bleiben."""
        self.hass.config_entries.async_update_entry(
            self.config_entry, options={**self.config_entry.options, **changes}
        )
        return await self.async_step_init()

    async def async_step_finish(self, user_input=None):
        """Dialog schließen. Gespeichert ist schon alles, auch wenn man ihn stattdessen mit dem X schließt."""
        return self.async_create_entry(data=dict(self.config_entry.options))

    async def async_step_general(self, user_input=None):
        if user_input is not None:
            return await self._save(user_input)
        return self.async_show_form(step_id="general", data_schema=_general_schema(self.config_entry.options))

    async def async_step_tasks(self, user_input=None):
        if user_input is not None:
            return await self._save({**user_input, CONF_RETENTION_DAYS: int(user_input[CONF_RETENTION_DAYS])})
        opts = self.config_entry.options
        schema = vol.Schema(
            {
                vol.Required(CONF_DEFAULT_DUE, default=opts.get(CONF_DEFAULT_DUE, DEFAULT_DUE)): _select(
                    list(DUE_OFFSETS), "default_due"
                ),
                vol.Required(
                    CONF_RETENTION_DAYS, default=opts.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS)
                ): _number(1, 365),
            }
        )
        return self.async_show_form(step_id="tasks", data_schema=schema)

    async def async_step_lists_persons(self, user_input=None):
        if user_input is not None:
            names = (n.strip()[:40] for n in user_input.get(CONF_LISTS, []))
            return await self._save(
                {
                    **self._manager().list_options(list(dict.fromkeys(n for n in names if n))),
                    CONF_PERSONS: user_input.get(CONF_PERSONS, []),
                }
            )
        opts = self.config_entry.options
        schema = vol.Schema(
            {
                vol.Optional(CONF_LISTS, description={"suggested_value": opts.get(CONF_LISTS, [])}): SelectSelector(
                    SelectSelectorConfig(options=[], custom_value=True, multiple=True, mode=SelectSelectorMode.DROPDOWN)
                ),
                vol.Optional(CONF_PERSONS, description={"suggested_value": opts.get(CONF_PERSONS, [])}): EntitySelector(
                    EntitySelectorConfig(domain="person", multiple=True)
                ),
            }
        )
        return self.async_show_form(step_id="lists_persons", data_schema=schema)

    async def async_step_rename_list(self, user_input=None):
        lists = self._own_lists()
        if user_input is not None:
            self._rename_id = user_input["list"]
            return await self.async_step_rename_name()
        schema = vol.Schema(
            {
                vol.Required("list", default=lists[0]["id"]): SelectSelector(
                    SelectSelectorConfig(
                        options=[{"value": i["id"], "label": i["name"]} for i in lists], mode=SelectSelectorMode.DROPDOWN
                    )
                )
            }
        )
        return self.async_show_form(step_id="rename_list", data_schema=schema)

    async def async_step_rename_name(self, user_input=None):
        errors: dict[str, str] = {}
        current = next((i["name"] for i in self._own_lists() if i["id"] == self._rename_id), "")
        if user_input is not None:
            current = user_input.get("name", "")
            error = self._manager().rename_list(self._rename_id, current)
            if error is None:
                return await self.async_step_init()
            errors["name"] = error
        schema = vol.Schema({vol.Optional("name", description={"suggested_value": current}): TextSelector()})
        return self.async_show_form(step_id="rename_name", data_schema=schema, errors=errors)

    def _notify_service_options(self) -> list[str]:
        try:
            names = list(self.hass.services.async_services_for_domain("notify"))
        except AttributeError:  # ältere Home-Assistant-Versionen
            names = list(self.hass.services.async_services().get("notify", {}))
        names = sorted(
            (n for n in names if n not in HIDDEN_NOTIFY),
            key=lambda n: (not n.startswith("mobile_app_"), n),  # Handys zuerst
        )
        return [f"notify.{n}" for n in names]

    def _phone_fields(self) -> dict[str, str]:
        """Feldbeschriftung -> Person. Nur die ausgewählten Personen (leer = alle) bekommen ein Feld."""
        opts = self.config_entry.options
        selected = opts.get(CONF_PERSONS) or [s.entity_id for s in self.hass.states.async_all("person")]
        german = resolve_language(self.hass, opts.get(CONF_LANGUAGE, "auto")) == "de"
        labels: dict[str, str] = {}
        for entity_id in selected:
            state = self.hass.states.get(entity_id)
            name = state.name if state else entity_id
            label = f"Handy von {name}" if german else f"Phone of {name}"
            if label in labels:  # doppelte Namen unterscheidbar halten
                label = f"{label} ({entity_id})"
            labels[label] = entity_id
        return labels

    async def async_step_notifications(self, user_input=None):
        opts = self.config_entry.options
        phones = self._phone_fields()
        known: dict[str, str] = dict(opts.get(CONF_NOTIFY, {}))

        if user_input is not None:
            for label, entity_id in phones.items():
                value = (user_input.pop(label, None) or "").strip()
                if value:
                    known[entity_id] = value
                else:
                    known.pop(entity_id, None)
            return await self._save({**user_input, CONF_LEAD_DAYS: int(user_input[CONF_LEAD_DAYS]), CONF_NOTIFY: known})

        def switch(key: str, default: bool) -> dict:
            return {vol.Required(key, default=opts.get(key, default)): BooleanSelector()}

        service = SelectSelector(
            SelectSelectorConfig(
                options=self._notify_service_options(), custom_value=True, mode=SelectSelectorMode.DROPDOWN
            )
        )
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_REMINDER_TIME, default=opts.get(CONF_REMINDER_TIME, DEFAULT_REMINDER_TIME)
                ): TimeSelector(),
                vol.Required(CONF_LEAD_DAYS, default=opts.get(CONF_LEAD_DAYS, DEFAULT_LEAD_DAYS)): _number(0, 30),
                **switch(CONF_REMIND_DUE_DAY, False),
                **switch(CONF_REMIND_OVERDUE, False),
                **switch(CONF_NOTIFY_ASSIGN, True),
                **switch(CONF_NOTIFY_DONE, True),
                **{
                    vol.Optional(label, description={"suggested_value": known.get(entity_id)}): service
                    for label, entity_id in phones.items()
                },
            }
        )
        return self.async_show_form(step_id="notifications", data_schema=schema)

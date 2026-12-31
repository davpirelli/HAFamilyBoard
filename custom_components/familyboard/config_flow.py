"""Configurazione da interfaccia: impostazioni generali, attività e bambini."""
from __future__ import annotations

from collections.abc import Callable
import re
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.const import CONF_ICON, CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector
from homeassistant.util import dt as dt_util

from .const import (
    CONF_ANNOUNCE_EVENTS,
    CONF_ANNOUNCE_TIME,
    CONF_MAX_STARS,
    CONF_MESSAGE_LANGUAGE,
    CONF_NOTIFY_ENTITIES,
    CONF_NOTIFY_PERSONS,
    CONF_PARENTS,
    CONF_PERSON,
    CONF_PIN,
    CONF_REMINDER,
    CONF_REPEAT_WEEKS,
    CONF_REWARD,
    CONF_ROTATION,
    CONF_ROTATION_WEEKS,
    CONF_SPEAKERS,
    CONF_START_DATE,
    CONF_TEAMS,
    CONF_TTS_ENGINE,
    CONF_WEEKDAYS,
    DEFAULT_MAX_STARS,
    DOMAIN,
    LANGUAGE_AUTO,
    MAX_TEAMS,
    ROTATION_EACH_TIME,
    ROTATION_WEEKS,
    SUBENTRY_CHILD,
    SUBENTRY_CHORE,
    WEEKDAYS,
)

PERSONS = selector.EntitySelector(selector.EntitySelectorConfig(domain="person", multiple=True))


def _number(minimum: int, maximum: int) -> selector.NumberSelector:
    """Campo numerico intero."""
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=minimum, max=maximum, step=1, mode=selector.NumberSelectorMode.BOX
        )
    )


GENERAL_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_PARENTS): PERSONS,
        vol.Required(CONF_MESSAGE_LANGUAGE, default=LANGUAGE_AUTO): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[LANGUAGE_AUTO, "en", "it"],
                mode=selector.SelectSelectorMode.DROPDOWN,
                translation_key=CONF_MESSAGE_LANGUAGE,
            )
        ),
        vol.Required(CONF_NOTIFY_PERSONS, default=True): selector.BooleanSelector(),
        vol.Optional(CONF_NOTIFY_ENTITIES): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="notify", multiple=True)
        ),
    }
)

PIN_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_PIN): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
        )
    }
)

VOICE_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_SPEAKERS): selector.EntitySelector(
            selector.EntitySelectorConfig(
                domain=["media_player", "assist_satellite"], multiple=True
            )
        ),
        vol.Optional(CONF_TTS_ENGINE): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="tts")
        ),
        vol.Optional(CONF_ANNOUNCE_TIME): selector.TimeSelector(),
        vol.Required(CONF_ANNOUNCE_EVENTS, default=False): selector.BooleanSelector(),
    }
)

CHORE_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_NAME): selector.TextSelector(),
        vol.Required(CONF_ICON, default="mdi:broom"): selector.IconSelector(),
        vol.Required(CONF_WEEKDAYS, default=WEEKDAYS): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=WEEKDAYS,
                multiple=True,
                mode=selector.SelectSelectorMode.LIST,
                translation_key=CONF_WEEKDAYS,
            )
        ),
        vol.Required("team_1"): PERSONS,
        **{vol.Optional(f"team_{i}"): PERSONS for i in range(2, MAX_TEAMS + 1)},
        vol.Required(CONF_ROTATION, default=ROTATION_EACH_TIME): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[ROTATION_EACH_TIME, ROTATION_WEEKS],
                mode=selector.SelectSelectorMode.LIST,
                translation_key=CONF_ROTATION,
            )
        ),
        vol.Required(CONF_ROTATION_WEEKS, default=1): _number(1, 12),
        vol.Required(CONF_REPEAT_WEEKS, default=1): _number(1, 12),
        vol.Required(CONF_START_DATE): selector.DateSelector(),
        vol.Optional(CONF_REMINDER): selector.TimeSelector(),
    }
)

CHILD_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_PERSON): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="person")
        ),
        vol.Required(CONF_MAX_STARS, default=DEFAULT_MAX_STARS): _number(1, 50),
        vol.Optional(CONF_REWARD): selector.TextSelector(),
    }
)


def _general_errors(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, str]:
    """I genitori devono avere un utente, altrimenti non potrebbero dare stelline."""
    if not data[CONF_PARENTS]:
        return {CONF_PARENTS: "persons_required"}
    for person in data[CONF_PARENTS]:
        state = hass.states.get(person)
        if state is None or not state.attributes.get("user_id"):
            return {CONF_PARENTS: "parent_without_user"}
    return {}


def _pin_errors(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, str]:
    """Il PIN è facoltativo; se presente ha da 4 a 8 cifre."""
    pin = data.get(CONF_PIN)
    if pin and not re.fullmatch(r"[0-9]{4,8}", pin):
        return {CONF_PIN: "pin_format"}
    return {}


def _voice_errors(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, str]:
    """Gli altoparlanti hanno bisogno di una voce, i satelliti Assist no."""
    players = any(s.startswith("media_player.") for s in data.get(CONF_SPEAKERS, []))
    if players and not data.get(CONF_TTS_ENGINE):
        return {CONF_TTS_ENGINE: "tts_required"}
    return {}


class FamilyBoardConfigFlow(ConfigFlow, domain=DOMAIN):
    """Prima configurazione."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Genitori e notifiche."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _general_errors(self.hass, user_input)
            if not errors:
                return self.async_create_entry(title="FamilyBoard", data={}, options=user_input)
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(GENERAL_SCHEMA, user_input),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Modifica delle impostazioni generali."""
        return FamilyBoardOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Elementi che si possono aggiungere dalla pagina dell'integrazione."""
        return {SUBENTRY_CHORE: ChoreFlow, SUBENTRY_CHILD: ChildFlow}


class FamilyBoardOptionsFlow(OptionsFlow):
    """Impostazioni, divise per argomento."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Scelta dell'argomento."""
        return self.async_show_menu(step_id="init", menu_options=["general", "pin", "voice"])

    async def async_step_general(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Genitori e notifiche."""
        return self._step("general", GENERAL_SCHEMA, _general_errors, user_input)

    async def async_step_pin(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """PIN per le stelline."""
        return self._step("pin", PIN_SCHEMA, _pin_errors, user_input)

    async def async_step_voice(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Annunci vocali."""
        return self._step("voice", VOICE_SCHEMA, _voice_errors, user_input)

    def _step(
        self,
        step_id: str,
        schema: vol.Schema,
        validate: Callable[[HomeAssistant, dict[str, Any]], dict[str, str]],
        user_input: dict[str, Any] | None,
    ) -> ConfigFlowResult:
        """Mostra o salva un argomento, lasciando invariati gli altri."""
        errors: dict[str, str] = {}
        options = self.config_entry.options
        if user_input is not None:
            errors = validate(self.hass, user_input)
            if not errors:
                # I campi svuotati non arrivano nel form: vanno tolti anche dai dati salvati
                others = {k: v for k, v in options.items() if k not in schema.schema}
                return self.async_create_entry(data={**others, **user_input})
        return self.async_show_form(
            step_id=step_id,
            data_schema=self.add_suggested_values_to_schema(schema, user_input or options),
            errors=errors,
        )


class _BoardSubentryFlow(ConfigSubentryFlow):
    """Parte comune ai flussi di attività e bambini: creazione e modifica."""

    schema: vol.Schema
    subentry_type: str

    def _defaults(self) -> dict[str, Any]:
        """Valori proposti per un nuovo elemento."""
        return {}

    def _to_form(self, data: dict[str, Any]) -> dict[str, Any]:
        """Dati salvati -> campi del form."""
        return data

    def _parse(self, user_input: dict[str, Any]) -> tuple[str, dict[str, Any], dict[str, str]]:
        """Campi del form -> (titolo, dati, errori)."""
        raise NotImplementedError

    def _others(self) -> list[dict[str, Any]]:
        """Dati degli altri elementi dello stesso tipo, per evitare duplicati."""
        current = (
            self._get_reconfigure_subentry().subentry_id
            if self.source == "reconfigure"
            else None
        )
        return [
            dict(sub.data)
            for sub in self._get_entry().subentries.values()
            if sub.subentry_type == self.subentry_type and sub.subentry_id != current
        ]

    def _show(
        self, step_id: str, values: dict[str, Any], errors: dict[str, str]
    ) -> SubentryFlowResult:
        return self.async_show_form(
            step_id=step_id,
            data_schema=self.add_suggested_values_to_schema(self.schema, values),
            errors=errors,
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Nuovo elemento."""
        errors: dict[str, str] = {}
        if user_input is not None:
            title, data, errors = self._parse(user_input)
            if not errors:
                return self.async_create_entry(title=title, data=data)
        return self._show("user", user_input or self._defaults(), errors)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Modifica di un elemento esistente."""
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        if user_input is not None:
            title, data, errors = self._parse(user_input)
            if not errors:
                return self.async_update_and_abort(
                    self._get_entry(), subentry, title=title, data=data
                )
        return self._show("reconfigure", user_input or self._to_form(dict(subentry.data)), errors)


class ChoreFlow(_BoardSubentryFlow):
    """Attività a turno."""

    schema = CHORE_SCHEMA
    subentry_type = SUBENTRY_CHORE

    def _defaults(self) -> dict[str, Any]:
        return {CONF_START_DATE: dt_util.now().date().isoformat()}

    def _to_form(self, data: dict[str, Any]) -> dict[str, Any]:
        teams = data.pop(CONF_TEAMS)
        return {**data, **{f"team_{i}": team for i, team in enumerate(teams, 1)}}

    def _parse(self, user_input: dict[str, Any]) -> tuple[str, dict[str, Any], dict[str, str]]:
        data = dict(user_input)
        errors: dict[str, str] = {}
        name = data[CONF_NAME] = data[CONF_NAME].strip()
        # Le squadre lasciate vuote vengono ignorate
        fields = [data.pop(f"team_{i}", None) for i in range(1, MAX_TEAMS + 1)]
        data[CONF_TEAMS] = [team for team in fields if team]
        data[CONF_ROTATION_WEEKS] = int(data[CONF_ROTATION_WEEKS])
        data[CONF_REPEAT_WEEKS] = int(data[CONF_REPEAT_WEEKS])

        if not name:
            errors[CONF_NAME] = "name_required"
        elif any(o[CONF_NAME].casefold() == name.casefold() for o in self._others()):
            errors[CONF_NAME] = "name_exists"
        if not data[CONF_WEEKDAYS]:
            errors[CONF_WEEKDAYS] = "weekdays_required"
        if not fields[0]:
            errors["team_1"] = "persons_required"
        return name, data, errors


class ChildFlow(_BoardSubentryFlow):
    """Bambino con le stelline."""

    schema = CHILD_SCHEMA
    subentry_type = SUBENTRY_CHILD

    def _parse(self, user_input: dict[str, Any]) -> tuple[str, dict[str, Any], dict[str, str]]:
        data = {**user_input, CONF_MAX_STARS: int(user_input[CONF_MAX_STARS])}
        person = data[CONF_PERSON]
        errors: dict[str, str] = {}
        if any(o[CONF_PERSON] == person for o in self._others()):
            errors[CONF_PERSON] = "child_exists"
        state = self.hass.states.get(person)
        return state.name if state else person, data, errors

"""Annunci vocali su altoparlanti e satelliti Assist."""
from __future__ import annotations

from datetime import datetime, time
import logging
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import language as language_util

from .board import Board
from .const import (
    CONF_ANNOUNCE_EVENTS,
    CONF_ANNOUNCE_TIME,
    CONF_SPEAKERS,
    CONF_TTS_ENGINE,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

TEXTS = {
    "it": {
        "and": " e ",
        "intro": "Compiti di oggi.",
        "chore": "{name}: {persons}.",
        "none": "Oggi non ci sono compiti da fare.",
    },
    "en": {
        "and": " and ",
        "intro": "Today's chores.",
        "chore": "{name}: {persons}.",
        "none": "There are no chores left today.",
    },
}


class Announcer:
    """Legge ad alta voce compiti, promemoria e premi."""

    def __init__(self, hass: HomeAssistant, board: Board) -> None:
        self.hass = hass
        self.board = board
        options = board.entry.options
        speakers: list[str] = options.get(CONF_SPEAKERS, [])
        self._players = [s for s in speakers if s.startswith("media_player.")]
        self._satellites = [s for s in speakers if s.startswith("assist_satellite.")]
        self._engine: str | None = options.get(CONF_TTS_ENGINE)
        self._time: str | None = options.get(CONF_ANNOUNCE_TIME)
        self.announce_events: bool = options.get(CONF_ANNOUNCE_EVENTS, False)

    @property
    def _t(self) -> dict[str, str]:
        return TEXTS.get(self.board.language, TEXTS["en"])

    @callback
    def async_start(self) -> None:
        """Programma il riepilogo giornaliero, se richiesto."""
        if not self._time or not (self._players or self._satellites):
            return
        at = time.fromisoformat(self._time)

        async def _daily(_now: datetime) -> None:
            # Senza compiti da fare si resta in silenzio
            if any(not c["done"] for c in self.board.chores_on(self.board.today)):
                await self.async_say(self.summary())

        self.board.entry.async_on_unload(
            async_track_time_change(
                self.hass, _daily, hour=at.hour, minute=at.minute, second=0
            )
        )

    def join(self, names: list[str]) -> str:
        """Elenco da leggere: "Papà, Emma e Luca"."""
        if len(names) < 2:
            return "".join(names)
        return ", ".join(names[:-1]) + self._t["and"] + names[-1]

    def summary(self) -> str:
        """Compiti di oggi ancora da fare, con chi è di turno."""
        todo = [c for c in self.board.chores_on(self.board.today) if not c["done"]]
        if not todo:
            return self._t["none"]
        return " ".join(
            [
                self._t["intro"],
                *(
                    self._t["chore"].format(
                        name=c["name"], persons=self.join(c["person_names"])
                    )
                    for c in todo
                ),
            ]
        )

    async def async_announce(self, message: str | None) -> None:
        """Azione familyboard.announce: messaggio libero o riepilogo di oggi."""
        if not (self._players or self._satellites):
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="voice_not_configured"
            )
        await self.async_say(message or self.summary())

    def _voice_language(self) -> str | None:
        """Lingua da chiedere alla voce, se quella predefinita non è la lingua dei testi."""
        if "tts" not in self.hass.config.components:
            return None
        from homeassistant.components.tts import get_engine_instance

        engine = get_engine_instance(self.hass, self._engine)
        if engine is None:
            return None
        wanted = self.board.language
        # La variante scelta dall'utente (es. it-CH) resta valida
        if (engine.default_language or "").replace("_", "-").split("-")[0] == wanted:
            return None
        matches = language_util.matches(
            wanted, engine.supported_languages or [], country=self.hass.config.country
        )
        return matches[0] if matches else None

    async def async_say(self, message: str) -> None:
        """Pronuncia il messaggio; un dispositivo guasto non blocca gli altri."""
        calls: list[tuple[str, str, dict[str, Any]]] = []
        if self._players and self._engine:
            language = self._voice_language()
            calls.append(
                (
                    "tts",
                    "speak",
                    {
                        "entity_id": self._engine,
                        "media_player_entity_id": self._players,
                        "message": message,
                        **({"language": language} if language else {}),
                    },
                )
            )
        if self._satellites:
            calls.append(
                (
                    "assist_satellite",
                    "announce",
                    {"entity_id": self._satellites, "message": message},
                )
            )
        for domain, service, data in calls:
            try:
                await self.hass.services.async_call(domain, service, data, blocking=True)
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning("Annuncio tramite %s.%s fallito: %s", domain, service, err)

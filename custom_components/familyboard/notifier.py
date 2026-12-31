"""Promemoria dei compiti e avviso di premio raggiunto."""
from __future__ import annotations

from datetime import date, datetime, time
import logging
from typing import Any

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import slugify

from .announcer import Announcer
from .board import Board
from .const import (
    ACTION_DONE,
    CONF_NOTIFY_ENTITIES,
    CONF_NOTIFY_PERSONS,
    DOMAIN,
    EVENT_REWARD_REACHED,
)
from .rotation import Chore

_LOGGER = logging.getLogger(__name__)

MESSAGES = {
    "it": {
        "reminder": "Promemoria: {name}",
        "turn": "Oggi tocca a {persons}.",
        "done": "Fatto",
        "reward_title": "{name} ha tutte le stelline!",
        "reward": "Premio: {reward}.",
        "reward_none": "{stars} stelline su {max_stars}.",
    },
    "en": {
        "reminder": "Reminder: {name}",
        "turn": "Today it's up to {persons}.",
        "done": "Done",
        "reward_title": "{name} has all the stars!",
        "reward": "Reward: {reward}.",
        "reward_none": "{stars} stars out of {max_stars}.",
    },
}


class Notifier:
    """Invia le notifiche e gestisce il pulsante "Fatto" dell'app Companion."""

    def __init__(self, hass: HomeAssistant, board: Board, announcer: Announcer) -> None:
        self.hass = hass
        self.announcer = announcer
        self.board = board
        options = board.entry.options
        self._entities: list[str] = list(options.get(CONF_NOTIFY_ENTITIES, []))
        self._to_persons: bool = options.get(CONF_NOTIFY_PERSONS, True)

    @property
    def _t(self) -> dict[str, str]:
        lang = (self.hass.config.language or "en").split("-")[0]
        return MESSAGES.get(lang, MESSAGES["en"])

    @callback
    def async_start(self) -> None:
        """Programma i promemoria; tutto viene annullato all'unload della entry."""
        entry = self.board.entry
        for chore in self.board.chores.values():
            if chore.reminder:
                entry.async_on_unload(self._schedule(chore, time.fromisoformat(chore.reminder)))
        entry.async_on_unload(
            self.hass.bus.async_listen(f"{DOMAIN}_{EVENT_REWARD_REACHED}", self._on_reward)
        )
        entry.async_on_unload(
            self.hass.bus.async_listen("mobile_app_notification_action", self._on_action)
        )

    def _schedule(self, chore: Chore, at: time):
        """Promemoria giornaliero, inviato solo se il compito è previsto e non fatto."""

        async def _remind(_now: datetime) -> None:
            today = self.board.today
            if not chore.is_due(today) or self.board.is_done(chore, today):
                return
            persons = self.board.persons_for(chore, today)
            names = ", ".join(self.board.person_name(p) for p in persons)
            title = self._t["reminder"].format(name=chore.name)
            message = self._t["turn"].format(persons=names)
            await self._async_announce(title, message)
            await self._async_send(
                title,
                message,
                persons,
                {
                    "tag": f"{DOMAIN}_{chore.id}",
                    "actions": [
                        {
                            "action": f"{ACTION_DONE}:{chore.id}:{today.isoformat()}",
                            "title": self._t["done"],
                        }
                    ],
                },
            )

        return async_track_time_change(
            self.hass, _remind, hour=at.hour, minute=at.minute, second=0
        )

    async def _on_reward(self, event: Event) -> None:
        """Avvisa i genitori quando un bambino raggiunge il massimo."""
        key = "reward" if event.data["reward"] else "reward_none"
        title = self._t["reward_title"].format(**event.data)
        message = self._t[key].format(**event.data)
        await self._async_announce(title, message)
        await self._async_send(title, message, self.board.parents)

    async def _async_announce(self, title: str, message: str) -> None:
        """Legge l'avviso anche ad alta voce, se richiesto."""
        if self.announcer.announce_events:
            await self.announcer.async_say(f"{title.rstrip('.!')}. {message}")

    async def _on_action(self, event: Event) -> None:
        """Pulsante "Fatto" premuto su una notifica."""
        prefix, _, rest = str(event.data.get("action", "")).partition(":")
        if prefix != ACTION_DONE:
            return
        chore_id, _, day = rest.partition(":")
        try:
            await self.board.async_set_done(
                chore_id, date.fromisoformat(day), True, event.context
            )
        except (HomeAssistantError, ValueError) as err:
            # Attività eliminata o modificata dopo l'invio della notifica
            _LOGGER.warning("Azione dalla notifica ignorata: %s", err)

    def _mobile_services(self, person: str) -> set[str]:
        """Servizi notify dell'app Companion sui dispositivi tracciati di una persona."""
        state = self.hass.states.get(person)
        services: set[str] = set()
        ent_reg = er.async_get(self.hass)
        dev_reg = dr.async_get(self.hass)
        for tracker in state.attributes.get("device_trackers", []) if state else []:
            entity = ent_reg.async_get(tracker)
            device = dev_reg.async_get(entity.device_id) if entity and entity.device_id else None
            if device is None:
                continue
            for entry_id in device.config_entries:
                entry = self.hass.config_entries.async_get_entry(entry_id)
                if entry is None or entry.domain != "mobile_app":
                    continue
                service = f"mobile_app_{slugify(entry.data.get('device_name'))}"
                if self.hass.services.has_service("notify", service):
                    services.add(service)
        return services

    async def _async_send(
        self, title: str, message: str, persons: list[str], data: dict[str, Any] | None = None
    ) -> None:
        """Invia ai telefoni delle persone e alle entità notify comuni."""
        calls: list[tuple[str, dict[str, Any]]] = []
        if self._to_persons:
            targets = set().union(*(self._mobile_services(p) for p in persons))
            calls += [
                (service, {"title": title, "message": message, "data": data or {}})
                for service in sorted(targets)
            ]
        if self._entities:
            calls.append(
                (
                    "send_message",
                    {"entity_id": self._entities, "title": title, "message": message},
                )
            )
        for service, payload in calls:
            try:
                await self.hass.services.async_call("notify", service, payload, blocking=True)
            except Exception as err:  # noqa: BLE001 - un canale guasto non blocca gli altri
                _LOGGER.warning("Notifica tramite notify.%s fallita: %s", service, err)

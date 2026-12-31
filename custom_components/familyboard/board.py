"""Stato della famiglia: compiti fatti, turni scambiati e stelline."""
from __future__ import annotations

from datetime import date, datetime, timedelta
import hmac
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ICON, CONF_NAME
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_MAX_STARS,
    CONF_MESSAGE_LANGUAGE,
    CONF_PARENTS,
    CONF_PERSON,
    CONF_PIN,
    CONF_REMINDER,
    CONF_REPEAT_WEEKS,
    CONF_REWARD,
    CONF_ROTATION,
    CONF_ROTATION_WEEKS,
    CONF_START_DATE,
    CONF_TEAMS,
    CONF_WEEKDAYS,
    DOMAIN,
    EVENT_CHORE_COMPLETED,
    EVENT_CHORE_REOPENED,
    EVENT_REWARD_REACHED,
    EVENT_REWARD_REDEEMED,
    EVENT_STAR_ADDED,
    EVENT_STAR_REMOVED,
    EVENT_TURN_SWAPPED,
    KEEP_DAYS,
    KEEP_HISTORY,
    LANGUAGE_AUTO,
    PIN_LOCK_SECONDS,
    PIN_MAX_ATTEMPTS,
    SIGNAL_EVENT,
    SIGNAL_UPDATE,
    STORAGE_KEY,
    STORAGE_VERSION,
    SUBENTRY_CHILD,
    SUBENTRY_CHORE,
    WEEKDAYS,
)
from .rotation import Chore

if TYPE_CHECKING:
    from .announcer import Announcer


def _error(key: str, **placeholders: str) -> ServiceValidationError:
    """Errore tradotto mostrato all'utente."""
    return ServiceValidationError(
        translation_domain=DOMAIN,
        translation_key=key,
        translation_placeholders=placeholders,
    )


async def async_get_board(hass: HomeAssistant) -> Board:
    """Board attiva; se è in corso un ricaricamento ne attende la fine."""
    for entry in hass.config_entries.async_entries(DOMAIN):
        async with entry.setup_lock:
            pass
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        raise _error("not_loaded")
    return entries[0].runtime_data


class Board:
    """Unico punto che legge e modifica lo stato di FamilyBoard."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.announcer: Announcer  # assegnato durante il setup
        self.parents: list[str] = list(entry.options.get(CONF_PARENTS, []))
        self._pin: str | None = entry.options.get(CONF_PIN)
        # Utente -> (PIN sbagliati di fila, ora dell'ultimo)
        self._pin_failures: dict[str, tuple[int, datetime]] = {}
        self.chores: dict[str, Chore] = {}
        self.children: dict[str, dict[str, Any]] = {}
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, STORAGE_KEY.format(entry.entry_id)
        )
        self._done: dict[str, dict[str, Any]] = {}
        self._swaps: dict[str, dict[str, list[str]]] = {}
        self._stars: dict[str, dict[str, Any]] = {}

        for subentry in entry.subentries.values():
            data = subentry.data
            if subentry.subentry_type == SUBENTRY_CHORE:
                self.chores[subentry.subentry_id] = Chore(
                    id=subentry.subentry_id,
                    name=data[CONF_NAME],
                    icon=data[CONF_ICON],
                    weekdays=tuple(sorted(WEEKDAYS.index(d) for d in data[CONF_WEEKDAYS])),
                    teams=tuple(tuple(team) for team in data[CONF_TEAMS]),
                    rotation=data[CONF_ROTATION],
                    rotation_weeks=int(data[CONF_ROTATION_WEEKS]),
                    repeat_weeks=int(data[CONF_REPEAT_WEEKS]),
                    start=date.fromisoformat(data[CONF_START_DATE]),
                    reminder=data.get(CONF_REMINDER),
                )
            elif subentry.subentry_type == SUBENTRY_CHILD:
                self.children[subentry.subentry_id] = dict(data)

    async def async_load(self) -> None:
        """Carica lo stato, scartando dati vecchi o di elementi eliminati."""
        stored = await self._store.async_load() or {}
        limit = (self.today - timedelta(days=KEEP_DAYS)).isoformat()

        def recent(section: str) -> dict[str, dict[str, Any]]:
            return {
                chore_id: {day: val for day, val in days.items() if day >= limit}
                for chore_id, days in stored.get(section, {}).items()
                if chore_id in self.chores
            }

        self._done = recent("done")
        self._swaps = recent("swaps")
        self._stars = {
            child_id: val
            for child_id, val in stored.get("stars", {}).items()
            if child_id in self.children
        }

    async def _async_commit(self) -> None:
        """Aggiorna le entità e salva subito su disco."""
        async_dispatcher_send(self.hass, SIGNAL_UPDATE)
        await self.async_save()

    async def async_save(self) -> None:
        """Scrive lo stato su disco, dopo eventuali scritture già in corso."""
        await self._store.async_save(
            {"done": self._done, "swaps": self._swaps, "stars": self._stars}
        )

    def _fire(self, event_type: str, data: dict[str, Any], context: Context | None) -> None:
        """Pubblica l'evento sul bus e sull'entità evento."""
        self.hass.bus.async_fire(f"{DOMAIN}_{event_type}", data, context=context)
        async_dispatcher_send(self.hass, SIGNAL_EVENT, event_type, data)

    # --- Persone -----------------------------------------------------------

    @property
    def language(self) -> str:
        """Lingua di notifiche e annunci: quella scelta, altrimenti quella di sistema."""
        chosen = self.entry.options.get(CONF_MESSAGE_LANGUAGE, LANGUAGE_AUTO)
        if chosen != LANGUAGE_AUTO:
            return chosen
        return (self.hass.config.language or "en").split("-")[0]

    @property
    def today(self) -> date:
        """Oggi nel fuso orario di Home Assistant."""
        return dt_util.now().date()

    def person_name(self, entity_id: str) -> str:
        """Nome leggibile di una persona."""
        state = self.hass.states.get(entity_id)
        return state.name if state else entity_id.partition(".")[2]

    def _actor(self, context: Context | None) -> str | None:
        """Persona collegata all'utente che ha eseguito l'azione."""
        if context is None or context.user_id is None:
            return None
        for state in self.hass.states.async_all("person"):
            if state.attributes.get("user_id") == context.user_id:
                return state.entity_id
        return None

    @property
    def pin_required(self) -> bool:
        """True se le stelline sono protette da PIN."""
        return bool(self._pin)

    def _check_parent(self, context: Context, pin: str | None) -> None:
        """Consente le stelline solo ai genitori.

        Con un PIN configurato conta solo quello: su un tablet condiviso l'utente
        collegato non dice chi sta davvero toccando lo schermo.
        Le automazioni non hanno un utente associato e sono ammesse: le può
        creare solo un amministratore.
        """
        if context.user_id is None:
            return
        if self._pin:
            self._check_pin(context.user_id, pin)
        elif self._actor(context) not in self.parents:
            raise Unauthorized(context=context)

    def _check_pin(self, user_id: str, pin: str | None) -> None:
        """Verifica il PIN, bloccando l'utente dopo troppi tentativi."""
        if not pin:
            raise _error("pin_required")
        now = dt_util.utcnow()
        failures, last = self._pin_failures.get(user_id, (0, now))
        if failures >= PIN_MAX_ATTEMPTS:
            if now - last < timedelta(seconds=PIN_LOCK_SECONDS):
                raise _error("pin_locked")
            failures = 0
        if not hmac.compare_digest(pin.encode(), self._pin.encode()):
            self._pin_failures[user_id] = (failures + 1, now)
            raise _error("pin_invalid")
        self._pin_failures.pop(user_id, None)

    # --- Compiti -----------------------------------------------------------

    def find_chore(self, ref: str) -> Chore:
        """Trova un'attività per id o per nome."""
        if ref in self.chores:
            return self.chores[ref]
        for chore in self.chores.values():
            if chore.name.casefold() == ref.strip().casefold():
                return chore
        raise _error("chore_not_found", name=ref)

    def persons_for(self, chore: Chore, day: date) -> list[str]:
        """Persone di turno, tenendo conto di eventuali scambi."""
        swapped = self._swaps.get(chore.id, {}).get(day.isoformat())
        return list(swapped or chore.teams[chore.team_index(day)])

    def is_done(self, chore: Chore, day: date) -> bool:
        """True se l'attività è stata completata in quel giorno."""
        return day.isoformat() in self._done.get(chore.id, {})

    def chores_on(self, day: date) -> list[dict[str, Any]]:
        """Compiti di un giorno, pronti per card e automazioni."""
        result = []
        key = day.isoformat()
        for chore in self.chores.values():
            if not chore.is_due(day):
                continue
            persons = self.persons_for(chore, day)
            done = self._done.get(chore.id, {}).get(key)
            result.append(
                {
                    "chore_id": chore.id,
                    "name": chore.name,
                    "icon": chore.icon,
                    "persons": persons,
                    "person_names": [self.person_name(p) for p in persons],
                    "reminder": chore.reminder,
                    "done": done is not None,
                    "done_by": done["by"] if done else None,
                    "swapped": key in self._swaps.get(chore.id, {}),
                    "can_swap": len(chore.teams) > 1,
                }
            )
        # Prima quelli con orario, poi in ordine alfabetico
        result.sort(key=lambda c: (c["reminder"] or "99", c["name"].casefold()))
        return result

    def _due_chore(self, ref: str, day: date) -> Chore:
        chore = self.find_chore(ref)
        if not chore.is_due(day):
            raise _error("chore_not_due", name=chore.name, date=day.isoformat())
        return chore

    async def async_set_done(
        self, ref: str, day: date | None, done: bool, context: Context | None
    ) -> None:
        """Segna un'attività come fatta o la riapre."""
        day = day or self.today
        chore = self._due_chore(ref, day)
        if self.is_done(chore, day) == done:
            return
        days = self._done.setdefault(chore.id, {})
        actor = self._actor(context)
        if done:
            days[day.isoformat()] = {"by": actor, "at": dt_util.utcnow().isoformat()}
        else:
            del days[day.isoformat()]
        self._fire(
            EVENT_CHORE_COMPLETED if done else EVENT_CHORE_REOPENED,
            {
                "chore_id": chore.id,
                "name": chore.name,
                "date": day.isoformat(),
                "persons": self.persons_for(chore, day),
                "by": actor,
            },
            context,
        )
        await self._async_commit()

    async def async_swap(
        self,
        ref: str,
        day: date | None,
        persons: list[str] | None,
        context: Context | None,
        restore: bool = False,
    ) -> None:
        """Cambia chi è di turno per un solo giorno; la rotazione non cambia.

        Con `restore` torna al turno previsto, senza `persons` passa alla
        squadra successiva.
        """
        day = day or self.today
        chore = self._due_chore(ref, day)
        planned = list(chore.teams[chore.team_index(day)])
        if restore:
            persons = planned
        elif persons is None:
            if len(chore.teams) < 2:
                raise _error("no_other_team", name=chore.name)
            teams = [list(team) for team in chore.teams]
            current = self.persons_for(chore, day)
            index = teams.index(current) if current in teams else chore.team_index(day)
            persons = teams[(index + 1) % len(teams)]

        swaps = self._swaps.setdefault(chore.id, {})
        persons = list(dict.fromkeys(persons))
        if set(persons) == set(planned):
            swaps.pop(day.isoformat(), None)
        else:
            swaps[day.isoformat()] = persons
        self._fire(
            EVENT_TURN_SWAPPED,
            {
                "chore_id": chore.id,
                "name": chore.name,
                "date": day.isoformat(),
                "persons": persons,
                "by": self._actor(context),
            },
            context,
        )
        await self._async_commit()

    # --- Stelline ----------------------------------------------------------

    def find_child(self, ref: str) -> str:
        """Trova un bambino per id, entità persona o nome."""
        if ref in self.children:
            return ref
        wanted = ref.strip().casefold()
        for child_id, child in self.children.items():
            person = child[CONF_PERSON]
            if wanted in (person, self.person_name(person).casefold()):
                return child_id
        raise _error("child_not_found", name=ref)

    def stars(self, child_id: str) -> int:
        """Stelline attuali."""
        return self._stars.get(child_id, {}).get("count", 0)

    def history(self, child_id: str) -> list[dict[str, Any]]:
        """Movimenti, dal più recente."""
        return list(reversed(self._stars.get(child_id, {}).get("history", [])))

    async def _async_record_stars(
        self, child_id: str, count: int, reason: str | None, event: str, context: Context
    ) -> None:
        """Salva il nuovo totale, aggiorna lo storico e pubblica gli eventi."""
        child = self.children[child_id]
        before = self.stars(child_id)
        actor = self._actor(context)
        record = self._stars.setdefault(child_id, {"count": 0, "history": []})
        record["count"] = count
        record["history"] = [
            *record["history"],
            {
                "type": event,
                "delta": count - before,
                "by": actor,
                "reason": reason,
                "at": dt_util.utcnow().isoformat(),
            },
        ][-KEEP_HISTORY:]

        data = {
            "child_id": child_id,
            "person": child[CONF_PERSON],
            "name": self.person_name(child[CONF_PERSON]),
            "stars": count,
            "max_stars": child[CONF_MAX_STARS],
            "reward": child.get(CONF_REWARD),
            "reason": reason,
            "by": actor,
        }
        self._fire(event, data, context)
        if event == EVENT_STAR_ADDED and before < child[CONF_MAX_STARS] <= count:
            self._fire(EVENT_REWARD_REACHED, data, context)
        await self._async_commit()

    async def async_change_stars(
        self,
        ref: str,
        delta: int,
        reason: str | None,
        context: Context,
        pin: str | None = None,
    ) -> None:
        """Aggiunge o toglie stelline, restando tra 0 e il massimo."""
        self._check_parent(context, pin)
        child_id = self.find_child(ref)
        before = self.stars(child_id)
        maximum = self.children[child_id][CONF_MAX_STARS]
        if delta > 0 and before >= maximum:
            raise _error("stars_full")
        if delta < 0 and before <= 0:
            raise _error("stars_empty")
        count = max(0, min(maximum, before + delta))
        await self._async_record_stars(
            child_id,
            count,
            reason,
            EVENT_STAR_ADDED if delta > 0 else EVENT_STAR_REMOVED,
            context,
        )

    async def async_redeem(
        self, ref: str, context: Context, pin: str | None = None
    ) -> None:
        """Premio consegnato: si riparte da zero."""
        self._check_parent(context, pin)
        child_id = self.find_child(ref)
        if self.stars(child_id) < self.children[child_id][CONF_MAX_STARS]:
            raise _error("reward_not_reached")
        await self._async_record_stars(child_id, 0, None, EVENT_REWARD_REDEEMED, context)

"""Calendario con i turni presenti e futuri."""
from __future__ import annotations

from datetime import date, datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .entity import FamilyBoardEntity
from .rotation import Chore

# Giorni in cui cercare il prossimo turno (copre la ripetizione massima di 12 settimane)
LOOKAHEAD_DAYS = 92


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Crea il calendario."""
    async_add_entities([ChoresCalendar(entry.runtime_data, "chores")])


class ChoresCalendar(FamilyBoardEntity, CalendarEntity):
    """Un evento di un giorno intero per ogni compito."""

    _attr_icon = "mdi:calendar-account"
    entity_id = "calendar.familyboard_chores"

    def _to_event(self, chore: Chore, day: date) -> CalendarEvent:
        names = ", ".join(
            self.board.person_name(p) for p in self.board.persons_for(chore, day)
        )
        return CalendarEvent(
            start=day,
            end=day + timedelta(days=1),
            summary=f"{chore.name}: {names}",
            uid=f"{chore.id}_{day.isoformat()}",
        )

    @property
    def event(self) -> CalendarEvent | None:
        """Prossimo compito ancora da fare."""
        today = self.board.today
        for offset in range(LOOKAHEAD_DAYS):
            day = today + timedelta(days=offset)
            for chore in self.board.chores.values():
                if chore.is_due(day) and not self.board.is_done(chore, day):
                    return self._to_event(chore, day)
        return None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Turni nell'intervallo richiesto (fine esclusa)."""
        events = []
        day = dt_util.as_local(start_date).date()
        last = dt_util.as_local(end_date - timedelta(microseconds=1)).date()
        while day <= last:
            events += [
                self._to_event(chore, day)
                for chore in self.board.chores.values()
                if chore.is_due(day)
            ]
            day += timedelta(days=1)
        return events

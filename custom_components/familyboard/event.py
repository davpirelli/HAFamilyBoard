"""Entità evento: ultima attività della famiglia, utile per le automazioni."""
from __future__ import annotations

from typing import Any

from homeassistant.components.event import EventEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import EVENT_TYPES, SIGNAL_EVENT
from .entity import FamilyBoardEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Crea l'entità evento."""
    async_add_entities([ActivityEvent(entry.runtime_data, "activity")])


class ActivityEvent(FamilyBoardEntity, EventEntity):
    """Registra compiti completati, turni scambiati e stelline."""

    _attr_icon = "mdi:bell-ring-outline"
    _attr_event_types = EVENT_TYPES
    entity_id = "event.familyboard_activity"

    async def async_added_to_hass(self) -> None:
        """Ascolta solo gli eventi: lo stato non cambia con la board."""
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_EVENT, self._on_event)
        )

    @callback
    def _on_event(self, event_type: str, data: dict[str, Any]) -> None:
        self._trigger_event(event_type, data)
        self.async_write_ha_state()

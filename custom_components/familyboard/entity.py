"""Classe base delle entità."""
from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .board import Board
from .const import DOMAIN, SIGNAL_UPDATE


class FamilyBoardEntity(Entity):
    """Entità del device FamilyBoard, aggiornata a ogni modifica dello stato."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, board: Board, key: str) -> None:
        self.board = board
        self._attr_translation_key = key
        self._attr_unique_id = f"{board.entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, board.entry.entry_id)},
            name="FamilyBoard",
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        """Ascolta gli aggiornamenti della board."""
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_UPDATE, self.async_write_ha_state)
        )

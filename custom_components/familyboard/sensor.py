"""Sensori: compiti di oggi e stelline di ogni bambino."""
from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import slugify

from .board import Board
from .const import CONF_MAX_STARS, CONF_PERSON, CONF_REWARD, DOMAIN
from .entity import FamilyBoardEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Crea i sensori."""
    board: Board = entry.runtime_data
    async_add_entities([TodaySensor(board)])
    for child_id in board.children:
        async_add_entities([StarsSensor(board, child_id)], config_subentry_id=child_id)


class TodaySensor(FamilyBoardEntity, SensorEntity):
    """Numero di compiti ancora da fare oggi, con il dettaglio negli attributi."""

    _attr_icon = "mdi:clipboard-check-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _unrecorded_attributes = frozenset({"chores", "tomorrow", "familyboard_type"})

    def __init__(self, board: Board) -> None:
        super().__init__(board, "today")
        self.entity_id = "sensor.familyboard_today"

    @property
    def native_value(self) -> int:
        """Compiti non ancora completati."""
        return sum(not chore["done"] for chore in self.board.chores_on(self.board.today))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Dettaglio usato dalla card."""
        today = self.board.today
        chores = self.board.chores_on(today)
        return {
            "familyboard_type": "today",
            "date": today.isoformat(),
            "total": len(chores),
            "chores": chores,
            "tomorrow": self.board.chores_on(today + timedelta(days=1)),
        }


class StarsSensor(FamilyBoardEntity, SensorEntity):
    """Stelline di un bambino. In sola lettura: si modificano con le azioni."""

    _attr_icon = "mdi:star"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _unrecorded_attributes = frozenset({"history", "parents", "pin_required", "familyboard_type"})

    def __init__(self, board: Board, child_id: str) -> None:
        super().__init__(board, "stars")
        self._child_id = child_id
        self._child = board.children[child_id]
        name = board.entry.subentries[child_id].title
        self._attr_unique_id = f"{child_id}_stars"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, child_id)},
            name=name,
            entry_type=DeviceEntryType.SERVICE,
        )
        self.entity_id = f"sensor.familyboard_stars_{slugify(name)}"

    @property
    def native_value(self) -> int:
        """Stelline attuali."""
        return self.board.stars(self._child_id)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Dettaglio usato dalla card."""
        maximum = self._child[CONF_MAX_STARS]
        return {
            "familyboard_type": "stars",
            "child_id": self._child_id,
            "person": self._child[CONF_PERSON],
            "max_stars": maximum,
            "reward": self._child.get(CONF_REWARD),
            "reward_reached": self.native_value >= maximum,
            "parents": self.board.parents,
            "pin_required": self.board.pin_required,
            "history": self.board.history(self._child_id)[:10],
        }

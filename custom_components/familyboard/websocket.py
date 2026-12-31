"""Comandi WebSocket usati dalle card."""
from __future__ import annotations

from datetime import timedelta
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .board import Board, async_get_board
from .const import DOMAIN, SIGNAL_UPDATE


@callback
def async_register(hass: HomeAssistant) -> None:
    """Registra i comandi."""
    websocket_api.async_register_command(hass, ws_subscribe_week)
    websocket_api.async_register_command(hass, ws_stars)


def _week(board: Board, offset: int) -> dict[str, Any]:
    """Compiti da lunedì a domenica; offset 0 = settimana corrente."""
    today = board.today
    monday = today - timedelta(days=today.weekday()) + timedelta(weeks=offset)
    days = [monday + timedelta(days=i) for i in range(7)]
    return {
        "today": today.isoformat(),
        "days": [{"date": d.isoformat(), "chores": board.chores_on(d)} for d in days],
    }


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/subscribe_week",
        vol.Optional("offset", default=0): vol.All(int, vol.Range(min=-8, max=52)),
    }
)
@websocket_api.async_response
async def ws_subscribe_week(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Invia la settimana e la rimanda a ogni modifica."""
    await async_get_board(hass)

    @callback
    def _send() -> None:
        # La board cambia a ogni ricaricamento: va sempre cercata quella attiva
        for entry in hass.config_entries.async_loaded_entries(DOMAIN):
            connection.send_event(msg["id"], _week(entry.runtime_data, msg["offset"]))

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL_UPDATE, _send)
    connection.send_result(msg["id"])
    _send()


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/stars",
        vol.Required("action"): vol.In(["add", "remove", "redeem"]),
        vol.Required("child"): str,
        vol.Optional("pin"): str,
    }
)
@websocket_api.async_response
async def ws_stars(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Modifica le stelline dalla card.

    Non è un'azione perché Home Assistant salva i dati delle azioni nel database,
    e il PIN vi finirebbe in chiaro.
    """
    board = await async_get_board(hass)
    context = connection.context(msg)
    pin = msg.get("pin")
    if msg["action"] == "redeem":
        await board.async_redeem(msg["child"], context, pin)
    else:
        delta = 1 if msg["action"] == "add" else -1
        await board.async_change_stars(msg["child"], delta, None, context, pin)
    connection.send_result(msg["id"])

"""FamilyBoard: compiti a turno e stelline per Home Assistant."""
from __future__ import annotations

from datetime import datetime
import logging
from pathlib import Path

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from . import websocket
from .announcer import Announcer
from .board import Board, async_get_board
from .const import DOMAIN, SIGNAL_UPDATE, STORAGE_KEY, STORAGE_VERSION
from .notifier import Notifier

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.CALENDAR, Platform.EVENT, Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

STATIC_PATH = "/familyboard_static"
CARD_FILE = "familyboard-cards.js"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Registra le azioni, disponibili anche se la entry non è caricata."""
    _async_register_services(hass)
    websocket.async_register(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Avvia FamilyBoard."""
    await _async_register_frontend(hass)

    board = Board(hass, entry)
    await board.async_load()
    entry.runtime_data = board
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    board.announcer = Announcer(hass, board)
    board.announcer.async_start()
    Notifier(hass, board, board.announcer).async_start()

    @callback
    def _loaded() -> None:
        """Le card settimana già aperte ricevono subito la nuova configurazione."""
        if entry.state is ConfigEntryState.LOADED:
            async_dispatcher_send(hass, SIGNAL_UPDATE)

    entry.async_on_unload(entry.async_on_state_change(_loaded))

    @callback
    def _new_day(_now: datetime) -> None:
        """A mezzanotte cambiano i compiti di oggi."""
        async_dispatcher_send(hass, SIGNAL_UPDATE)

    entry.async_on_unload(async_track_time_change(hass, _new_day, hour=0, minute=0, second=0))
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Opzioni, attività o bambini modificati."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Ferma FamilyBoard."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    # Un'azione può essere ancora in scrittura: senza attendere, il ricaricamento
    # leggerebbe da disco lo stato precedente e la modifica andrebbe persa.
    await entry.runtime_data.async_save()
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Integrazione rimossa: elimina i dati salvati."""
    await Store(hass, STORAGE_VERSION, STORAGE_KEY.format(entry.entry_id)).async_remove()


def _async_register_services(hass: HomeAssistant) -> None:
    """Registra le azioni familyboard.*."""

    async def set_chore_done(call: ServiceCall) -> None:
        await (await async_get_board(hass)).async_set_done(
            call.data["chore"], call.data.get("date"), call.data["done"], call.context
        )

    async def swap_turn(call: ServiceCall) -> None:
        await (await async_get_board(hass)).async_swap(
            call.data["chore"],
            call.data.get("date"),
            call.data.get("persons"),
            call.context,
            call.data["restore"],
        )

    async def add_star(call: ServiceCall) -> None:
        await (await async_get_board(hass)).async_change_stars(
            call.data["child"], call.data["amount"], call.data.get("reason"), call.context
        )

    async def remove_star(call: ServiceCall) -> None:
        await (await async_get_board(hass)).async_change_stars(
            call.data["child"], -call.data["amount"], call.data.get("reason"), call.context
        )

    async def redeem_reward(call: ServiceCall) -> None:
        await (await async_get_board(hass)).async_redeem(call.data["child"], call.context)

    async def announce(call: ServiceCall) -> None:
        await (await async_get_board(hass)).announcer.async_announce(call.data.get("message"))

    chore = {vol.Required("chore"): cv.string, vol.Optional("date"): cv.date}
    child = {vol.Required("child"): cv.string}
    star = {
        **child,
        vol.Optional("amount", default=1): vol.All(vol.Coerce(int), vol.Range(min=1, max=50)),
        vol.Optional("reason"): cv.string,
    }
    persons = vol.All(cv.entities_domain("person"), vol.Length(min=1))
    for name, handler, schema in (
        ("set_chore_done", set_chore_done, {**chore, vol.Optional("done", default=True): cv.boolean}),
        (
            "swap_turn",
            swap_turn,
            {
                **chore,
                vol.Optional("persons"): persons,
                vol.Optional("restore", default=False): cv.boolean,
            },
        ),
        ("add_star", add_star, star),
        ("remove_star", remove_star, star),
        ("redeem_reward", redeem_reward, child),
        ("announce", announce, {vol.Optional("message"): cv.string}),
    ):
        hass.services.async_register(DOMAIN, name, handler, vol.Schema(schema))


async def _async_register_frontend(hass: HomeAssistant) -> None:
    """Serve le card e le carica nel frontend, una sola volta per avvio."""
    flag = f"{DOMAIN}_frontend_registered"
    if hass.data.get(flag):
        return
    hass.data[flag] = True

    from homeassistant.components.frontend import add_extra_js_url
    from homeassistant.components.http import StaticPathConfig

    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_PATH, str(Path(__file__).parent / "www"), True)]
    )
    # La versione nell'URL forza il browser a scaricare le card aggiornate
    version = (await async_get_integration(hass, DOMAIN)).version
    url = f"{STATIC_PATH}/{CARD_FILE}?v={version}"
    # Un solo canale: come risorsa le card sono pronte al primo render della dashboard.
    # In entrambi i casi le pagine già aperte vanno ricaricate: HA non aggiorna i moduli dal vivo.
    if not await _async_register_resource(hass, url):
        add_extra_js_url(hass, url)


async def _async_register_resource(hass: HomeAssistant, url: str) -> bool:
    """Registra le card come risorsa Lovelace.

    Restituisce False se non è possibile, ad esempio con risorse gestite in YAML.
    """
    try:
        resources = getattr(hass.data.get("lovelace"), "resources", None)
        if resources is None or not hasattr(resources, "async_create_item"):
            return False
        # Senza questo caricamento si sovrascriverebbero le risorse già presenti
        if not resources.loaded:
            await resources.async_load()
            resources.loaded = True
        base = url.partition("?")[0]
        for item in resources.async_items():
            if item["url"].partition("?")[0] == base:
                if item["url"] != url:
                    await resources.async_update_item(
                        item["id"], {"url": url, "res_type": "module"}
                    )
                return True
        await resources.async_create_item({"url": url, "res_type": "module"})
    except Exception as err:  # noqa: BLE001 - si ripiega su add_extra_js_url
        _LOGGER.warning("Risorsa Lovelace non registrata: %s", err)
        return False
    return True

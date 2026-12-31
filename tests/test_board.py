"""Compiti, stelline, permessi, notifiche ed entità."""
from __future__ import annotations

import asyncio
from datetime import UTC, date, datetime
import time
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_capture_events,
    async_fire_time_changed,
    async_mock_service,
)

from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .conftest import EMMA, MAMMA, PAPA, PIATTI, STELLE, LUCA

TODAY = "sensor.familyboard_today"
STARS = "sensor.familyboard_stars_luca"


async def call(hass, service, data, context=None):
    await hass.services.async_call("familyboard", service, data, blocking=True, context=context)
    await hass.async_block_till_done()


async def test_today_and_done(hass, setup_board, family):
    await setup_board()
    completed = async_capture_events(hass, "familyboard_chore_completed")
    state = hass.states.get(TODAY)
    assert state.state == "1"
    assert state.attributes["chores"][0]["persons"] == [PAPA, EMMA]
    assert state.attributes["tomorrow"][0]["persons"] == [MAMMA, LUCA]

    # Per nome, senza distinguere le maiuscole; la seconda volta non ripete l'evento
    for _ in range(2):
        await call(hass, "set_chore_done", {"chore": "lavare i PIATTI"}, family[EMMA])
    state = hass.states.get(TODAY)
    assert state.state == "0"
    assert state.attributes["chores"][0]["done_by"] == EMMA
    assert len(completed) == 1
    assert (
        hass.states.get("event.familyboard_activity").attributes["event_type"]
        == "chore_completed"
    )

    await call(hass, "set_chore_done", {"chore": PIATTI, "done": False})
    assert hass.states.get(TODAY).state == "1"


async def test_swap_only_today_and_persistence(hass, setup_board):
    entry = await setup_board()
    await call(hass, "swap_turn", {"chore": PIATTI})
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    attributes = hass.states.get(TODAY).attributes
    assert attributes["chores"][0]["persons"] == [MAMMA, LUCA]
    assert attributes["chores"][0]["swapped"]
    assert attributes["tomorrow"][0]["persons"] == [MAMMA, LUCA]

    await call(hass, "swap_turn", {"chore": PIATTI})
    assert not hass.states.get(TODAY).attributes["chores"][0]["swapped"]
    await call(hass, "swap_turn", {"chore": PIATTI, "persons": [LUCA]})
    assert hass.states.get(TODAY).attributes["chores"][0]["persons"] == [LUCA]


async def test_errors(hass, setup_board):
    await setup_board({"weekdays": ["tue"], "teams": [[PAPA]]})
    for service, data in (
        ("set_chore_done", {"chore": "boh"}),
        ("set_chore_done", {"chore": PIATTI}),
        ("swap_turn", {"chore": PIATTI, "date": "2027-01-05"}),
        ("add_star", {"child": "boh"}),
        ("remove_star", {"child": STELLE}),
        ("redeem_reward", {"child": STELLE}),
    ):
        with pytest.raises(ServiceValidationError):
            await call(hass, service, data)


async def test_midnight(hass, setup_board, freezer):
    await setup_board()
    await call(hass, "set_chore_done", {"chore": PIATTI})
    # Mezzanotte a Roma = 23:00 UTC
    freezer.move_to(datetime(2027, 1, 4, 23, 0, 1, tzinfo=UTC))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    state = hass.states.get(TODAY)
    assert (state.state, state.attributes["date"]) == ("1", "2027-01-05")


async def test_stars_parents_only(hass, setup_board, family):
    await setup_board()
    reached = async_capture_events(hass, "familyboard_reward_reached")
    for person in (LUCA, EMMA):
        for service in ("add_star", "remove_star", "redeem_reward"):
            with pytest.raises(Unauthorized):
                await call(hass, service, {"child": STELLE}, family[person])
    assert hass.states.get(STARS).state == "0"

    await call(hass, "add_star", {"child": "luca", "reason": "Camera in ordine"}, family[MAMMA])
    state = hass.states.get(STARS)
    assert state.state == "1"
    assert state.attributes["history"][0]["by"] == MAMMA
    assert state.attributes["history"][0]["reason"] == "Camera in ordine"

    # Oltre il massimo si ferma a 3
    await call(hass, "add_star", {"child": LUCA, "amount": 9}, family[PAPA])
    assert hass.states.get(STARS).state == "3"
    assert len(reached) == 1
    with pytest.raises(ServiceValidationError):
        await call(hass, "add_star", {"child": STELLE}, family[PAPA])

    await call(hass, "redeem_reward", {"child": STELLE}, family[PAPA])
    assert hass.states.get(STARS).state == "0"


async def test_calendar(hass, setup_board):
    await setup_board()
    result = await hass.services.async_call(
        "calendar",
        "get_events",
        {
            "entity_id": "calendar.familyboard_chores",
            "start_date_time": "2027-01-04 00:00:00",
            "end_date_time": "2027-01-07 00:00:00",
        },
        blocking=True,
        return_response=True,
    )
    events = result["calendar.familyboard_chores"]["events"]
    assert [e["summary"] for e in events] == [
        "Lavare i piatti: Papa, Emma",
        "Lavare i piatti: Mamma, Luca",
        "Lavare i piatti: Papa, Emma",
    ]


def add_phone(hass, person):
    """Telefono con app Companion collegato alla persona."""
    entry = MockConfigEntry(domain="mobile_app", data={"device_name": "Phone Papà"})
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("mobile_app", "x")}
    )
    tracker = er.async_get(hass).async_get_or_create(
        "device_tracker", "mobile_app", "x", device_id=device.id, config_entry=entry
    )
    state = hass.states.get(person)
    hass.states.async_set(
        person, "home", {**state.attributes, "device_trackers": [tracker.entity_id]}
    )
    return async_mock_service(hass, "notify", "mobile_app_phone_papa")


async def test_reminder_and_action(hass, setup_board, freezer):
    hass.config.language = "it"
    await setup_board()
    calls = add_phone(hass, PAPA)
    freezer.move_to(datetime(2027, 1, 4, 19, 30, 1, tzinfo=UTC))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(calls) == 1
    assert calls[0].data["message"] == "Oggi tocca a Papa, Emma."

    action = calls[0].data["data"]["actions"][0]["action"]
    hass.bus.async_fire("mobile_app_notification_action", {"action": action})
    hass.bus.async_fire("mobile_app_notification_action", {"action": "FAMILYBOARD_DONE:x:y"})
    await hass.async_block_till_done()
    assert hass.states.get(TODAY).state == "0"


async def test_no_reminder_when_done(hass, setup_board, freezer):
    await setup_board()
    calls = add_phone(hass, PAPA)
    await call(hass, "set_chore_done", {"chore": PIATTI})
    freezer.move_to(datetime(2027, 1, 4, 19, 30, 1, tzinfo=UTC))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert not calls


async def test_reward_notifies_parents_and_common_channel(hass, setup_board):
    await setup_board(notify_entities=["notify.casa"])
    phone = add_phone(hass, PAPA)
    common = async_mock_service(hass, "notify", "send_message")
    await call(hass, "add_star", {"child": STELLE, "amount": 3})
    assert len(phone) == len(common) == 1
    assert "gelato" in phone[0].data["message"]


async def test_no_data_lost_when_reload_overlaps(hass, setup_board):
    """Una stellina data mentre l'integrazione si ricarica non va persa."""
    entry = await setup_board()
    real_save = entry.runtime_data._store.async_save
    disk = asyncio.Event()

    async def slow_save(data):
        """Disco lento: la scrittura finisce solo quando lo decide il test."""
        await disk.wait()
        await real_save(data)

    entry.runtime_data._store.async_save = slow_save
    star = hass.async_create_task(call(hass, "add_star", {"child": STELLE}))
    await asyncio.sleep(0)
    reload = hass.async_create_task(hass.config_entries.async_reload(entry.entry_id))
    # L'orologio dei test è fermo: si lascia avanzare il loop, senza attese a tempo
    for _ in range(300):
        if reload.done():
            break
        time.sleep(0.001)
        await asyncio.sleep(0)
    disk.set()
    await reload
    await star
    assert hass.states.get(STARS).state == "1"


async def test_action_waits_for_reload(hass, setup_board):
    """Un'azione arrivata durante il ricaricamento viene eseguita appena finisce."""
    entry = await setup_board()
    disk = asyncio.Event()

    async def slow_save():
        await disk.wait()

    # Trattiene il ricaricamento a metà, finché il test non lo sblocca
    entry.runtime_data.async_save = slow_save
    reload = hass.async_create_task(hass.config_entries.async_reload(entry.entry_id))
    for _ in range(10):
        await asyncio.sleep(0)
    assert entry.state is not ConfigEntryState.LOADED
    star = hass.async_create_task(call(hass, "add_star", {"child": STELLE}))
    for _ in range(10):
        await asyncio.sleep(0)
    assert not star.done()
    disk.set()
    await reload
    await star
    assert hass.states.get(STARS).state == "1"


async def test_action_without_integration(hass, setup_board):
    """Con l'integrazione disattivata l'errore è esplicito."""
    entry = await setup_board()
    await hass.config_entries.async_unload(entry.entry_id)
    with pytest.raises(ServiceValidationError):
        await call(hass, "add_star", {"child": STELLE})


async def test_swap_any_day_and_restore(hass, setup_board):
    """Cambio sporadico: vale solo quel giorno e si può annullare."""
    entry = await setup_board()
    board = entry.runtime_data
    chore = board.find_chore(PIATTI)
    thursday, friday = date(2027, 1, 7), date(2027, 1, 8)
    await call(
        hass, "swap_turn", {"chore": PIATTI, "date": "2027-01-07", "persons": [LUCA, LUCA]}
    )
    assert board.persons_for(chore, thursday) == [LUCA]
    assert board.persons_for(chore, friday) == [PAPA, EMMA]
    await call(hass, "swap_turn", {"chore": PIATTI, "date": "2027-01-07", "restore": True})
    assert board.persons_for(chore, thursday) == [MAMMA, LUCA]
    assert not board.chores_on(thursday)[0]["swapped"]


async def test_pin(hass, setup_board, family, freezer):
    """Con il PIN conta solo il PIN, qualunque sia l'utente collegato."""
    entry = await setup_board(pin="1234")
    board = entry.runtime_data
    assert hass.states.get(STARS).attributes["pin_required"]
    assert "1234" not in str(hass.states.get(STARS).attributes)
    with pytest.raises(ServiceValidationError):
        await call(hass, "add_star", {"child": STELLE}, family[PAPA])
    await board.async_change_stars(STELLE, 1, None, family[LUCA], "1234")
    assert board.stars(STELLE) == 1
    # Le automazioni non hanno bisogno del PIN
    await call(hass, "add_star", {"child": STELLE})
    assert board.stars(STELLE) == 2

    for _ in range(5):
        with pytest.raises(ServiceValidationError) as err:
            await board.async_change_stars(STELLE, 1, None, family[LUCA], "0000")
        assert err.value.translation_key == "pin_invalid"
    # Bloccato anche con il PIN giusto, ma solo quell'utente
    with pytest.raises(ServiceValidationError) as err:
        await board.async_change_stars(STELLE, 1, None, family[LUCA], "1234")
    assert err.value.translation_key == "pin_locked"
    await board.async_change_stars(STELLE, -1, None, family[PAPA], "1234")
    freezer.tick(301)
    await board.async_change_stars(STELLE, 1, None, family[LUCA], "1234")
    assert board.stars(STELLE) == 2


async def test_announcements(hass, setup_board, freezer):
    hass.config.language = "it"
    tts = async_mock_service(hass, "tts", "speak")
    satellite = async_mock_service(hass, "assist_satellite", "announce")
    await setup_board(
        speakers=["media_player.cucina", "assist_satellite.sala"],
        tts_engine="tts.voce",
        announce_time="18:00:00",
        announce_events=True,
    )
    freezer.move_to(datetime(2027, 1, 4, 17, 0, 1, tzinfo=UTC))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert tts[0].data["message"] == "Compiti di oggi. Lavare i piatti: Papa e Emma."
    assert tts[0].data["media_player_entity_id"] == ["media_player.cucina"]
    assert satellite[0].data["entity_id"] == ["assist_satellite.sala"]

    # Promemoria delle 20:30
    freezer.move_to(datetime(2027, 1, 4, 19, 30, 1, tzinfo=UTC))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert tts[1].data["message"] == (
        "Promemoria: Lavare i piatti. Oggi tocca a Papa, Emma."
    )
    await call(hass, "announce", {"message": "A tavola"})
    assert tts[2].data["message"] == "A tavola"


async def test_message_language(hass, setup_board):
    """La lingua scelta vale per il testo e per la voce, anche con il sistema in inglese."""
    hass.config.language = "en"
    hass.config.country = "IT"
    hass.config.components.add("tts")
    tts = async_mock_service(hass, "tts", "speak")
    await setup_board(
        speakers=["media_player.cucina"], tts_engine="tts.voce", message_language="it"
    )
    voice = SimpleNamespace(default_language="en-US", supported_languages=["en-US", "it-IT"])
    with patch("homeassistant.components.tts.get_engine_instance", return_value=voice):
        await call(hass, "announce", {})
        assert tts[0].data["message"] == "Compiti di oggi. Lavare i piatti: Papa e Emma."
        assert tts[0].data["language"] == "it-IT"
        # Voce già italiana, o senza italiano: si lascia quella predefinita
        voice.default_language = "it_CH"
        await call(hass, "announce", {})
        voice.default_language, voice.supported_languages = "en-US", ["en-US"]
        await call(hass, "announce", {})
    assert all("language" not in c.data for c in tts[1:])


async def test_announce_needs_speakers(hass, setup_board):
    await setup_board()
    with pytest.raises(ServiceValidationError):
        await call(hass, "announce", {})


async def test_websocket(hass, setup_board, hass_ws_client):
    """Settimana in tempo reale, anche dopo un ricaricamento, e stelline con PIN."""
    entry = await setup_board(pin="1234")
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "familyboard/subscribe_week"})
    assert (await client.receive_json())["success"]
    week = (await client.receive_json())["event"]
    assert [d["date"] for d in week["days"]][::6] == ["2027-01-04", "2027-01-10"]
    assert week["days"][1]["chores"][0]["persons"] == [MAMMA, LUCA]

    await call(
        hass, "swap_turn", {"chore": PIATTI, "date": "2027-01-08", "persons": [MAMMA]}
    )
    week = (await client.receive_json())["event"]
    assert week["days"][4]["chores"][0]["persons"] == [MAMMA]

    await hass.config_entries.async_reload(entry.entry_id)
    assert (await client.receive_json())["event"]["today"] == "2027-01-04"

    message = {"type": "familyboard/stars", "action": "add", "child": STELLE}
    await client.send_json_auto_id({**message, "pin": "9999"})
    reply = await client.receive_json()
    assert reply["error"]["translation_key"] == "pin_invalid"
    await client.send_json_auto_id({**message, "pin": "1234"})
    replies = [await client.receive_json() for _ in range(2)]
    assert any(r.get("success") for r in replies)
    assert hass.states.get(STARS).state == "1"

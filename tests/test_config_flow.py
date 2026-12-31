"""Configurazione da interfaccia."""
from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType

from .conftest import MAMMA, PAPA, PIATTI, STELLE, LUCA

CHORE_INPUT = {
    "name": "Spazzare",
    "icon": "mdi:broom",
    "weekdays": ["sat"],
    "team_1": [PAPA],
    "team_2": [],
    "team_3": [MAMMA],
    "rotation": "weeks",
    "rotation_weeks": 1,
    "repeat_weeks": 2,
    "start_date": "2027-01-04",
}


async def test_user_flow(hass, family):
    flow = await hass.config_entries.flow.async_init(
        "familyboard", context={"source": SOURCE_USER}
    )
    hass.states.async_set("person.nonna", "home", {})
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"parents": ["person.nonna"], "notify_persons": True}
    )
    assert result["errors"] == {"parents": "parent_without_user"}
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"parents": [PAPA], "notify_persons": False}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"] == {
        "parents": [PAPA],
        "message_language": "auto",
        "notify_persons": False,
    }


async def test_options(hass, setup_board):
    """Ogni argomento si salva senza toccare gli altri."""
    entry = await setup_board()

    async def save(step, data):
        flow = await hass.config_entries.options.async_init(entry.entry_id)
        flow = await hass.config_entries.options.async_configure(
            flow["flow_id"], {"next_step_id": step}
        )
        result = await hass.config_entries.options.async_configure(flow["flow_id"], data)
        await hass.async_block_till_done()
        return result

    await save("general", {"parents": [MAMMA], "notify_persons": True})
    assert (await save("pin", {"pin": "12a4"}))["errors"] == {"pin": "pin_format"}
    await save("pin", {"pin": "1234"})
    result = await save("voice", {"speakers": ["media_player.x"], "announce_events": False})
    assert result["errors"] == {"tts_engine": "tts_required"}
    await save(
        "voice",
        {"speakers": ["media_player.x"], "tts_engine": "tts.y", "announce_events": False},
    )
    assert entry.runtime_data.parents == [MAMMA]
    assert entry.runtime_data.pin_required
    # Svuotare il campo disattiva il PIN
    await save("pin", {})
    assert "pin" not in entry.options
    assert entry.options["tts_engine"] == "tts.y"


async def test_add_chore(hass, setup_board):
    entry = await setup_board()
    flow = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "chore"), context={"source": SOURCE_USER}
    )
    bad = {**CHORE_INPUT, "name": "lavare I piatti", "weekdays": [], "team_1": []}
    result = await hass.config_entries.subentries.async_configure(flow["flow_id"], bad)
    assert result["errors"] == {
        "name": "name_exists",
        "weekdays": "weekdays_required",
        "team_1": "persons_required",
    }
    result = await hass.config_entries.subentries.async_configure(flow["flow_id"], CHORE_INPUT)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    # L'integrazione si ricarica da sola con la nuova attività
    chore = entry.runtime_data.find_chore("spazzare")
    assert chore.teams == ((PAPA,), (MAMMA,))


async def test_edit_chore_keeps_state(hass, setup_board):
    entry = await setup_board()
    await hass.services.async_call(
        "familyboard", "set_chore_done", {"chore": PIATTI}, blocking=True
    )
    flow = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "chore"),
        context={"source": SOURCE_RECONFIGURE, "subentry_id": PIATTI},
    )
    result = await hass.config_entries.subentries.async_configure(
        flow["flow_id"], {**CHORE_INPUT, "name": "Piatti", "weekdays": ["mon"]}
    )
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    state = hass.states.get("sensor.familyboard_today")
    assert state.attributes["chores"][0]["name"] == "Piatti"
    assert state.state == "0"


async def test_child_flow_and_removal(hass, setup_board):
    entry = await setup_board()
    flow = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "child"), context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.subentries.async_configure(
        flow["flow_id"], {"person": LUCA, "max_stars": 10}
    )
    assert result["errors"] == {"person": "child_exists"}
    result = await hass.config_entries.subentries.async_configure(
        flow["flow_id"], {"person": "person.emma", "max_stars": 10}
    )
    await hass.async_block_till_done()
    assert hass.states.get("sensor.familyboard_stars_emma").attributes["max_stars"] == 10

    hass.config_entries.async_remove_subentry(entry, STELLE)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.familyboard_stars_luca") is None

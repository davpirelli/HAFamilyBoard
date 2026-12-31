"""Fixture comuni: una famiglia con due genitori e due figli."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from unittest.mock import patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, MockUser

from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import Context, HomeAssistant
from homeassistant.setup import async_setup_component

from custom_components.familyboard.const import DOMAIN

PAPA, MAMMA, EMMA, LUCA = (f"person.{n}" for n in ("papa", "mamma", "emma", "luca"))
PIATTI, STELLE = "chore_piatti", "child_luca"

DISHES = {
    "name": "Lavare i piatti",
    "icon": "mdi:dishwasher",
    "weekdays": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"],
    "teams": [[PAPA, EMMA], [MAMMA, LUCA]],
    "rotation": "each_time",
    "rotation_weeks": 1,
    "repeat_weeks": 1,
    "start_date": "2027-01-04",
    "reminder": "20:30:00",
}


@pytest.fixture(autouse=True)
def _custom_integrations(enable_custom_integrations):
    """Abilita custom_components nei test."""


@pytest.fixture(autouse=True)
async def _no_frontend(hass: HomeAssistant):
    """Le card si provano nel browser: qui il frontend non serve."""
    assert await async_setup_component(hass, "http", {})
    hass.config.components.add("frontend")
    with patch("custom_components.familyboard._async_register_frontend"):
        yield


@pytest.fixture
async def family(hass: HomeAssistant, freezer) -> dict[str, Context]:
    """Lunedì 4 gennaio 2027, ore 9 a Roma. Restituisce il contesto di ogni persona."""
    await hass.config.async_set_time_zone("Europe/Rome")
    freezer.move_to(datetime(2027, 1, 4, 8, tzinfo=UTC))
    contexts = {}
    for person in (PAPA, MAMMA, EMMA, LUCA):
        name = person.split(".")[1].capitalize()
        user = MockUser(name=name).add_to_hass(hass)
        hass.states.async_set(person, "home", {"friendly_name": name, "user_id": user.id})
        contexts[person] = Context(user_id=user.id)
    return contexts


@pytest.fixture
def setup_board(hass: HomeAssistant, family):
    """Factory che carica l'integrazione con un'attività e un bambino."""

    async def _setup(chore: dict[str, Any] | None = None, **options: Any) -> MockConfigEntry:
        entry = MockConfigEntry(
            domain=DOMAIN,
            title="FamilyBoard",
            options={"parents": [PAPA, MAMMA], **options},
            subentries_data=[
                ConfigSubentryData(
                    data={**DISHES, **(chore or {})},
                    subentry_id=PIATTI,
                    subentry_type="chore",
                    title="Lavare i piatti",
                    unique_id=None,
                ),
                ConfigSubentryData(
                    data={"person": LUCA, "max_stars": 3, "reward": "gelato"},
                    subentry_id=STELLE,
                    subentry_type="child",
                    title="Luca",
                    unique_id=None,
                ),
            ],
        )
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        return entry

    return _setup

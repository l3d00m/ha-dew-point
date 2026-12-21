import pytest
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.dew_point.const import DOMAIN

TEMP = "sensor.living_room_temperature"
HUM = "sensor.living_room_humidity"


async def _setup(hass: HomeAssistant, device, extra: bool = True) -> MockConfigEntry:
    registry = er.async_get(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=device.id,
        data={
            "device_id": device.id,
            "temperature_entity": registry.async_get(TEMP).id,
            "humidity_entity": registry.async_get(HUM).id,
        },
        options={"extra_attributes": extra},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _dew_entity(hass: HomeAssistant) -> str:
    entries = [e for e in er.async_get(hass).entities.values() if e.platform == DOMAIN]
    assert len(entries) == 1
    return entries[0].entity_id


async def test_sensor_updates(hass: HomeAssistant, source_device):
    hass.states.async_set(TEMP, "20", {"unit_of_measurement": "°C"})
    hass.states.async_set(HUM, "50", {"unit_of_measurement": "%"})
    await _setup(hass, source_device)
    entity_id = _dew_entity(hass)
    assert er.async_get(hass).async_get(entity_id).device_id == source_device.id

    state = hass.states.get(entity_id)
    assert float(state.state) == pytest.approx(9.26, abs=0.05)
    assert state.attributes["dew_point_depression"] == pytest.approx(10.74, abs=0.05)
    assert state.attributes["frost_point"] is None

    hass.states.async_set(HUM, STATE_UNAVAILABLE)
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == STATE_UNAVAILABLE


async def test_no_extra_attributes(hass: HomeAssistant, source_device):
    hass.states.async_set(TEMP, "20", {"unit_of_measurement": "°C"})
    hass.states.async_set(HUM, "50", {"unit_of_measurement": "%"})
    await _setup(hass, source_device, extra=False)
    assert "frost_point" not in hass.states.get(_dew_entity(hass)).attributes


async def test_options_reload(hass: HomeAssistant, source_device):
    hass.states.async_set(TEMP, "20", {"unit_of_measurement": "°C"})
    hass.states.async_set(HUM, "50", {"unit_of_measurement": "%"})
    entry = await _setup(hass, source_device)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {"extra_attributes": False}
    )
    await hass.async_block_till_done()
    assert "frost_point" not in hass.states.get(_dew_entity(hass)).attributes


async def test_source_renamed(hass: HomeAssistant, source_device):
    hass.states.async_set(TEMP, "20", {"unit_of_measurement": "°C"})
    hass.states.async_set(HUM, "50", {"unit_of_measurement": "%"})
    await _setup(hass, source_device)
    er.async_get(hass).async_update_entity(TEMP, new_entity_id="sensor.renamed_temperature")
    await hass.async_block_till_done()
    hass.states.async_set("sensor.renamed_temperature", "25", {"unit_of_measurement": "°C"})
    await hass.async_block_till_done()
    assert float(hass.states.get(_dew_entity(hass)).state) == pytest.approx(13.86, abs=0.05)

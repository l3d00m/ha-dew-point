import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def source_device(hass: HomeAssistant) -> dr.DeviceEntry:
    config_entry = MockConfigEntry(domain="test")
    config_entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=config_entry.entry_id,
        identifiers={("test", "climate_1")},
        name="Living room",
    )
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor",
        "test",
        "temp",
        suggested_object_id="living_room_temperature",
        device_id=device.id,
        original_device_class="temperature",
        config_entry=config_entry,
    )
    registry.async_get_or_create(
        "sensor",
        "test",
        "hum",
        suggested_object_id="living_room_humidity",
        device_id=device.id,
        original_device_class="humidity",
        config_entry=config_entry,
    )
    return device

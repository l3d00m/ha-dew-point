from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.dew_point.const import DOMAIN


async def _start(hass: HomeAssistant, device_id: str):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    return await hass.config_entries.flow.async_configure(
        result["flow_id"], {"device_id": device_id}
    )


async def test_create_entry(hass: HomeAssistant, source_device):
    result = await _start(hass, source_device.id)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Living room"
    registry = er.async_get(hass)
    assert (
        result["data"]["temperature_entity"]
        == registry.async_get("sensor.living_room_temperature").id
    )

    result = await _start(hass, source_device.id)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"device_id": "already_configured"}


async def test_missing_humidity(hass: HomeAssistant, source_device):
    er.async_get(hass).async_remove("sensor.living_room_humidity")
    result = await _start(hass, source_device.id)
    assert result["errors"] == {"device_id": "missing_sensors"}


async def test_choose_entities(hass: HomeAssistant, source_device):
    er.async_get(hass).async_get_or_create(
        "sensor",
        "test",
        "temp2",
        suggested_object_id="living_room_temperature_2",
        device_id=source_device.id,
        original_device_class="temperature",
        config_entry=hass.config_entries.async_get_entry(next(iter(source_device.config_entries))),
    )
    result = await _start(hass, source_device.id)
    assert result["step_id"] == "entities"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "temperature_entity": "sensor.living_room_temperature_2",
            "humidity_entity": "sensor.living_room_humidity",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert (
        result["data"]["temperature_entity"]
        == er.async_get(hass).async_get("sensor.living_room_temperature_2").id
    )


async def test_ignores_helpers_attached_to_device(hass: HomeAssistant, source_device):
    helper_entry = MockConfigEntry(domain="template")
    helper_entry.add_to_hass(hass)
    er.async_get(hass).async_get_or_create(
        "sensor",
        "template",
        "taupunkt",
        device_id=source_device.id,
        original_device_class="temperature",
        config_entry=helper_entry,
    )
    result = await _start(hass, source_device.id)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert (
        result["data"]["temperature_entity"]
        == er.async_get(hass).async_get("sensor.living_room_temperature").id
    )


async def test_device_title_uses_user_name(hass: HomeAssistant, source_device):
    dr.async_get(hass).async_update_device(source_device.id, name_by_user="Tommis Zimmer")
    result = await _start(hass, source_device.id)
    assert result["title"] == "Tommis Zimmer"

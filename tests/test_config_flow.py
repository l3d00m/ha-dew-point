from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er

from custom_components.dew_point.const import DOMAIN


async def test_no_devices(hass: HomeAssistant):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "no_devices"


async def test_create_entry_and_hide_configured(hass: HomeAssistant, source_device):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"device_id": source_device.id, "extra_attributes": True}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Living room"
    registry = er.async_get(hass)
    assert (
        result["data"]["temperature_entity"]
        == registry.async_get("sensor.living_room_temperature").id
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "no_devices"


async def test_choose_entities(hass: HomeAssistant, source_device):
    er.async_get(hass).async_get_or_create(
        "sensor",
        "test",
        "temp2",
        suggested_object_id="living_room_temperature_2",
        device_id=source_device.id,
        original_device_class="temperature",
    )
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"device_id": source_device.id, "extra_attributes": False}
    )
    assert result["step_id"] == "entities"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "temperature_entity": "sensor.living_room_temperature_2",
            "humidity_entity": "sensor.living_room_humidity",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"] == {"extra_attributes": False}

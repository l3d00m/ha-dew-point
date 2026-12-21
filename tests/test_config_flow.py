from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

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
        config_entry=hass.config_entries.async_get_entry(next(iter(source_device.config_entries))),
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


async def test_ignores_helpers_attached_to_device(hass: HomeAssistant, source_device):
    helper_entry = MockConfigEntry(domain="template")
    helper_entry.add_to_hass(hass)
    er.async_get(hass).async_get_or_create(
        "sensor",
        "template",
        "taupunkt",
        suggested_object_id="taupunkt",
        device_id=source_device.id,
        original_device_class="temperature",
        config_entry=helper_entry,
    )
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"device_id": source_device.id, "extra_attributes": True}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    registry = er.async_get(hass)
    assert (
        result["data"]["temperature_entity"]
        == registry.async_get("sensor.living_room_temperature").id
    )


async def test_device_label(hass: HomeAssistant, source_device):
    area = ar.async_get(hass).async_create("Tommis Zimmer")
    dr.async_get(hass).async_update_device(source_device.id, area_id=area.id, model="SNZB-02")
    hass.states.async_set("sensor.living_room_temperature", "19.9", {"unit_of_measurement": "°C"})
    hass.states.async_set("sensor.living_room_humidity", "57.5", {"unit_of_measurement": "%"})
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    options = result["data_schema"].schema["device_id"].config["options"]
    assert options[0]["label"] == "Living room · Tommis Zimmer · SNZB-02 · 19.9 °C, 57.5 %"

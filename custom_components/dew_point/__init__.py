from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import entity_registry as er

from .const import CONF_HUMIDITY_ENTITY, CONF_TEMPERATURE_ENTITY

PLATFORMS = [Platform.SENSOR]


@dataclass
class DewPointData:
    temperature_entity_id: str
    humidity_entity_id: str


type DewPointConfigEntry = ConfigEntry[DewPointData]


async def async_setup_entry(hass: HomeAssistant, entry: DewPointConfigEntry) -> bool:
    registry = er.async_get(hass)
    temperature_id = er.async_resolve_entity_id(registry, entry.data[CONF_TEMPERATURE_ENTITY])
    humidity_id = er.async_resolve_entity_id(registry, entry.data[CONF_HUMIDITY_ENTITY])
    if temperature_id is None or humidity_id is None:
        raise ConfigEntryNotReady("Source sensor not found")

    entry.runtime_data = DewPointData(temperature_id, humidity_id)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: DewPointConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

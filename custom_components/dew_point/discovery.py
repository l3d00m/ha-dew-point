from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_registry import RegistryEntry

from .const import DOMAIN


def device_name(device: dr.DeviceEntry) -> str:
    return device.name_by_user or device.name or device.id


def find_candidates(
    hass: HomeAssistant, device_id: str
) -> tuple[list[RegistryEntry], list[RegistryEntry]]:
    registry = er.async_get(hass)
    temperature: list[RegistryEntry] = []
    humidity: list[RegistryEntry] = []
    for entry in sorted(
        registry.entities.get_entries_for_device_id(device_id), key=lambda e: e.entity_id
    ):
        if entry.domain != "sensor" or entry.platform == DOMAIN:
            continue
        device_class = entry.device_class or entry.original_device_class
        if device_class == SensorDeviceClass.TEMPERATURE:
            temperature.append(entry)
        elif device_class == SensorDeviceClass.HUMIDITY:
            humidity.append(entry)
    return temperature, humidity


def devices_with_both(hass: HomeAssistant) -> dict[str, str]:
    device_registry = dr.async_get(hass)
    device_ids = {
        entry.device_id
        for entry in er.async_get(hass).entities.values()
        if entry.device_id and entry.domain == "sensor" and entry.platform != DOMAIN
    }
    names: dict[str, str] = {}
    for device_id in device_ids:
        device = device_registry.async_get(device_id)
        if device is None:
            continue
        temperature, humidity = find_candidates(hass, device_id)
        if temperature and humidity:
            names[device_id] = device_name(device)
    return dict(sorted(names.items(), key=lambda item: item[1].lower()))

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_registry import RegistryEntry


def device_name(device: dr.DeviceEntry) -> str:
    return device.name_by_user or device.name or device.id


def find_candidates(
    hass: HomeAssistant, device: dr.DeviceEntry
) -> tuple[list[RegistryEntry], list[RegistryEntry]]:
    # Only the device's own sensors, not helpers (template, mold indicator, ...) attached to it
    temperature: list[RegistryEntry] = []
    humidity: list[RegistryEntry] = []
    entries = er.async_get(hass).entities.get_entries_for_device_id(device.id)
    for entry in sorted(entries, key=lambda e: e.entity_id):
        if entry.domain != "sensor" or entry.config_entry_id not in device.config_entries:
            continue
        device_class = entry.device_class or entry.original_device_class
        if device_class == SensorDeviceClass.TEMPERATURE:
            temperature.append(entry)
        elif device_class == SensorDeviceClass.HUMIDITY:
            humidity.append(entry)
    return temperature, humidity


def _reading(hass: HomeAssistant, entry: RegistryEntry) -> str | None:
    state = hass.states.get(entry.entity_id)
    if state is None:
        return None
    unit = state.attributes.get("unit_of_measurement", "")
    return f"{state.state} {unit}".strip()


def device_label(
    hass: HomeAssistant,
    device: dr.DeviceEntry,
    temperature: list[RegistryEntry],
    humidity: list[RegistryEntry],
) -> str:
    parts = [device_name(device)]
    area = ar.async_get(hass).async_get_area(device.area_id) if device.area_id else None
    if area:
        parts.append(area.name)
    if device.model:
        parts.append(device.model)
    readings = [r for r in (_reading(hass, temperature[0]), _reading(hass, humidity[0])) if r]
    if readings:
        parts.append(", ".join(readings))
    return " · ".join(parts)


def devices_with_both(hass: HomeAssistant) -> dict[str, str]:
    labels: dict[str, str] = {}
    for device in dr.async_get(hass).devices.values():
        temperature, humidity = find_candidates(hass, device)
        if temperature and humidity:
            labels[device.id] = device_label(hass, device, temperature, humidity)
    return dict(sorted(labels.items(), key=lambda item: item[1].lower()))

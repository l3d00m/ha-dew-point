from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfTemperature,
)
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers.device import async_entity_id_to_device
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import (
    async_track_entity_registry_updated_event,
    async_track_state_change_event,
)
from homeassistant.util.unit_conversion import TemperatureConverter

from . import DewPointConfigEntry
from .calculation import absolute_humidity, dew_point, frost_point
from .const import CONF_EXTRA_ATTRIBUTES, CONF_HUMIDITY_ENTITY, CONF_TEMPERATURE_ENTITY


def _number(state: State | None) -> float | None:
    if state is None or state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE):
        return None
    try:
        return float(state.state)
    except ValueError:
        return None


def _temperature_c(state: State | None) -> float | None:
    value = _number(state)
    if value is None:
        return None
    unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
    if unit not in TemperatureConverter.VALID_UNITS:
        return None
    return TemperatureConverter.convert(value, unit, UnitOfTemperature.CELSIUS)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: DewPointConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    data = entry.runtime_data
    async_add_entities(
        [DewPointSensor(hass, entry, data.temperature_entity_id, data.humidity_entity_id)]
    )


class DewPointSensor(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "dew_point"
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_suggested_display_precision = 1

    def __init__(
        self,
        hass: HomeAssistant,
        entry: DewPointConfigEntry,
        temperature_entity_id: str,
        humidity_entity_id: str,
    ) -> None:
        self._entry = entry
        self._temperature_entity_id = temperature_entity_id
        self._humidity_entity_id = humidity_entity_id
        self._temperature: float | None = None
        self._humidity: float | None = None
        self._attr_unique_id = entry.entry_id
        self.device_entry = async_entity_id_to_device(hass, temperature_entity_id)

    async def async_added_to_hass(self) -> None:
        entity_ids = [self._temperature_entity_id, self._humidity_entity_id]
        self.async_on_remove(
            async_track_state_change_event(self.hass, entity_ids, self._handle_state_change)
        )
        self.async_on_remove(
            async_track_entity_registry_updated_event(
                self.hass, entity_ids, self._handle_registry_update
            )
        )
        self._recompute()

    @callback
    def _handle_state_change(self, event: Event[EventStateChangedData]) -> None:
        self._recompute()
        self.async_write_ha_state()

    @callback
    def _handle_registry_update(self, event: Event[Any]) -> None:
        if "old_entity_id" in event.data or "device_id" in event.data.get("changes", {}):
            self.hass.config_entries.async_schedule_reload(self._entry.entry_id)

    def _recompute(self) -> None:
        self._temperature = _temperature_c(self.hass.states.get(self._temperature_entity_id))
        self._humidity = _number(self.hass.states.get(self._humidity_entity_id))
        value = None
        if self._temperature is not None and self._humidity is not None:
            value = dew_point(self._temperature, self._humidity)
        self._attr_native_value = value
        self._attr_available = value is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if not self._entry.options.get(CONF_EXTRA_ATTRIBUTES, True):
            return None
        attributes: dict[str, Any] = {
            CONF_TEMPERATURE_ENTITY: self._temperature_entity_id,
            CONF_HUMIDITY_ENTITY: self._humidity_entity_id,
            "dew_point_depression": None,
            "absolute_humidity": None,
            "frost_point": None,
        }
        if self._attr_native_value is not None:
            temperature, humidity = self._temperature, self._humidity
            attributes["dew_point_depression"] = round(temperature - self._attr_native_value, 2)
            attributes["absolute_humidity"] = round(absolute_humidity(temperature, humidity), 2)
            frost = frost_point(temperature, humidity)
            attributes["frost_point"] = None if frost is None else round(frost, 2)
        return attributes

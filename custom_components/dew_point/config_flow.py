from typing import Any

import voluptuous as vol
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_DEVICE_ID
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector

from .const import CONF_HUMIDITY_ENTITY, CONF_TEMPERATURE_ENTITY, DOMAIN

DEVICE_SELECTOR = selector.DeviceSelector(
    selector.DeviceSelectorConfig(
        entity=[
            selector.EntityFilterSelectorConfig(
                domain="sensor", device_class=[SensorDeviceClass.TEMPERATURE]
            )
        ]
    )
)


def _own_sensors(
    hass: HomeAssistant, device: dr.DeviceEntry, device_class: SensorDeviceClass
) -> list[str]:
    # Only the device's own sensors, not helpers (template, mold indicator, ...) attached to it
    return sorted(
        entry.entity_id
        for entry in er.async_entries_for_device(er.async_get(hass), device.id)
        if entry.domain == "sensor"
        and entry.config_entry_id == device.config_entry_id
        and (entry.device_class or entry.original_device_class) == device_class
    )


def _entity_selector(entity_ids: list[str]) -> selector.EntitySelector:
    return selector.EntitySelector(selector.EntitySelectorConfig(include_entities=entity_ids))


class DewPointConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._device: dr.DeviceEntry | None = None
        self._temperature: list[str] = []
        self._humidity: list[str] = []

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            device = dr.async_get(self.hass).async_get(user_input[CONF_DEVICE_ID])
            await self.async_set_unique_id(device.id)
            self._temperature = _own_sensors(self.hass, device, SensorDeviceClass.TEMPERATURE)
            self._humidity = _own_sensors(self.hass, device, SensorDeviceClass.HUMIDITY)
            if device.id in self._async_current_ids(include_ignore=False):
                errors[CONF_DEVICE_ID] = "already_configured"
            elif not self._temperature or not self._humidity:
                errors[CONF_DEVICE_ID] = "missing_sensors"
            else:
                self._device = device
                if len(self._temperature) == 1 and len(self._humidity) == 1:
                    return self._create_entry(self._temperature[0], self._humidity[0])
                return await self.async_step_entities()

        schema = vol.Schema({vol.Required(CONF_DEVICE_ID): DEVICE_SELECTOR})
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_entities(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self._create_entry(
                user_input[CONF_TEMPERATURE_ENTITY], user_input[CONF_HUMIDITY_ENTITY]
            )

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_TEMPERATURE_ENTITY, default=self._temperature[0]
                ): _entity_selector(self._temperature),
                vol.Required(CONF_HUMIDITY_ENTITY, default=self._humidity[0]): _entity_selector(
                    self._humidity
                ),
            }
        )
        return self.async_show_form(step_id="entities", data_schema=schema)

    def _create_entry(self, temperature: str, humidity: str) -> ConfigFlowResult:
        registry = er.async_get(self.hass)
        return self.async_create_entry(
            title=self._device.name_by_user or self._device.name or self._device.id,
            data={
                CONF_DEVICE_ID: self._device.id,
                CONF_TEMPERATURE_ENTITY: registry.async_get(temperature).id,
                CONF_HUMIDITY_ENTITY: registry.async_get(humidity).id,
            },
        )

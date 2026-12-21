from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_DEVICE_ID
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import selector
from homeassistant.helpers.entity_registry import RegistryEntry

from .const import (
    CONF_EXTRA_ATTRIBUTES,
    CONF_HUMIDITY_ENTITY,
    CONF_TEMPERATURE_ENTITY,
    DOMAIN,
)
from .discovery import device_name, devices_with_both, find_candidates


def _entity_select(entries: list[RegistryEntry]) -> selector.SelectSelector:
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=[entry.entity_id for entry in entries],
            mode=selector.SelectSelectorMode.DROPDOWN,
        )
    )


def _required(key: str, entries: list[RegistryEntry]) -> vol.Required:
    if len(entries) == 1:
        return vol.Required(key, default=entries[0].entity_id)
    return vol.Required(key)


class DewPointConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._device_id = ""
        self._extra_attributes = True
        self._temperature: list[RegistryEntry] = []
        self._humidity: list[RegistryEntry] = []

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> "DewPointOptionsFlow":
        return DewPointOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        configured = {entry.unique_id for entry in self._async_current_entries()}
        devices = {
            device_id: name
            for device_id, name in devices_with_both(self.hass).items()
            if device_id not in configured
        }
        if not devices:
            return self.async_abort(reason="no_devices")

        if user_input is not None:
            self._device_id = user_input[CONF_DEVICE_ID]
            self._extra_attributes = user_input[CONF_EXTRA_ATTRIBUTES]
            await self.async_set_unique_id(self._device_id)
            self._abort_if_unique_id_configured()
            self._temperature, self._humidity = find_candidates(self.hass, self._device_id)
            if len(self._temperature) == 1 and len(self._humidity) == 1:
                return self._create_entry(self._temperature[0], self._humidity[0])
            return await self.async_step_entities()

        schema = vol.Schema(
            {
                vol.Required(CONF_DEVICE_ID): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=device_id, label=name)
                            for device_id, name in devices.items()
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Required(CONF_EXTRA_ATTRIBUTES, default=True): bool,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_entities(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            by_entity_id = {
                entry.entity_id: entry for entry in [*self._temperature, *self._humidity]
            }
            return self._create_entry(
                by_entity_id[user_input[CONF_TEMPERATURE_ENTITY]],
                by_entity_id[user_input[CONF_HUMIDITY_ENTITY]],
            )

        schema = vol.Schema(
            {
                _required(CONF_TEMPERATURE_ENTITY, self._temperature): _entity_select(
                    self._temperature
                ),
                _required(CONF_HUMIDITY_ENTITY, self._humidity): _entity_select(self._humidity),
            }
        )
        return self.async_show_form(step_id="entities", data_schema=schema)

    def _create_entry(
        self, temperature: RegistryEntry, humidity: RegistryEntry
    ) -> ConfigFlowResult:
        device = dr.async_get(self.hass).async_get(self._device_id)
        return self.async_create_entry(
            title=device_name(device) if device else self._device_id,
            data={
                CONF_DEVICE_ID: self._device_id,
                CONF_TEMPERATURE_ENTITY: temperature.id,
                CONF_HUMIDITY_ENTITY: humidity.id,
            },
            options={CONF_EXTRA_ATTRIBUTES: self._extra_attributes},
        )


class DewPointOptionsFlow(OptionsFlowWithReload):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        current = self.config_entry.options.get(CONF_EXTRA_ATTRIBUTES, True)
        schema = vol.Schema({vol.Required(CONF_EXTRA_ATTRIBUTES, default=current): bool})
        return self.async_show_form(step_id="init", data_schema=schema)

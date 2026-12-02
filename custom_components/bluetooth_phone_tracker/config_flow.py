from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import (
    CONF_DEVICE_MATCH,
    CONF_INCLUDE_UNPAIRED,
    CONF_SOURCE_ENTITY,
    DOMAIN,
)


class BluetoothDeviceConnectionConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Bluetooth Device Connection."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}

        if user_input is not None:
            source_entity = user_input[CONF_SOURCE_ENTITY].strip()
            device_match = user_input[CONF_DEVICE_MATCH].strip()

            if not source_entity or not device_match:
                errors["base"] = "missing_fields"
            else:
                return self.async_create_entry(
                    title=f"Bluetooth: {device_match}",
                    data={
                        CONF_SOURCE_ENTITY: source_entity,
                        CONF_DEVICE_MATCH: device_match,
                        CONF_INCLUDE_UNPAIRED: user_input.get(
                            CONF_INCLUDE_UNPAIRED, False
                        ),
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_SOURCE_ENTITY): EntitySelector(
                    EntitySelectorConfig(domain="sensor")
                ),
                vol.Required(
                    CONF_DEVICE_MATCH,
                    description={"suggested_value": "AA:BB:CC:DD:EE:FF"},
                ): TextSelector(
                    TextSelectorConfig(type=TextSelectorType.TEXT)
                ),
                vol.Optional(CONF_INCLUDE_UNPAIRED, default=False): BooleanSelector(),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return BluetoothDeviceConnectionOptionsFlow(config_entry)


class BluetoothDeviceConnectionOptionsFlow(config_entries.OptionsFlow):
    """Handle options for an existing config entry."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self.config_entry = config_entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = self.config_entry.data

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SOURCE_ENTITY,
                    default=current[CONF_SOURCE_ENTITY],
                ): EntitySelector(EntitySelectorConfig(domain="sensor")),
                vol.Required(
                    CONF_DEVICE_MATCH,
                    default=current[CONF_DEVICE_MATCH],
                ): TextSelector(TextSelectorConfig(type=TextSelectorType.TEXT)),
                vol.Optional(
                    CONF_INCLUDE_UNPAIRED,
                    default=current.get(CONF_INCLUDE_UNPAIRED, False),
                ): BooleanSelector(),
            }
        )

        return self.async_show_form(step_id="init", data_schema=schema)
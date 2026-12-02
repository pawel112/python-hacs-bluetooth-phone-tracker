from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import (
    ATTR_CONNECTED_NOT_PAIRED,
    ATTR_CONNECTED_PAIRED,
    CONF_DEVICE_MATCH,
    CONF_INCLUDE_UNPAIRED,
    CONF_SOURCE_ENTITY,
    DOMAIN,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Bluetooth connection binary sensor."""
    async_add_entities([BluetoothDeviceConnectedSensor(hass, entry)])


class BluetoothDeviceConnectedSensor(BinarySensorEntity):
    """Binary sensor that is on when the phone is connected to a Bluetooth device."""

    _attr_should_poll = False
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_has_entity_name = True

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self._hass = hass
        self._entry = entry

        self._source_entity = entry.data[CONF_SOURCE_ENTITY]
        self._device_match = entry.data[CONF_DEVICE_MATCH].casefold()
        self._include_unpaired = entry.data.get(CONF_INCLUDE_UNPAIRED, False)

        self._attr_name = f"Connected to {entry.data[CONF_DEVICE_MATCH]}"
        self._attr_unique_id = f"{entry.entry_id}_bluetooth_device_connected"

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"Bluetooth Device Connection {entry.data[CONF_DEVICE_MATCH]}",
            manufacturer="Custom",
            model="Bluetooth connection monitor",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def is_on(self) -> bool | None:
        """Return true when the selected Bluetooth device is connected."""
        state = self._hass.states.get(self._source_entity)

        if state is None:
            return None

        attributes: dict[str, Any] = state.attributes
        connected_devices: list[str] = []

        paired = attributes.get(ATTR_CONNECTED_PAIRED) or []
        if isinstance(paired, (list, tuple)):
            connected_devices.extend(str(device) for device in paired)

        if self._include_unpaired:
            unpaired = attributes.get(ATTR_CONNECTED_NOT_PAIRED) or []
            if isinstance(unpaired, (list, tuple)):
                connected_devices.extend(str(device) for device in unpaired)

        return any(
            self._device_match in device.casefold()
            for device in connected_devices
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose helpful diagnostic attributes."""
        state = self._hass.states.get(self._source_entity)

        if state is None:
            return {}

        return {
            "source_entity": self._source_entity,
            "device_match": self._entry.data[CONF_DEVICE_MATCH],
            "connected_paired_devices": state.attributes.get(
                ATTR_CONNECTED_PAIRED, []
            ),
            "connected_not_paired_devices": state.attributes.get(
                ATTR_CONNECTED_NOT_PAIRED, []
            ),
        }

    async def async_added_to_hass(self) -> None:
        """Listen for changes of the source phone Bluetooth sensor."""

        @callback
        def _state_changed(event: Event) -> None:
            self.async_write_ha_state()

        self.async_on_remove(
            async_track_state_change_event(
                self._hass,
                [self._source_entity],
                _state_changed,
            )
        )

        self.async_write_ha_state()
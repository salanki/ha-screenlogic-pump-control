"""Number entities for pump speed control."""

from __future__ import annotations

import logging

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MAX_GPM, MAX_RPM, MIN_GPM, MIN_RPM
from .coordinator import ScreenLogicPumpCoordinator
from .protocol import PumpPreset, PumpStatus

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: ScreenLogicPumpCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[PumpSpeedNumber] = []
    for pump in coordinator.data:
        for preset in pump.presets:
            entities.append(PumpSpeedNumber(coordinator, pump, preset))

    async_add_entities(entities)


class PumpSpeedNumber(CoordinatorEntity[ScreenLogicPumpCoordinator], NumberEntity):
    """Number entity for a pump circuit preset speed."""

    _attr_has_entity_name = True
    _attr_mode = NumberMode.SLIDER

    def __init__(
        self,
        coordinator: ScreenLogicPumpCoordinator,
        pump: PumpStatus,
        preset: PumpPreset,
    ) -> None:
        super().__init__(coordinator)
        self._pump_index = pump.pump_index
        self._preset_index = preset.preset_index
        self._circuit_id = preset.circuit_id
        self._circuit_name = preset.circuit_name
        self._is_rpms = preset.is_rpms

        self._attr_unique_id = (
            f"screenlogic_pump_p{pump.pump_index}_c{preset.circuit_id}"
        )

        if preset.is_rpms:
            self._attr_native_unit_of_measurement = "RPM"
            self._attr_native_min_value = MIN_RPM
            self._attr_native_max_value = MAX_RPM
            self._attr_native_step = 50
            self._attr_icon = "mdi:speedometer"
        else:
            self._attr_native_unit_of_measurement = "GPM"
            self._attr_native_min_value = MIN_GPM
            self._attr_native_max_value = MAX_GPM
            self._attr_native_step = 1
            self._attr_icon = "mdi:water-pump"

        self._update_from_data()

    @property
    def name(self) -> str:
        return f"{self._circuit_name} Pump {'RPM' if self._is_rpms else 'GPM'}"

    def _find_preset(self) -> int | None:
        if not self.coordinator.data:
            return None
        for pump in self.coordinator.data:
            if pump.pump_index == self._pump_index:
                for preset in pump.presets:
                    if preset.circuit_id == self._circuit_id:
                        return preset.speed
        return None

    def _update_from_data(self) -> None:
        speed = self._find_preset()
        self._attr_native_value = float(speed) if speed is not None else None

    @callback
    def _handle_coordinator_update(self) -> None:
        self._update_from_data()
        self.async_write_ha_state()

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.async_set_pump_speed(
            self._pump_index,
            self._preset_index,
            int(value),
            self._is_rpms,
        )

"""DataUpdateCoordinator for ScreenLogic Pump Control.

Piggybacks on the core ScreenLogic integration's coordinator and gateway.
"""

from __future__ import annotations

import logging
import struct
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN, MAX_PUMP_PRESETS, MAX_PUMPS
from .protocol import PumpPreset, PumpStatus

_LOGGER = logging.getLogger(__name__)

CODE_SETPUMPSPEED = 12586


class ScreenLogicPumpCoordinator(DataUpdateCoordinator[list[PumpStatus]]):
    """Coordinator that reads pump data from the core ScreenLogic integration."""

    def __init__(
        self,
        hass: HomeAssistant,
        sl_coordinator,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.sl_coordinator = sl_coordinator

    @property
    def gateway(self):
        return self.sl_coordinator.gateway

    async def _async_update_data(self) -> list[PumpStatus]:
        try:
            data = self.gateway.get_data()
            pump_data = data.get("pump", {})
            circuit_data = data.get("circuit", {})
            pumps = []

            for pump_index in range(MAX_PUMPS):
                pump = pump_data.get(pump_index)
                if not pump:
                    continue

                pump_type = pump.get("type", 0)
                if isinstance(pump_type, dict):
                    pump_type = pump_type.get("value", 0)
                if pump_type == 0:
                    continue

                state = pump.get("state", {})
                if isinstance(state, dict):
                    is_running = state.get("value", 0) == 1
                else:
                    is_running = state == 1

                def _get_val(d, key, default=0):
                    v = d.get(key, default)
                    if isinstance(v, dict):
                        return v.get("value", default)
                    return v

                watts = _get_val(pump, "watts_now", 0)
                rpms = _get_val(pump, "rpm_now", 0)
                gpms = _get_val(pump, "gpm_now", 0)

                presets = []
                preset_data = pump.get("preset", {})
                for preset_idx in range(MAX_PUMP_PRESETS):
                    preset = preset_data.get(preset_idx)
                    if not preset:
                        continue
                    circuit_id = _get_val(preset, "device_id", 0)
                    speed = _get_val(preset, "setpoint", 0)
                    is_rpms = bool(_get_val(preset, "is_rpm", 1))
                    if circuit_id != 0:
                        circuit_entry = circuit_data.get(circuit_id + 499, {})
                        cname = circuit_entry.get("name", {})
                        if isinstance(cname, dict):
                            cname = cname.get("value", "")
                        circuit_name = cname or f"Circuit {circuit_id}"
                        presets.append(PumpPreset(
                            preset_index=preset_idx,
                            circuit_id=circuit_id,
                            circuit_name=circuit_name,
                            speed=speed,
                            is_rpms=is_rpms,
                        ))

                pumps.append(PumpStatus(
                    pump_index=pump_index,
                    pump_type=pump_type,
                    is_running=is_running,
                    watts=watts,
                    rpms=rpms,
                    gpms=gpms if gpms != 255 else 0,
                    presets=presets,
                ))

            return pumps
        except Exception as err:
            raise UpdateFailed(f"Error reading pump data: {err}") from err

    async def async_set_pump_speed(
        self,
        pump_index: int,
        preset_index: int,
        speed: int,
        is_rpms: bool = True,
    ) -> None:
        """Send SetPumpSpeed through the existing gateway connection."""
        try:
            payload = struct.pack(
                "<IIIII",
                0,
                pump_index,
                preset_index,
                speed,
                1 if is_rpms else 0,
            )
            await self.gateway.async_send_message(CODE_SETPUMPSPEED, payload)
            _LOGGER.info(
                "Set pump %d preset %d to %d %s",
                pump_index, preset_index, speed, "RPM" if is_rpms else "GPM",
            )
        except Exception as err:
            raise UpdateFailed(f"Error setting pump speed: {err}") from err
        await self.sl_coordinator.async_request_refresh()
        await self.async_request_refresh()

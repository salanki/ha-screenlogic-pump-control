"""ScreenLogic Pump Control - Set pump RPMs via the existing ScreenLogic integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .const import DOMAIN
from .coordinator import ScreenLogicPumpCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.NUMBER]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    sl_entry = next(
        (e for e in hass.config_entries.async_entries("screenlogic")
         if e.state is ConfigEntryState.LOADED),
        None,
    )
    if sl_entry is None:
        raise ConfigEntryNotReady("ScreenLogic integration not loaded yet")

    sl_coordinator = sl_entry.runtime_data
    if sl_coordinator is None:
        raise ConfigEntryNotReady("No ScreenLogic coordinator found")

    coordinator = ScreenLogicPumpCoordinator(hass, sl_coordinator)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok

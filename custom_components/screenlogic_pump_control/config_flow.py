"""Config flow for ScreenLogic Pump Control."""

from __future__ import annotations

from homeassistant.config_entries import ConfigFlow
from homeassistant.data_entry_flow import FlowResult

from .const import DOMAIN


class ScreenLogicPumpControlConfigFlow(ConfigFlow, domain=DOMAIN):
    """Config flow for ScreenLogic Pump Control."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict | None = None
    ) -> FlowResult:
        if user_input is not None:
            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()

            sl_entries = self.hass.config_entries.async_entries("screenlogic")
            if not sl_entries:
                return self.async_abort(reason="screenlogic_not_found")

            return self.async_create_entry(
                title="ScreenLogic Pump Control",
                data={},
            )

        return self.async_show_form(step_id="user")

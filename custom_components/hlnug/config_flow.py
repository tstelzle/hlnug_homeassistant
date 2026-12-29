import re

import aiohttp
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import API_BASE_URL, CONF_STATION_ID, DOMAIN


class HlnugConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            station_id = user_input[CONF_STATION_ID].strip()
            if not re.fullmatch(r"\d+", station_id):
                errors["base"] = "invalid_station"
            else:
                session = async_get_clientsession(self.hass)
                try:
                    async with session.get(
                        f"{API_BASE_URL}/getStation/{station_id}?join",
                        timeout=20,
                    ) as response:
                        response.raise_for_status()
                        station = await response.json()
                    if not isinstance(station, dict) or "stationId" not in station:
                        errors["base"] = "invalid_station"
                    else:
                        await self.async_set_unique_id(station_id)
                        self._abort_if_unique_id_configured()
                        name = station.get("displayName") or f"Messstelle {station_id}"
                        return self.async_create_entry(
                            title=f"{name} ({station_id})",
                            data={CONF_STATION_ID: station_id},
                        )
                except (aiohttp.ClientError, TimeoutError):
                    errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_STATION_ID): str,
                }
            ),
            errors=errors,
        )

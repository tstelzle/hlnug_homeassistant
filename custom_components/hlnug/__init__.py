from datetime import datetime, timedelta, timezone
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    API_BASE_URL,
    CONF_STATION_ID,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.DEVICE_TRACKER]


class HlnugDataUpdateCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, station_id: str) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"HLNUG {station_id}",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.station_id = station_id
        self._session = async_get_clientsession(hass)

    async def _async_update_data(self) -> dict:
        try:
            async with self._session.get(
                f"{API_BASE_URL}/getStation/{self.station_id}?join",
                timeout=20,
            ) as response:
                response.raise_for_status()
                station = await response.json()

            async with self._session.get(
                f"{API_BASE_URL}/getStationMinMaxTime/{self.station_id}/3",
                timeout=20,
            ) as response:
                response.raise_for_status()
                bounds = await response.json()

            maximum = int(bounds["max"])
            minimum = maximum - 7 * 24 * 60 * 60
            async with self._session.get(
                f"{API_BASE_URL}/getStationTableData/"
                f"{self.station_id}/106/{minimum}/{maximum}",
                params={"pad": "1", "utc": "0", "valueType": "3"},
                timeout=20,
            ) as response:
                response.raise_for_status()
                payload = await response.json()

            data = payload.get("data", {})
            if not data:
                raise UpdateFailed("Das Datenportal enthält keine Messwerte")

            timestamp = max(int(key) for key in data)
            values = data[str(timestamp)]
            level = values.get("106")
            depth = values.get("gok")
            if level is None:
                raise UpdateFailed("Der aktuelle Grundwasserstand fehlt")

            return {
                "timestamp": datetime.fromtimestamp(timestamp, timezone.utc),
                "level": float(level),
                "depth": None if depth in (None, "") else float(depth),
                "meta": payload.get("meta", {}),
                "latitude": float(station["lat"]),
                "longitude": float(station["lon"]),
                "station_name": station.get("displayName"),
            }
        except UpdateFailed:
            raise
        except Exception as err:
            raise UpdateFailed(f"Messwerte konnten nicht geladen werden: {err}") from err


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = HlnugDataUpdateCoordinator(
        hass,
        entry.data[CONF_STATION_ID],
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)

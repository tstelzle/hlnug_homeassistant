from homeassistant.components.device_tracker import TrackerEntity
from homeassistant.components.device_tracker.const import SourceType
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([HlnugStationTracker(coordinator, entry)])


class HlnugStationTracker(CoordinatorEntity, TrackerEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator)
        station_id = entry.data["station_id"]
        self._attr_name = "Messstellenstandort"
        self._attr_unique_id = f"{station_id}_station_location"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, station_id)},
            name=entry.title,
            manufacturer="HLNUG",
            configuration_url=(
                "https://www.hlnug.de/messwerte/datenportal/messstelle/"
                f"4/10/{station_id}"
            ),
        )

    @property
    def source_type(self) -> SourceType:
        return SourceType.GPS

    @property
    def latitude(self) -> float:
        return self.coordinator.data["latitude"]

    @property
    def longitude(self) -> float:
        return self.coordinator.data["longitude"]

    @property
    def location_accuracy(self) -> int:
        return 0

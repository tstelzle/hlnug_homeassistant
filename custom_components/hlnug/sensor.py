from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


SENSORS = (
    SensorEntityDescription(
        key="groundwater_level",
        name="Grundwasserstand",
        native_unit_of_measurement="m ü. NN",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="groundwater_depth",
        name="Flurabstand",
        native_unit_of_measurement="m unter GOK",
        state_class=SensorStateClass.MEASUREMENT,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        HlnugSensor(coordinator, entry, description)
        for description in SENSORS
    )


class HlnugSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, description) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.data['station_id']}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.data["station_id"])},
            name=entry.title,
            manufacturer="HLNUG",
            configuration_url=(
                "https://www.hlnug.de/messwerte/datenportal/messstelle/"
                f"4/10/{entry.data['station_id']}"
            ),
        )

    @property
    def native_value(self):
        if self.entity_description.key == "groundwater_level":
            return self.coordinator.data["level"]
        return self.coordinator.data["depth"]

    @property
    def extra_state_attributes(self):
        attributes = {
            "measurement_timestamp": self.coordinator.data["timestamp"].isoformat(),
            "station_id": self.coordinator.station_id,
            "latitude": self.coordinator.data["latitude"],
            "longitude": self.coordinator.data["longitude"],
            "gps_coordinates": (
                f"{self.coordinator.data['latitude']},"
                f"{self.coordinator.data['longitude']}"
            ),
        }
        meta = self.coordinator.data["meta"].get("106", {})
        if meta.get("digits"):
            attributes["digits"] = meta["digits"]
        return attributes

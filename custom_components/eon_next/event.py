"""Event platform for the Eon Next integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .models import EonNextConfigEntry
from .tariff_helpers import build_day_rates


async def async_setup_entry(
    _hass: HomeAssistant,
    config_entry: EonNextConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up event entities from a config entry."""
    coordinator = config_entry.runtime_data.coordinator
    api = config_entry.runtime_data.api

    entities: list[EventEntity] = []
    for account in api.accounts:
        for meter in account.meters:
            entities.append(CurrentDayRatesEvent(coordinator, meter))

    async_add_entities(entities)


class EonNextEventBase(CoordinatorEntity, EventEntity):
    """Base class for Eon Next event entities."""

    def __init__(self, coordinator, data_key: str):
        super().__init__(coordinator)
        self._data_key = data_key

    @property
    def _meter_data(self) -> dict[str, Any] | None:
        if self.coordinator.data and self._data_key in self.coordinator.data:
            return self.coordinator.data[self._data_key]
        return None

    @property
    def available(self) -> bool:
        return super().available and self._meter_data is not None


class CurrentDayRatesEvent(EonNextEventBase):
    """Event entity that fires ``rates_updated`` with today's rate schedule.

    For flat-rate tariffs a single window covers the full day.  For
    time-of-use tariffs each rate period is a separate entry.
    """

    _attr_event_types = ["rates_updated"]

    def __init__(self, coordinator, meter):
        super().__init__(coordinator, meter.serial)
        self._attr_name = f"{meter.serial} Current Day Rates"
        self._attr_unique_id = f"{meter.serial}__current_day_rates"
        self._rates: list[dict[str, Any]] = []
        self._tariff_code: str | None = None

    @callback
    def _seed_from_coordinator(self) -> bool:
        """Populate the cache from data already present; True when seeded.

        Unlike the plain sensors (which read coordinator data live in their
        properties), this entity caches its schedule and only recomputes it in
        ``_handle_coordinator_update`` - which the coordinator invokes on
        refreshes *after* the entity is added.  The config-entry first refresh
        completes before the platform is set up, so without seeding the schedule
        would stay blank until the next poll after every restart.
        """
        data = self._meter_data
        if data is None:
            return False
        rates = build_day_rates(data)
        if not rates:
            return False
        self._rates = rates
        self._tariff_code = data.get("tariff_code")
        return True

    async def async_added_to_hass(self) -> None:
        """Seed from the already-fetched data so the schedule isn't blank until
        the first poll after a restart."""
        await super().async_added_to_hass()
        if self._seed_from_coordinator():
            self.async_write_ha_state()

    @callback
    def _handle_coordinator_update(self) -> None:
        """Fire rates_updated only when the schedule or tariff actually changes.

        The coordinator refreshes every 30 min; firing an identical event each
        time was ~48 duplicate events/day/meter written to the recorder.  The
        rate windows carry today's dates, so a midnight rollover still changes
        the output and fires exactly once.

        Hold the last good schedule through transient gaps.  A refresh can
        momentarily present no meter data (or a tariff-less snapshot) while
        every other sensor still reads it fine; publishing an empty schedule
        then blanks the dashboard's rate windows until the next good refresh.
        So once we hold a schedule we keep it rather than regressing to empty
        on a gap - a real tariff change still produces a non-empty schedule
        (or a flat single window) and updates normally.
        """
        data = self._meter_data
        if data is None:
            # Transient: coordinator momentarily lacks this meter's data.
            return

        new_rates = build_day_rates(data)
        new_code = data.get("tariff_code")

        # Don't regress a good schedule to empty on a transient data gap (an
        # empty build, or a momentarily tariff-less snapshot).
        if self._rates and (not new_rates or new_code is None):
            return

        if new_rates == self._rates and new_code == self._tariff_code:
            return

        self._rates = new_rates
        self._tariff_code = new_code
        self._trigger_event(
            "rates_updated",
            {"rates": self._rates, "tariff_code": self._tariff_code},
        )
        self.async_write_ha_state()

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "rates": self._rates,
            "tariff_code": self._tariff_code,
        }

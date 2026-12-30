"""DataUpdateCoordinator for the Eon Next integration."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .eonnext import (
    EonNext,
    EonNextApiError,
    EonNextAuthError,
    GasMeter,
    METER_TYPE_GAS,
    redact_secrets,
)
from .const import LIVE_PAGE_SIZE
from .statistics import (
    async_import_consumption_statistics,
    async_import_cost_statistics,
    live_window_start,
)
from .tariff_helpers import RateLookup, cost_consumption_entries, get_current_rate
from .unit_prices import PriceHistory, price_at

_LOGGER = logging.getLogger(__name__)


def ev_data_key(device_id: str) -> str:
    """Create a stable coordinator key for EV devices."""
    return f"ev::{device_id}"


class EonNextCoordinator(DataUpdateCoordinator):
    """Coordinator to manage fetching Eon Next data."""

    def __init__(self, hass, api: EonNext, update_interval_minutes: int = 30):
        super().__init__(
            hass,
            _LOGGER,
            name="Eon Next",
            update_interval=timedelta(minutes=update_interval_minutes),
        )
        self.api = api
        self.prices = PriceHistory(api)
        self.include_standing_charge = False
        # Meters whose whole cost history has been repriced since setup.
        self._costs_repriced: set[str] = set()
        self._cost_warning_logged: set[str] = set()
        self._consumption_probed: set[str] = set()

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Fetch data from the Eon Next API."""
        data: dict[str, dict[str, Any]] = {}
        errors: list[str] = []
        balances = await self._fetch_account_balances()
        # Only stamp a fresh timestamp when balances were actually fetched;
        # re-publishing a stale balance with "now" misrepresents its freshness.
        balance_updated_at = (
            dt_util.utcnow().isoformat() if balances is not None else None
        )

        for account in self.api.accounts:
            account_key = f"account::{account.account_number}"
            if balances and account.account_number in balances:
                account.balance = balances[account.account_number]
            prev_account = self.data.get(account_key, {}) if self.data else {}
            data[account_key] = {
                "type": "account",
                "account_number": account.account_number,
                "balance": self._pence_to_pounds(account.balance),
                "last_updated": balance_updated_at
                or prev_account.get("last_updated"),
            }

            account_tariffs = await self._fetch_tariff_data(account)

            for meter in account.meters:
                meter_key = meter.serial
                try:
                    await meter._update()

                    meter_data: dict[str, Any] = {
                        "type": meter.type,
                        "serial": meter.serial,
                        "meter_id": meter.meter_id,
                        "supply_point_id": meter.supply_point_id,
                        "latest_reading": meter.latest_reading,
                        "latest_reading_date": meter.latest_reading_date,
                        # Defaults for cost/tariff fields - overwritten below
                        # when the respective API calls succeed.
                        "daily_consumption": None,
                        "daily_consumption_last_reset": None,
                        "standing_charge": None,
                        "previous_day_cost": None,
                        "previous_day_consumption": None,
                        "previous_day_consumption_entry_count": 0,
                        "previous_day_consumption_data_complete": False,
                        "previous_day_consumption_last_reset": None,
                        "cost_period": None,
                        "unit_rate": None,
                        "tariff_name": None,
                        "tariff_code": None,
                        "tariff_type": None,
                        "tariff_unit_rate": None,
                        "tariff_standing_charge": None,
                        "tariff_valid_from": None,
                        "tariff_valid_to": None,
                        "tariff_rates_schedule": None,
                        "tariff_is_tou": False,
                    }

                    if (
                        meter.type == METER_TYPE_GAS
                        and isinstance(meter, GasMeter)
                        and meter.latest_reading is not None
                    ):
                        meter_data["latest_reading_kwh"] = meter.get_latest_reading_kwh(
                            meter.latest_reading
                        )

                    consumption, consumption_granularity = (
                        await self._fetch_consumption(meter)
                    )
                    if consumption is not None:
                        meter_data["consumption"] = consumption
                        daily = self._aggregate_daily_consumption(consumption)
                        meter_data["daily_consumption"] = daily["total"]
                        meter_data["daily_consumption_last_reset"] = daily[
                            "last_reset"
                        ]
                        yesterday = self._aggregate_yesterday_consumption_details(
                            consumption
                        )
                        meter_data["previous_day_consumption"] = yesterday["total"]
                        meter_data["previous_day_consumption_entry_count"] = yesterday[
                            "entry_count"
                        ]
                        meter_data["previous_day_consumption_data_complete"] = (
                            yesterday["entry_count"] >= 44
                        )
                        meter_data["previous_day_consumption_last_reset"] = (
                            self._yesterday_midnight_iso()
                        )

                        # Only half-hourly data is imported into external
                        # statistics.  Daily-granularity fallback covers today
                        # as one partial midnight bucket; importing it would be
                        # double-counted once half-hourly hours arrive (and the
                        # historical backfill owns complete past days).  Live
                        # imports always run now - the historical backfill
                        # recomputes sums instead of suspending them.
                        if consumption_granularity == "half_hour":
                            try:
                                await async_import_consumption_statistics(
                                    self.hass,
                                    meter.serial,
                                    meter.type,
                                    consumption,
                                )
                            except Exception as err:  # pylint: disable=broad-except
                                _LOGGER.debug(
                                    "Statistics import failed for meter %s: %s",
                                    meter.serial,
                                    err,
                                )
                            await self.async_import_costs(
                                meter, live_window_start()
                            )
                        elif (
                            consumption_granularity == "day"
                            and meter.type == METER_TYPE_GAS
                        ):
                            # Gas meters typically return daily totals rather
                            # than half-hourly slots, so consumption is not
                            # imported here (the backfill owns that).  Costs
                            # must still be priced on every poll so the live
                            # window stays current after the backfill finishes.
                            await self.async_import_costs(
                                meter, live_window_start()
                            )

                    tariff = (
                        account_tariffs.get(meter.supply_point_id)
                        if account_tariffs
                        else None
                    )
                    if tariff:
                        meter_data["tariff_name"] = tariff.get("tariff_name")
                        meter_data["tariff_code"] = tariff.get("tariff_code")
                        meter_data["tariff_type"] = tariff.get("tariff_type")
                        meter_data["tariff_unit_rate"] = self._pence_to_pounds(
                            tariff.get("unit_rate")
                        )
                        meter_data["tariff_standing_charge"] = self._pence_to_pounds(
                            tariff.get("standing_charge")
                        )
                        meter_data["tariff_valid_from"] = tariff.get("valid_from")
                        meter_data["tariff_valid_to"] = tariff.get("valid_to")
                        meter_data["tariff_rates_schedule"] = tariff.get(
                            "unit_rates_schedule"
                        )
                        meter_data["tariff_is_tou"] = tariff.get(
                            "tariff_is_tou", False
                        )
                    else:
                        # Retain previous tariff values on transient failures.
                        prev = self.data.get(meter_key, {}) if self.data else {}
                        if prev.get("tariff_name") is not None:
                            for key in (
                                "tariff_name",
                                "tariff_code",
                                "tariff_type",
                                "tariff_unit_rate",
                                "tariff_standing_charge",
                                "tariff_valid_from",
                                "tariff_valid_to",
                                "tariff_rates_schedule",
                                "tariff_is_tou",
                            ):
                                meter_data[key] = prev.get(key)
                            _LOGGER.debug(
                                "No new tariff data for meter %s; "
                                "retaining previous values",
                                meter.serial,
                            )
                        else:
                            _LOGGER.warning(
                                "No tariff data available for meter %s "
                                "(supply point %s) - tariff sensor will show "
                                "as unknown until data arrives from the API",
                                meter.serial,
                                meter.supply_point_id,
                            )

                    # Fall back to tariff-derived values for cost fields
                    # that the defunct daily-costs endpoint can no longer
                    # provide.  For time-of-use tariffs this resolves the
                    # rate for the *current* half-hour window rather than the
                    # schedule mean, so the "Current Unit Rate" sensor and the
                    # Energy Dashboard price the right rate.
                    if meter_data.get("unit_rate") is None:
                        current_rate = get_current_rate(meter_data)
                        if current_rate is not None:
                            meter_data["unit_rate"] = current_rate.rate
                    if (
                        meter_data.get("standing_charge") is None
                        and meter_data.get("tariff_standing_charge") is not None
                    ):
                        meter_data["standing_charge"] = meter_data[
                            "tariff_standing_charge"
                        ]

                    # Compute previous-day cost from consumption + tariff
                    # data when the cost endpoint cannot provide it.  Each
                    # half-hour is priced against its own rate window, so
                    # time-of-use tariffs (where overnight usage dominates by
                    # design) are costed correctly instead of at a flat mean.
                    # Require at least 44 half-hourly entries to avoid
                    # under-reporting from incomplete data.
                    _sc = meter_data.get("standing_charge")
                    if (
                        meter_data.get("previous_day_cost") is None
                        and consumption is not None
                        and _sc is not None
                    ):
                        yesterday_entries = self._yesterday_entries(consumption)
                        if len(yesterday_entries) >= 44:
                            rate_lookup = await self.async_rate_lookup(meter)
                            energy_cost = cost_consumption_entries(
                                meter_data, yesterday_entries, rate_lookup
                            )
                            if energy_cost is not None:
                                meter_data["previous_day_cost"] = round(
                                    energy_cost + float(_sc),
                                    4,
                                )
                                yesterday = (
                                    dt_util.now().date() - timedelta(days=1)
                                )
                                meter_data["cost_period"] = yesterday.isoformat()

                    # Final fallback: retain previous cost values for any
                    # fields still None to avoid flipping sensors to
                    # "unknown" on transient failures.  Cost fields are all
                    # derived from tariff + consumption above (there is no
                    # dedicated cost endpoint), so this always runs.
                    prev = self.data.get(meter_key, {}) if self.data else {}
                    _cost_keys = (
                        "standing_charge",
                        "previous_day_cost",
                        "cost_period",
                        "unit_rate",
                    )
                    retained = False
                    for k in _cost_keys:
                        if meter_data.get(k) is None and prev.get(k) is not None:
                            meter_data[k] = prev[k]
                            retained = True
                    if retained:
                        _LOGGER.debug(
                            "No new cost data for meter %s; "
                            "retaining previous values for unfilled fields",
                            meter.serial,
                        )
                    elif not any(
                        meter_data.get(k) is not None for k in _cost_keys
                    ):
                        if meter.serial not in self._cost_warning_logged:
                            _LOGGER.debug(
                                "No cost data available for meter %s - "
                                "standing charge, previous day cost, and "
                                "unit rate sensors will show as unknown "
                                "until a cost data source becomes available",
                                meter.serial,
                            )
                            self._cost_warning_logged.add(meter.serial)

                    if consumption is None:
                        prev = self.data.get(meter_key, {}) if self.data else {}
                        for k in (
                            "previous_day_consumption",
                            "previous_day_consumption_entry_count",
                            "previous_day_consumption_data_complete",
                            "previous_day_consumption_last_reset",
                        ):
                            if prev.get(k) is not None:
                                meter_data[k] = prev.get(k)

                    data[meter_key] = meter_data

                except EonNextAuthError as err:
                    _LOGGER.error("Authentication failed during update: %s", err)
                    raise ConfigEntryAuthFailed(
                        f"Authentication failed during update: {err}"
                    ) from err
                except EonNextApiError as err:
                    _LOGGER.warning("API error updating meter %s: %s", meter.serial, err)
                    errors.append(str(err))
                    if self.data and meter_key in self.data:
                        data[meter_key] = self.data[meter_key]
                except Exception as err:  # pylint: disable=broad-except
                    _LOGGER.warning("Unexpected error updating meter %s: %s", meter.serial, err)
                    errors.append(str(err))
                    if self.data and meter_key in self.data:
                        data[meter_key] = self.data[meter_key]

            for charger in account.ev_chargers:
                charger_key = ev_data_key(charger.device_id)
                try:
                    schedule = await self.api.async_get_smart_charging_schedule(
                        charger.device_id
                    )
                    schedule_slots = self._schedule_slots(schedule)

                    charger_data: dict[str, Any] = {
                        "type": "ev_charger",
                        "device_id": charger.device_id,
                        "serial": charger.serial,
                        "schedule": schedule_slots,
                    }
                    if schedule_slots:
                        charger_data["next_charge_start"] = schedule_slots[0]["start"]
                        charger_data["next_charge_end"] = schedule_slots[0]["end"]
                    if len(schedule_slots) > 1:
                        charger_data["next_charge_start_2"] = schedule_slots[1]["start"]
                        charger_data["next_charge_end_2"] = schedule_slots[1]["end"]

                    data[charger_key] = charger_data

                except EonNextAuthError as err:
                    _LOGGER.error("Authentication failed while updating EV data: %s", err)
                    raise ConfigEntryAuthFailed(
                        f"Authentication failed during EV update: {err}"
                    ) from err
                except EonNextApiError as err:
                    _LOGGER.debug("EV API data unavailable for %s: %s", charger.serial, err)
                    if self.data and charger_key in self.data:
                        data[charger_key] = self.data[charger_key]
                except Exception as err:  # pylint: disable=broad-except
                    _LOGGER.debug("Unexpected EV update error for %s: %s", charger.serial, err)
                    if self.data and charger_key in self.data:
                        data[charger_key] = self.data[charger_key]

        if not data and errors:
            raise UpdateFailed(f"Failed to fetch any data: {'; '.join(errors)}")

        return data

    def _find_meter(self, serial: str) -> Any | None:
        """Return the meter object with ``serial``, or None."""
        for account in self.api.accounts:
            for meter in account.meters:
                if meter.serial == serial:
                    return meter
        return None

    async def async_rate_lookup(self, meter: Any) -> RateLookup | None:
        """A GBP/kWh historic-rate lookup for ``meter``, or None if unavailable.

        Backed by the same :class:`PriceHistory` the cost statistics use (cached
        per supply point), so the dashboard peak/off-peak split and the Energy
        Dashboard cost statistic price from the same true-historic rates.
        Returns None for tariffs/periods with no published price history, so
        callers fall back to the current-schedule approximation.
        """
        try:
            prices = await self.prices.async_prices(meter)
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.debug(
                "Historic prices unavailable for meter %s: %s",
                getattr(meter, "serial", "?"),
                err,
            )
            return None
        if not prices.unit:
            return None
        periods = prices.unit
        return lambda when: price_at(periods, when)

    async def async_rate_lookup_for_serial(self, serial: str) -> RateLookup | None:
        """A historic-rate lookup by meter serial (used by the WebSocket split)."""
        meter = self._find_meter(serial)
        return await self.async_rate_lookup(meter) if meter is not None else None

    async def async_import_costs(self, meter: Any, since: datetime) -> None:
        """Write the cost of the meter's stored consumption from ``since``."""
        try:
            prices = await self.prices.async_prices(meter)
            # Reprice all history once per setup, so a changed option or a
            # corrected price list applies to the past too.
            repriced = meter.serial in self._costs_repriced
            done = await async_import_cost_statistics(
                self.hass,
                meter.serial,
                meter.type,
                prices,
                since if repriced else None,
                include_standing_charge=self.include_standing_charge,
            )
            if done:
                self._costs_repriced.add(meter.serial)
        except EonNextAuthError:
            raise
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.debug(
                "Cost statistics import failed for meter %s: %s", meter.serial, err
            )

    async def async_reprice_costs(self, meter: Any) -> None:
        """Reprice a meter's whole cost series over all stored consumption.

        The backfill's per-chunk cost imports only price each chunk against the
        consumption present at the time, so the stretch between the last costed
        region and the live window can be left uncosted (with ~1p boundary
        stubs).  Calling this once the backfill finishes a meter reprices
        everything in a single pass (``since=None``), so a clear-and-rebuild
        leaves complete cost without needing an integration reload.
        """
        try:
            prices = await self.prices.async_prices(meter)
            if await async_import_cost_statistics(
                self.hass,
                meter.serial,
                meter.type,
                prices,
                None,
                include_standing_charge=self.include_standing_charge,
            ):
                self._costs_repriced.add(meter.serial)
        except EonNextAuthError:
            raise
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.debug("Cost reprice failed for meter %s: %s", meter.serial, err)

    async def _fetch_tariff_data(self, account) -> dict[str, dict[str, Any]] | None:
        """Fetch tariff agreement data for all meter points on an account."""
        try:
            return await self.api.async_get_tariff_data(account.account_number)
        except EonNextAuthError as err:
            raise ConfigEntryAuthFailed(
                f"Authentication failed fetching tariffs: {err}"
            ) from err
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.warning(
                "Tariff data unavailable for account %s: %s",
                account.account_number,
                err,
            )
            return None

    async def _fetch_account_balances(self) -> dict[str, Any] | None:
        """Fetch account balances and refresh account objects."""
        try:
            return await self.api.async_get_account_balances()
        except EonNextAuthError as err:
            raise ConfigEntryAuthFailed(
                f"Authentication failed fetching account balances: {err}"
            ) from err
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.warning("Account balance refresh failed: %s", err)
            return None

    async def _fetch_consumption(
        self, meter
    ) -> tuple[list[dict[str, Any]] | None, str | None]:
        """Fetch consumption data, preferring half-hourly granularity.

        Tries half-hourly REST data first, covering the live window (local
        midnight ``LIVE_WINDOW_DAYS`` ago until now), then falls back to daily
        REST data.  E.ON's endpoint returns half-hourly slots when ``group_by``
        is omitted; ``group_by=half_hour`` is rejected with HTTP 400.

        Returns ``(entries, granularity)`` where granularity is
        ``"half_hour"`` or ``"day"``.  Callers must not import daily-granularity
        data into external statistics: today's partial daily bucket would be
        double-counted once the half-hourly hours become available.
        """
        # The window is aligned to local midnight so the statistics splice can
        # replace whole days, and sized to hold it on a 25-hour DST day.  The
        # same entries feed the daily/previous-day sensors, which need
        # yesterday complete even once today's slots have started arriving.
        try:
            result = await self.api.async_get_consumption(
                meter.type,
                meter.supply_point_id,
                meter.serial,
                group_by=None,
                page_size=LIVE_PAGE_SIZE,
                period_from=live_window_start().strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            entries = (result or {}).get("results") or []
            if entries and self._entries_are_half_hourly(entries):
                return entries, "half_hour"
            if entries:
                _LOGGER.debug(
                    "Consumption for meter %s was not half-hourly; using daily data",
                    meter.serial,
                )
        except EonNextAuthError:
            raise
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.debug(
                "REST half-hourly consumption unavailable for meter %s: %s",
                meter.serial,
                redact_secrets(err),
            )

        # Half-hourly data was empty or rejected.  Once per meter per run,
        # record which request shapes E.ON accepts so the cause is visible.
        await self._probe_half_hour_once(meter)

        # Fall back to daily-grouped REST data
        try:
            result = await self.api.async_get_consumption(
                meter.type,
                meter.supply_point_id,
                meter.serial,
                group_by="day",
                page_size=7,
            )
            if result and "results" in result and len(result["results"]) > 0:
                return result["results"], "day"
        except EonNextAuthError:
            raise
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.debug(
                "REST daily consumption unavailable for meter %s: %s",
                meter.serial,
                err,
            )

        return None, None

    @staticmethod
    def _entries_are_half_hourly(entries: list[dict[str, Any]]) -> bool:
        """False when entries carry intervals longer than one half-hour.

        Guards the statistics import: coarser buckets mislabelled as
        half-hourly would be spliced in as if they were single hours.  Entries
        without parseable interval bounds are given the benefit of the doubt.
        """
        for entry in entries[:3]:
            start = dt_util.parse_datetime(str(entry.get("interval_start") or ""))
            end = dt_util.parse_datetime(str(entry.get("interval_end") or ""))
            if start and end and (end - start) > timedelta(minutes=31):
                return False
        return True

    @staticmethod
    def _describe_consumption(result: dict[str, Any] | None) -> str:
        """One-line summary of a consumption response for the probe log."""
        if not result:
            return "HTTP 200 but no 'results' key"
        entries = result.get("results") or []
        if not entries:
            return "HTTP 200, 0 results"
        first, last = entries[0], entries[-1]
        span = "span unknown"
        start = dt_util.parse_datetime(str(first.get("interval_start") or ""))
        end = dt_util.parse_datetime(str(first.get("interval_end") or ""))
        if start and end:
            span = f"interval {int((end - start).total_seconds() // 60)} min"
        non_null = sum(1 for e in entries if e.get("consumption") is not None)
        return (
            f"HTTP 200, {len(entries)} results ({non_null} with a value), {span}, "
            f"first {first.get('interval_start')}, last {last.get('interval_start')}"
        )

    async def _probe_half_hour_once(self, meter) -> None:
        """Diagnostic: log which consumption request shapes E.ON accepts.

        Runs at most once per meter per Home Assistant run, and only after the
        half-hourly request produced no data.  Purely informational: nothing
        from the probe feeds sensors or statistics.
        """
        if meter.serial in self._consumption_probed:
            return
        self._consumption_probed.add(meter.serial)

        fmt = "%Y-%m-%dT%H:%M:%SZ"
        period_from = dt_util.as_utc(
            dt_util.start_of_local_day(dt_util.now().date() - timedelta(days=2))
        ).strftime(fmt)
        variants: list[tuple[str, dict[str, Any]]] = [
            (
                "no group_by + period_from (current request)",
                {
                    "group_by": None,
                    "page_size": LIVE_PAGE_SIZE,
                    "period_from": period_from,
                },
            ),
            ("no group_by", {"group_by": None, "page_size": 100}),
            (
                "group_by=half_hour (previous request)",
                {"group_by": "half_hour", "page_size": 100},
            ),
            ("group_by=hour", {"group_by": "hour", "page_size": 48}),
        ]

        lines: list[str] = []
        for label, kwargs in variants:
            try:
                result = await self.api.async_get_consumption(
                    meter.type, meter.supply_point_id, meter.serial, **kwargs
                )
                outcome = self._describe_consumption(result)
            except EonNextAuthError:
                outcome = "authentication rejected"
            except Exception as err:  # pylint: disable=broad-except
                outcome = redact_secrets(err)
            lines.append(f"  - {label}: {outcome}")

        _LOGGER.warning(
            "Half-hourly consumption is unavailable for meter %s; E.ON's response "
            "to each request shape:\n%s",
            meter.serial,
            "\n".join(lines),
        )

    @staticmethod
    def _pence_to_pounds(value: Any) -> float | None:
        """Convert a pence value to pounds, returning None on failure."""
        if value is None:
            return None
        try:
            return round(float(value) / 100.0, 4)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _aggregate_daily_consumption(
        consumption_results: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Sum today's consumption and derive last_reset from the data.

        Filters entries to today's date in Home Assistant local time and sums
        their consumption values.  Returns a dict with:

        * ``total`` - summed kWh (float) or ``None`` when no data at all.
        * ``last_reset`` - the ``interval_start`` of the earliest today
          entry when data exists, or today's local midnight (ISO 8601)
          when consumption data is available but no entries match today
          yet (so the sensor reads "0 kWh" instead of "unknown").
        """
        now = dt_util.now()
        today = now.date()

        total = 0.0
        has_value = False
        has_today_entry = False
        earliest_start_utc: datetime | None = None
        earliest_start: str | None = None

        for entry in consumption_results:
            interval_start = entry.get("interval_start") or ""
            parsed_start = dt_util.parse_datetime(str(interval_start))
            if parsed_start is None:
                continue

            if parsed_start.tzinfo is None:
                parsed_start = parsed_start.replace(tzinfo=timezone.utc)

            local_start = dt_util.as_local(parsed_start)
            parsed_start_utc = dt_util.as_utc(local_start)

            # Keep entries whose local date falls on today.
            if local_start.date() != today:
                continue

            has_today_entry = True

            consumption = entry.get("consumption")
            if consumption is None:
                continue
            try:
                val = float(consumption)
            except (TypeError, ValueError):
                continue

            total += val
            has_value = True
            if earliest_start_utc is None or parsed_start_utc < earliest_start_utc:
                earliest_start_utc = parsed_start_utc
                earliest_start = interval_start

        if has_value:
            return {"total": round(total, 3), "last_reset": earliest_start}

        # Today entries exist but all have None/invalid consumption -
        # report as unknown rather than a misleading 0 kWh.
        if has_today_entry:
            return {"total": None, "last_reset": None}

        # No entries for today yet - report zero with midnight as the
        # reset point so the sensor reads "0 kWh" rather than "unknown"
        # while waiting for today's data to arrive from the smart meter.
        if consumption_results:
            today_midnight = now.replace(
                hour=0, minute=0, second=0, microsecond=0
            )
            return {"total": 0.0, "last_reset": today_midnight.isoformat()}

        return {"total": None, "last_reset": None}

    @staticmethod
    def _aggregate_yesterday_consumption(
        consumption_results: list[dict[str, Any]],
        *,
        min_entries: int = 1,
    ) -> float | None:
        """Sum yesterday's consumption from the given results.

        Returns the total in kWh, or ``None`` if the number of matched
        yesterday entries is below *min_entries* (default 1).  Use a
        higher threshold (e.g. 44) when the result feeds a cost
        calculation to avoid under-reporting from incomplete data.
        """
        yesterday = dt_util.now().date() - timedelta(days=1)

        total = 0.0
        count = 0

        for entry in consumption_results:
            interval_start = entry.get("interval_start") or ""
            parsed_start = dt_util.parse_datetime(str(interval_start))
            if parsed_start is None:
                continue

            if parsed_start.tzinfo is None:
                parsed_start = parsed_start.replace(tzinfo=timezone.utc)

            local_start = dt_util.as_local(parsed_start)
            if local_start.date() != yesterday:
                continue

            consumption = entry.get("consumption")
            if consumption is None:
                continue
            try:
                val = float(consumption)
            except (TypeError, ValueError):
                continue

            total += val
            count += 1

        if count < min_entries:
            return None
        return round(total, 3)

    @staticmethod
    def _aggregate_yesterday_consumption_details(
        consumption_results: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Return yesterday kWh total and contributing entry count."""
        yesterday = dt_util.now().date() - timedelta(days=1)
        total = 0.0
        count = 0

        for entry in consumption_results:
            interval_start = entry.get("interval_start") or ""
            parsed_start = dt_util.parse_datetime(str(interval_start))
            if parsed_start is None:
                continue

            if parsed_start.tzinfo is None:
                parsed_start = parsed_start.replace(tzinfo=timezone.utc)

            local_start = dt_util.as_local(parsed_start)
            if local_start.date() != yesterday:
                continue

            consumption = entry.get("consumption")
            if consumption is None:
                continue
            try:
                val = float(consumption)
            except (TypeError, ValueError):
                continue

            total += val
            count += 1

        return {
            "total": round(total, 3) if count else None,
            "entry_count": count,
        }

    @staticmethod
    def _yesterday_entries(
        consumption_results: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Return the raw consumption entries that fall on yesterday (local)."""
        yesterday = dt_util.now().date() - timedelta(days=1)
        entries: list[dict[str, Any]] = []
        for entry in consumption_results:
            interval_start = entry.get("interval_start") or ""
            parsed_start = dt_util.parse_datetime(str(interval_start))
            if parsed_start is None:
                continue
            if parsed_start.tzinfo is None:
                parsed_start = parsed_start.replace(tzinfo=timezone.utc)
            if dt_util.as_local(parsed_start).date() == yesterday:
                entries.append(entry)
        return entries

    @staticmethod
    def _yesterday_midnight_iso() -> str:
        """Return yesterday's local midnight in ISO 8601 format.

        Uses ``start_of_local_day`` on yesterday's date so the correct UTC
        offset for *that* day is applied (reusing today's offset via
        ``replace()`` is wrong across a DST transition).
        """
        yesterday = dt_util.now().date() - timedelta(days=1)
        return dt_util.start_of_local_day(yesterday).isoformat()

    @staticmethod
    def _schedule_slots(schedule: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
        """Normalize and sort EV schedule slots."""
        if not schedule:
            return []

        slots = []
        for item in schedule:
            if not isinstance(item, dict):
                continue
            start = item.get("start")
            end = item.get("end")
            if not start or not end:
                continue
            slots.append(
                {
                    "start": start,
                    "end": end,
                    "type": item.get("type"),
                    "energy_added_kwh": item.get("energyAddedKwh"),
                }
            )

        try:
            slots.sort(key=lambda item: str(item["start"]))
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.debug("Unable to sort EV schedule slots by start time: %s", err)
        return slots

"""Unit tests for tariff_helpers rate calculation and off-peak detection."""

from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
from typing import Any
from unittest.mock import patch

import pytest

from custom_components.eon_next.tariff_patterns import get_tariff_pattern
from custom_components.eon_next.tariff_helpers import (
    PeakSplit,
    build_day_rates,
    cost_consumption_entries,
    get_current_rate,
    get_next_rate,
    get_off_peak_metadata,
    get_previous_rate,
    is_off_peak,
    off_peak_for_timestamp,
    rate_for_timestamp,
    split_consumption_by_peak,
    split_hours_by_peak,
)

# Dynamic reference time: today at 03:00 UTC - inside a typical off-peak
# window.  All schedule timestamps are derived from this so the tests
# remain valid regardless of when they run.
_REF_DATE = datetime.now(tz=timezone.utc).replace(
    hour=3, minute=0, second=0, microsecond=0
)
_REF_DATE_ISO = _REF_DATE.date().isoformat()
_PREV_DATE_ISO = (_REF_DATE - timedelta(days=1)).date().isoformat()
# For local-time tests assume BST-like offset (UTC+1), so local = 04:00.
_REF_LOCAL = _REF_DATE + timedelta(hours=1)


def _patch_utcnow():
    return patch("homeassistant.util.dt.utcnow", return_value=_REF_DATE)


def _patch_now(local: datetime | None = None):
    return patch(
        "homeassistant.util.dt.now", return_value=local or _REF_LOCAL
    )


def _make_schedule_entry(
    value: float, valid_from: str, valid_to: str
) -> dict[str, Any]:
    return {"value": value, "validFrom": valid_from, "validTo": valid_to}


def _ts(hour: int, date_iso: str | None = None) -> str:
    """Build an ISO timestamp string for *hour* on *date_iso* (default today)."""
    d = date_iso or _REF_DATE_ISO
    return f"{d}T{hour:02d}:00:00+00:00"


# ── Flat-rate meter data ──────────────────────────────────────

def _flat_meter_data(unit_rate: float = 0.2236) -> dict[str, Any]:
    return {
        "tariff_unit_rate": unit_rate,
        "tariff_is_tou": False,
        "tariff_rates_schedule": None,
        "tariff_code": "E-1R-NEXT-FLEX-01",
    }


# ── ToU meter data with API schedule ─────────────────────────

def _tou_meter_data_with_schedule() -> dict[str, Any]:
    """ToU meter with API schedule spanning 02:00–05:00 off-peak, 05:00–08:00 peak."""
    return {
        "tariff_unit_rate": 0.10,
        "tariff_is_tou": True,
        "tariff_code": "E-1R-NEXT-DRIVE-01",
        "tariff_rates_schedule": [
            _make_schedule_entry(7.0, _ts(2), _ts(5)),
            _make_schedule_entry(25.0, _ts(5), _ts(8)),
            _make_schedule_entry(25.0, _ts(21, _PREV_DATE_ISO), _ts(2)),
        ],
    }


# ── ToU meter data with pattern fallback ─────────────────────

def _tou_meter_data_pattern_only() -> dict[str, Any]:
    """ToU meter without time windows - falls back to tariff_patterns registry."""
    return {
        "tariff_unit_rate": 0.10,
        "tariff_is_tou": True,
        "tariff_code": "E-1R-NEXT-DRIVE-01",
        "tariff_rates_schedule": [
            {"value": 7.0},
            {"value": 25.0},
        ],
    }


def _local_at(hour: int) -> datetime:
    """Return a datetime for today at *hour* in the reference timezone."""
    return _REF_DATE.replace(hour=hour)


# ═══════════════════════════════════════════════════════════════
# get_previous_rate
# ═══════════════════════════════════════════════════════════════


class TestGetPreviousRate:
    def test_returns_none_when_no_unit_rate(self) -> None:
        assert get_previous_rate({}) is None

    def test_flat_rate_returns_current(self) -> None:
        info = get_previous_rate(_flat_meter_data(0.22))
        assert info is not None
        assert info.rate == 0.22
        assert info.is_off_peak is False

    def test_tou_api_schedule_returns_previous_window(self) -> None:
        """At 03:00 UTC we're in the 7p off-peak window; previous should be 25p peak."""
        data = _tou_meter_data_with_schedule()
        with _patch_utcnow():
            info = get_previous_rate(data)
        assert info is not None
        assert info.rate == pytest.approx(0.25)
        assert info.is_off_peak is False

    def test_tou_pattern_fallback_during_off_peak(self) -> None:
        """NEXT-DRIVE off-peak is 00:00–07:00 local.  At 04:00 local -> previous was peak."""
        data = _tou_meter_data_pattern_only()
        with _patch_utcnow(), _patch_now(_local_at(4)):
            info = get_previous_rate(data)
        assert info is not None
        assert info.rate == pytest.approx(0.25)
        assert info.is_off_peak is False

    def test_tou_pattern_fallback_during_peak(self) -> None:
        """At 08:00 local (peak) -> previous was off-peak."""
        data = _tou_meter_data_pattern_only()
        with _patch_utcnow(), _patch_now(_local_at(8)):
            info = get_previous_rate(data)
        assert info is not None
        assert info.rate == pytest.approx(0.07)
        assert info.is_off_peak is True


# ═══════════════════════════════════════════════════════════════
# get_next_rate
# ═══════════════════════════════════════════════════════════════


class TestGetNextRate:
    def test_returns_none_when_no_unit_rate(self) -> None:
        assert get_next_rate({}) is None

    def test_flat_rate_returns_current(self) -> None:
        info = get_next_rate(_flat_meter_data(0.22))
        assert info is not None
        assert info.rate == 0.22

    def test_tou_api_schedule_returns_next_window(self) -> None:
        """At 03:00 UTC we're in 7p off-peak; next different rate is 25p peak at 05:00."""
        data = _tou_meter_data_with_schedule()
        with _patch_utcnow():
            info = get_next_rate(data)
        assert info is not None
        assert info.rate == pytest.approx(0.25)
        assert info.is_off_peak is False

    def test_tou_pattern_fallback_during_off_peak(self) -> None:
        data = _tou_meter_data_pattern_only()
        with _patch_utcnow(), _patch_now(_local_at(4)):
            info = get_next_rate(data)
        assert info is not None
        assert info.rate == pytest.approx(0.25)
        assert info.is_off_peak is False

    def test_tou_pattern_fallback_during_peak(self) -> None:
        data = _tou_meter_data_pattern_only()
        with _patch_utcnow(), _patch_now(_local_at(8)):
            info = get_next_rate(data)
        assert info is not None
        assert info.rate == pytest.approx(0.07)
        assert info.is_off_peak is True


# ═══════════════════════════════════════════════════════════════
# is_off_peak
# ═══════════════════════════════════════════════════════════════


class TestIsOffPeak:
    def test_returns_none_for_flat_rate(self) -> None:
        assert is_off_peak(_flat_meter_data()) is None

    def test_api_schedule_off_peak_window(self) -> None:
        """At 03:00 UTC, inside the 7p window (the cheapest) -> True."""
        data = _tou_meter_data_with_schedule()
        with _patch_utcnow():
            assert is_off_peak(data) is True

    def test_api_schedule_peak_window(self) -> None:
        """At 06:00 UTC, inside the 25p window -> False."""
        data = _tou_meter_data_with_schedule()
        with patch("homeassistant.util.dt.utcnow", return_value=_REF_DATE.replace(hour=6)):
            assert is_off_peak(data) is False

    def test_pattern_fallback_off_peak(self) -> None:
        data = _tou_meter_data_pattern_only()
        with _patch_now(_local_at(4)):
            assert is_off_peak(data) is True

    def test_pattern_fallback_peak(self) -> None:
        data = _tou_meter_data_pattern_only()
        with _patch_now(_local_at(8)):
            assert is_off_peak(data) is False

    def test_returns_none_for_tou_without_data(self) -> None:
        data = {
            "tariff_is_tou": True,
            "tariff_rates_schedule": [],
            "tariff_code": "UNKNOWN-TARIFF",
        }
        with _patch_utcnow(), _patch_now():
            assert is_off_peak(data) is None


# ═══════════════════════════════════════════════════════════════
# get_off_peak_metadata
# ═══════════════════════════════════════════════════════════════


class TestGetOffPeakMetadata:
    def test_empty_for_flat_rate(self) -> None:
        assert get_off_peak_metadata(_flat_meter_data()) == {}

    def test_api_schedule_returns_rate_name_and_transition(self) -> None:
        data = _tou_meter_data_with_schedule()
        with _patch_utcnow():
            meta = get_off_peak_metadata(data)
        assert meta["current_rate_name"] == "off_peak"
        assert meta["next_transition"] == _ts(5)

    def test_pattern_fallback_returns_rate_name(self) -> None:
        data = _tou_meter_data_pattern_only()
        with _patch_now(_local_at(4)):
            meta = get_off_peak_metadata(data)
        assert meta["current_rate_name"] == "off_peak"
        assert "next_transition" in meta

    def test_schedule_without_current_window_falls_back_to_pattern(self) -> None:
        """A ToU schedule whose windows don't cover "now" must fall through to
        the tariff pattern (matching is_off_peak/get_current_rate) so the
        boundary-refresh mixin still gets a next_transition to schedule on."""
        # All schedule windows are on the previous day, so none is current at
        # _REF_DATE; the NEXT-DRIVE pattern then classifies 04:00 local as
        # off-peak instead of returning an empty dict.
        data = {
            "tariff_unit_rate": 0.10,
            "tariff_is_tou": True,
            "tariff_code": "E-1R-NEXT-DRIVE-01",
            "tariff_rates_schedule": [
                _make_schedule_entry(
                    7.0, _ts(2, _PREV_DATE_ISO), _ts(5, _PREV_DATE_ISO)
                ),
                _make_schedule_entry(
                    25.0, _ts(5, _PREV_DATE_ISO), _ts(8, _PREV_DATE_ISO)
                ),
            ],
        }
        with _patch_utcnow(), _patch_now(_local_at(4)):
            meta = get_off_peak_metadata(data)
        assert meta["current_rate_name"] == "off_peak"
        assert "next_transition" in meta


# ═══════════════════════════════════════════════════════════════
# build_day_rates
# ═══════════════════════════════════════════════════════════════


class TestBuildDayRates:
    def test_empty_when_no_unit_rate(self) -> None:
        assert build_day_rates({}) == []

    def test_flat_rate_single_window(self) -> None:
        data = _flat_meter_data(0.22)
        with _patch_now():
            rates = build_day_rates(data)
        assert len(rates) == 1
        assert rates[0]["rate"] == 0.22
        assert rates[0]["is_off_peak"] is False

    def test_api_schedule_filters_to_today(self) -> None:
        data = _tou_meter_data_with_schedule()
        with _patch_now(), _patch_utcnow():
            rates = build_day_rates(data)
        assert len(rates) > 0
        for r in rates:
            assert "start" in r
            assert "end" in r
            assert "rate" in r
            assert "is_off_peak" in r

    def test_pattern_fallback_builds_windows(self) -> None:
        data = _tou_meter_data_pattern_only()
        with _patch_now(_local_at(12)):
            rates = build_day_rates(data)
        assert len(rates) >= 2
        off_peak_windows = [r for r in rates if r["is_off_peak"]]
        peak_windows = [r for r in rates if not r["is_off_peak"]]
        assert len(off_peak_windows) >= 1
        assert len(peak_windows) >= 1

    def test_pattern_fallback_rates_match_schedule_values(self) -> None:
        data = _tou_meter_data_pattern_only()
        with _patch_now(_local_at(12)):
            rates = build_day_rates(data)
        off_peak = [r for r in rates if r["is_off_peak"]]
        peak = [r for r in rates if not r["is_off_peak"]]
        if off_peak:
            assert off_peak[0]["rate"] == pytest.approx(0.07)
        if peak:
            assert peak[0]["rate"] == pytest.approx(0.25)

    def test_pattern_windows_before_schedule_arrives(self) -> None:
        """A ToU tariff with a known pattern but no schedule yet still draws
        the window *times*, using the mean unit rate as a placeholder for both
        tiers until the real per-tier rates arrive."""
        data = {
            "tariff_unit_rate": 0.18,
            "tariff_is_tou": True,
            "tariff_code": "E-1R-NEXT-DRIVE-01",
            "tariff_rates_schedule": None,
        }
        with _patch_now(_local_at(12)):
            rates = build_day_rates(data)
        assert len(rates) >= 2
        assert any(r["is_off_peak"] for r in rates)
        assert any(not r["is_off_peak"] for r in rates)
        # Placeholder: both tiers carry the mean rate until the schedule lands,
        # so consumers that need a genuine split ignore it (equal rates).
        assert all(r["rate"] == pytest.approx(0.18) for r in rates)


# ═══════════════════════════════════════════════════════════════
# Edge cases
# ═══════════════════════════════════════════════════════════════


class TestEdgeCases:
    def test_schedule_with_invalid_values_skipped(self) -> None:
        data = {
            "tariff_unit_rate": 0.10,
            "tariff_is_tou": True,
            "tariff_code": "E-1R-NEXT-DRIVE-01",
            "tariff_rates_schedule": [
                {"value": "bad", "validFrom": _ts(0), "validTo": _ts(6)},
            ],
        }
        with _patch_utcnow(), _patch_now():
            info = get_previous_rate(data)
        assert info is not None
        assert info.rate == 0.10

    def test_empty_schedule_falls_through(self) -> None:
        data = {
            "tariff_unit_rate": 0.15,
            "tariff_is_tou": True,
            "tariff_rates_schedule": [],
            "tariff_code": "UNKNOWN-01",
        }
        with _patch_utcnow(), _patch_now():
            info = get_previous_rate(data)
        assert info is not None
        assert info.rate == 0.15

    def test_none_schedule_falls_through(self) -> None:
        data = {
            "tariff_unit_rate": 0.15,
            "tariff_is_tou": True,
            "tariff_rates_schedule": None,
            "tariff_code": "UNKNOWN-01",
        }
        with _patch_utcnow(), _patch_now():
            info = get_next_rate(data)
        assert info is not None
        assert info.rate == 0.15


# ═══════════════════════════════════════════════════════════════
# get_current_rate (4.1)
# ═══════════════════════════════════════════════════════════════


class TestGetCurrentRate:
    def test_returns_none_when_no_unit_rate(self) -> None:
        assert get_current_rate({}) is None

    def test_flat_rate_returns_flat(self) -> None:
        info = get_current_rate(_flat_meter_data(0.22))
        assert info is not None
        assert info.rate == 0.22
        assert info.is_off_peak is False

    def test_tou_api_schedule_returns_current_window(self) -> None:
        """At 03:00 UTC we're in the 7p off-peak window - not the mean."""
        data = _tou_meter_data_with_schedule()
        with _patch_utcnow():
            info = get_current_rate(data)
        assert info is not None
        assert info.rate == pytest.approx(0.07)
        assert info.is_off_peak is True

    def test_tou_does_not_return_schedule_mean(self) -> None:
        """The mean of 7/25/25 is 19p; the current window must win."""
        data = _tou_meter_data_with_schedule()
        with _patch_utcnow():
            info = get_current_rate(data)
        assert info is not None
        assert info.rate != pytest.approx(0.19)

    def test_tou_pattern_fallback_off_peak(self) -> None:
        """Pattern-only NEXT-DRIVE at 04:00 local off-peak -> min rate 7p."""
        data = _tou_meter_data_pattern_only()
        with _patch_utcnow(), _patch_now(_local_at(4)):
            info = get_current_rate(data)
        assert info is not None
        assert info.rate == pytest.approx(0.07)
        assert info.is_off_peak is True


# ═══════════════════════════════════════════════════════════════
# rate_for_timestamp + cost_consumption_entries (4.2 / 4.3)
# ═══════════════════════════════════════════════════════════════


class TestRateForTimestamp:
    def test_flat_rate_any_time(self) -> None:
        rate = rate_for_timestamp(_flat_meter_data(0.22), _REF_DATE)
        assert rate == pytest.approx(0.22)

    def test_off_peak_window(self) -> None:
        # 03:00 UTC falls in the 02:00–05:00 off-peak (7p) window.
        rate = rate_for_timestamp(
            _tou_meter_data_with_schedule(), _REF_DATE.replace(hour=3)
        )
        assert rate == pytest.approx(0.07)

    def test_peak_window(self) -> None:
        # 06:00 UTC falls in the 05:00–08:00 peak (25p) window.
        rate = rate_for_timestamp(
            _tou_meter_data_with_schedule(), _REF_DATE.replace(hour=6)
        )
        assert rate == pytest.approx(0.25)


class TestCostConsumptionEntries:
    def test_prices_each_entry_against_its_window(self) -> None:
        data = _tou_meter_data_with_schedule()
        entries = [
            {"interval_start": _ts(3), "consumption": 1.0},  # off-peak 7p
            {"interval_start": _ts(6), "consumption": 2.0},  # peak 25p
        ]
        # 1.0*0.07 + 2.0*0.25 = 0.57 (not 3.0 * mean).
        assert cost_consumption_entries(data, entries) == pytest.approx(0.57)

    def test_flat_rate_sums_at_flat(self) -> None:
        data = _flat_meter_data(0.20)
        entries = [
            {"interval_start": _ts(3), "consumption": 1.0},
            {"interval_start": _ts(6), "consumption": 2.5},
        ]
        assert cost_consumption_entries(data, entries) == pytest.approx(0.70)

    def test_returns_none_when_nothing_priced(self) -> None:
        assert cost_consumption_entries({}, []) is None

    def test_skips_malformed_entries(self) -> None:
        data = _flat_meter_data(0.20)
        entries = [
            {"interval_start": None, "consumption": 5},
            {"interval_start": _ts(3), "consumption": "bad"},
            {"interval_start": _ts(3), "consumption": 1.0},
        ]
        assert cost_consumption_entries(data, entries) == pytest.approx(0.20)


def _hh(hour: int, kwh: float, date_iso: str | None = None) -> dict[str, Any]:
    """A half-hourly consumption entry (30-min interval) at *hour*:00."""
    d = date_iso or _REF_DATE_ISO
    return {
        "interval_start": _ts(hour, d),
        "interval_end": f"{d}T{hour:02d}:30:00+00:00",
        "consumption": kwh,
    }


class TestOffPeakForTimestamp:
    def test_flat_rate_returns_none(self) -> None:
        assert off_peak_for_timestamp(_flat_meter_data(), _REF_DATE) is None

    def test_schedule_off_peak_window(self) -> None:
        data = _tou_meter_data_with_schedule()
        assert off_peak_for_timestamp(data, _REF_DATE.replace(hour=3)) is True

    def test_schedule_peak_window(self) -> None:
        data = _tou_meter_data_with_schedule()
        assert off_peak_for_timestamp(data, _REF_DATE.replace(hour=6)) is False


class TestSplitConsumptionByPeak:
    def test_splits_kwh_and_cost_by_window(self) -> None:
        data = _tou_meter_data_with_schedule()
        entries = [_hh(3, 1.0), _hh(6, 2.0)]  # off-peak 7p, peak 25p
        result = split_consumption_by_peak(data, entries)
        assert result == {
            _REF_DATE_ISO: PeakSplit(
                peak_kwh=2.0,
                offpeak_kwh=1.0,
                peak_cost=pytest.approx(0.50),
                offpeak_cost=pytest.approx(0.07),
            )
        }

    def test_flat_rate_returns_none(self) -> None:
        assert split_consumption_by_peak(_flat_meter_data(0.20), [_hh(3, 1.0)]) is None

    def test_skips_coarse_daily_buckets(self) -> None:
        data = _tou_meter_data_with_schedule()
        next_day_iso = (_REF_DATE + timedelta(days=1)).date().isoformat()
        # A daily bucket (24h interval) must not be mislabelled as one slot.
        daily = {
            "interval_start": _ts(0),
            "interval_end": _ts(0, next_day_iso),
            "consumption": 12.0,
        }
        assert split_consumption_by_peak(data, [daily]) is None

    def test_groups_by_local_day(self) -> None:
        data = _tou_meter_data_with_schedule()
        entries = [_hh(3, 1.0), _hh(3, 2.0, _PREV_DATE_ISO)]
        result = split_consumption_by_peak(data, entries)
        assert result is not None
        assert set(result) == {_REF_DATE_ISO, _PREV_DATE_ISO}
        assert result[_PREV_DATE_ISO].offpeak_kwh == 2.0

    def test_returns_none_when_nothing_splittable(self) -> None:
        assert split_consumption_by_peak(_tou_meter_data_with_schedule(), []) is None


# A TOU tariff whose code matches no pattern, with a schedule that only spans
# "today" (00:00-06:00 cheap, 06:00-23:00 peak) - mirrors the live schedule
# that rolls forward each day. A day outside that span must still classify via
# the recurring time-of-day profile.
def _tou_meter_no_pattern_today_only() -> dict[str, Any]:
    return {
        "tariff_unit_rate": 0.16,
        "tariff_is_tou": True,
        "tariff_code": "E-TOU-MYSTERY-01",
        "tariff_rates_schedule": [
            _make_schedule_entry(7.0, _ts(0), _ts(6)),
            _make_schedule_entry(25.0, _ts(6), _ts(23)),
        ],
    }


_FUTURE = _REF_DATE + timedelta(days=12)
_FUTURE_ISO = _FUTURE.date().isoformat()


class TestTimeOfDayProfile:
    """A day the live schedule no longer spans still classifies by time of day."""

    def test_off_peak_from_profile_out_of_schedule_range(self) -> None:
        data = _tou_meter_no_pattern_today_only()
        assert off_peak_for_timestamp(data, _FUTURE.replace(hour=3)) is True
        assert off_peak_for_timestamp(data, _FUTURE.replace(hour=9)) is False

    def test_rate_from_profile_out_of_schedule_range(self) -> None:
        data = _tou_meter_no_pattern_today_only()
        assert rate_for_timestamp(data, _FUTURE.replace(hour=3)) == pytest.approx(0.07)
        assert rate_for_timestamp(data, _FUTURE.replace(hour=9)) == pytest.approx(0.25)

    def test_split_survives_schedule_rollover(self) -> None:
        data = _tou_meter_no_pattern_today_only()
        entries = [_hh(3, 1.0, _FUTURE_ISO), _hh(9, 2.0, _FUTURE_ISO)]
        assert split_consumption_by_peak(data, entries) == {
            _FUTURE_ISO: PeakSplit(
                peak_kwh=2.0,
                offpeak_kwh=1.0,
                peak_cost=pytest.approx(0.50),
                offpeak_cost=pytest.approx(0.07),
            )
        }


class TestSplitHoursByPeak:
    def test_splits_hourly_rows_by_window(self) -> None:
        data = _tou_meter_data_with_schedule()
        # 03:00 off-peak (7p), 06:00 peak (25p); two rows => splittable day.
        hours = [
            (_REF_DATE.replace(hour=3), 1.0),
            (_REF_DATE.replace(hour=6), 2.0),
        ]
        assert split_hours_by_peak(data, hours) == {
            _REF_DATE_ISO: PeakSplit(
                peak_kwh=2.0,
                offpeak_kwh=1.0,
                peak_cost=pytest.approx(0.50),
                offpeak_cost=pytest.approx(0.07),
            )
        }

    def test_single_hour_day_skipped_as_daily_bucket(self) -> None:
        data = _tou_meter_data_with_schedule()
        hours = [(_REF_DATE.replace(hour=3), 12.0)]
        assert split_hours_by_peak(data, hours) is None

    def test_flat_rate_returns_none(self) -> None:
        hours = [(_REF_DATE.replace(hour=3), 1.0), (_REF_DATE.replace(hour=6), 2.0)]
        assert split_hours_by_peak(_flat_meter_data(0.20), hours) is None


class TestRateLookupInjection:
    """A supplied rate_lookup prices the cost; classification stays time-of-day."""

    def test_split_prices_with_lookup_keeps_time_of_day_classification(self) -> None:
        data = _tou_meter_data_with_schedule()
        entries = [_hh(3, 1.0), _hh(6, 2.0)]  # 03:00 off-peak, 06:00 peak
        # Historic lookup returns a flat 0.10 regardless of the schedule's 7p/25p.
        result = split_consumption_by_peak(data, entries, lambda _when: 0.10)
        day = result[_REF_DATE_ISO]
        assert day.offpeak_kwh == 1.0 and day.peak_kwh == 2.0
        assert day.offpeak_cost == pytest.approx(0.10)  # 1.0 * 0.10 (lookup)
        assert day.peak_cost == pytest.approx(0.20)  # 2.0 * 0.10 (lookup)

    def test_split_falls_back_when_lookup_returns_none(self) -> None:
        data = _tou_meter_data_with_schedule()
        entries = [_hh(3, 1.0), _hh(6, 2.0)]
        result = split_consumption_by_peak(data, entries, lambda _when: None)
        day = result[_REF_DATE_ISO]
        # Falls back to the current schedule rates (7p off-peak, 25p peak).
        assert day.offpeak_cost == pytest.approx(0.07)
        assert day.peak_cost == pytest.approx(0.50)

    def test_split_hours_uses_lookup(self) -> None:
        data = _tou_meter_data_with_schedule()
        hours = [(_REF_DATE.replace(hour=3), 1.0), (_REF_DATE.replace(hour=6), 2.0)]
        result = split_hours_by_peak(data, hours, lambda _when: 0.10)
        day = result[_REF_DATE_ISO]
        assert day.offpeak_cost == pytest.approx(0.10)
        assert day.peak_cost == pytest.approx(0.20)

    def test_cost_consumption_entries_uses_lookup(self) -> None:
        data = _tou_meter_data_with_schedule()
        entries = [_hh(3, 1.0), _hh(6, 2.0)]
        # 3.0 kWh * 0.10 = 0.30, not 1*0.07 + 2*0.25 = 0.57.
        assert cost_consumption_entries(
            data, entries, lambda _when: 0.10
        ) == pytest.approx(0.30)


class TestTariffPatternMatching:
    def test_next_drive_fixed_underscore_code_matches_6am(self) -> None:
        pattern = get_tariff_pattern("E-TOU-NEXT_DRIVE_FIXED_V24-H")
        assert pattern is not None
        assert pattern.product_prefix == "NEXT-DRIVE-FIXED"
        assert pattern.windows[0].end_time == time(6, 0)

    def test_plain_next_drive_still_7am(self) -> None:
        pattern = get_tariff_pattern("E-1R-NEXT-DRIVE-01")
        assert pattern is not None
        assert pattern.windows[0].end_time == time(7, 0)

    def test_unknown_code_has_no_pattern(self) -> None:
        assert get_tariff_pattern("E-TOU-MYSTERY-01") is None

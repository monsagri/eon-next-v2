"""Helper functions for tariff rate calculations.

Provides rate lookup and off-peak detection from two data sources:
1. API rate schedule (tariff_rates_schedule with validFrom/validTo)
2. Tariff pattern registry fallback (known windows from tariff_patterns.py)
"""

from __future__ import annotations

import datetime as dt_mod
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, time, timedelta, tzinfo
from typing import Any

from homeassistant.util import dt as dt_util

# A caller-supplied historic-rate source (GBP/kWh for a UTC instant, or None
# when it has no price for that time).  When one is passed to the costing
# helpers below they prefer it - so the dashboard split and the Energy
# Dashboard cost statistic price from the same true-historic rates - and fall
# back to the current-schedule approximation only where it returns None.
RateLookup = Callable[[datetime], float | None]


def _resolve_rate(
    meter_data: dict[str, Any],
    when_utc: datetime,
    rate_lookup: RateLookup | None,
) -> float | None:
    """Prefer a true-historic rate; fall back to the current-schedule rate."""
    if rate_lookup is not None:
        rate = rate_lookup(when_utc)
        if rate is not None:
            return rate
    return rate_for_timestamp(meter_data, when_utc)

from .tariff_patterns import TariffRateWindow, get_tariff_pattern


@dataclass(slots=True)
class RateInfo:
    """A rate with optional validity window."""

    rate: float  # GBP/kWh
    valid_from: str | None = None
    valid_to: str | None = None
    is_off_peak: bool = False


@dataclass(slots=True)
class PeakSplit:
    """A day's consumption split into peak and off-peak kWh and cost (GBP)."""

    peak_kwh: float
    offpeak_kwh: float
    peak_cost: float
    offpeak_cost: float


# ── Internal helpers ───────────────────────────────────────────


def _parse_dt(value: Any) -> datetime | None:
    """Parse a datetime string, ensuring timezone awareness."""
    if not value or not isinstance(value, str):
        return None
    parsed = dt_util.parse_datetime(value)
    if parsed is not None and parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt_util.UTC)
    return parsed


def _pence_to_pounds(pence: float) -> float:
    return round(pence / 100.0, 4)


def _schedule_has_time_windows(schedule: list[dict[str, Any]]) -> bool:
    return any(_parse_dt(e.get("validFrom")) is not None for e in schedule)


def _find_current_window(
    schedule: list[dict[str, Any]],
    now_utc: datetime,
) -> dict[str, Any] | None:
    for entry in schedule:
        vf = _parse_dt(entry.get("validFrom"))
        vt = _parse_dt(entry.get("validTo"))
        if vf is not None and vt is not None and vf <= now_utc < vt:
            return entry
    return None


def _time_in_tod_window(t: time, start: time, end: time) -> bool:
    """Whether local time *t* falls in ``[start, end)``, allowing midnight wrap."""
    if start <= end:
        return start <= t < end
    return t >= start or t < end


def _schedule_day_profile(
    schedule: list[dict[str, Any]],
) -> list[tuple[time, time, float]]:
    """Collapse the schedule into a recurring local time-of-day rate shape.

    Each schedule window (``validFrom``/``validTo``) is mapped to its local
    time-of-day span; identical spans across different days are collapsed,
    keeping the most recent rate.  This lets a past slot be priced/classified
    by time of day even once the live schedule (which only returns a recent
    window of rates) no longer literally spans that date.  Returns ``[]`` when
    no usable windows exist.
    """
    windows: dict[tuple[time, time], tuple[datetime, float]] = {}
    for entry in schedule:
        vf = _parse_dt(entry.get("validFrom"))
        vt = _parse_dt(entry.get("validTo"))
        if vf is None or vt is None:
            continue
        try:
            value = float(entry["value"])
        except (TypeError, ValueError, KeyError):
            continue
        start_t = dt_util.as_local(vf).time()
        end_t = dt_util.as_local(vt).time()
        if start_t == end_t:
            # Zero-length or full-day window carries no time-of-day shape.
            continue
        key = (start_t, end_t)
        prev = windows.get(key)
        if prev is None or vf > prev[0]:
            windows[key] = (vf, value)
    return [(start, end, rate) for (start, end), (_vf, rate) in windows.items()]


def _profile_rate_pence(
    schedule: list[dict[str, Any]], when_utc: datetime
) -> float | None:
    """Rate (pence) for *when_utc* from the recurring time-of-day profile."""
    profile = _schedule_day_profile(schedule)
    if not profile:
        return None
    local_t = dt_util.as_local(when_utc).time()
    for start_t, end_t, rate in profile:
        if _time_in_tod_window(local_t, start_t, end_t):
            return rate
    return None


def _distinct_rates_pence(schedule: list[dict[str, Any]]) -> list[float]:
    vals: set[float] = set()
    for e in schedule:
        v = e.get("value")
        if v is not None:
            try:
                vals.add(float(v))
            except (TypeError, ValueError):
                pass
    return sorted(vals)


def _all_rates_pence(schedule: list[dict[str, Any]]) -> list[float]:
    """Return every parseable rate value (pence), keeping duplicates."""
    vals: list[float] = []
    for e in schedule:
        v = e.get("value")
        if v is not None:
            try:
                vals.append(float(v))
            except (TypeError, ValueError):
                pass
    return vals


# Rates carry sub-penny precision, so "cheapest tier" is matched with a small
# tolerance rather than exact float equality (which one rounding difference or
# an anomalous slot would break).
_RATE_MATCH_TOLERANCE_PENCE = 0.05

# On genuinely dynamic tariffs (many distinct half-hourly prices, agile-style)
# there is no single off-peak tier, so the cheapest quantile of the day's
# slots is treated as off-peak instead.
_DYNAMIC_TARIFF_MIN_TIERS = 4
_DYNAMIC_OFF_PEAK_QUANTILE = 0.25


def _is_off_peak_rate(
    current_pence: float | None,
    schedule: list[dict[str, Any]],
) -> bool | None:
    """Return whether *current_pence* counts as off-peak within *schedule*.

    For discrete time-of-use tariffs (a handful of price tiers) off-peak is
    the cheapest tier, compared with a small tolerance rather than exact float
    equality.  For genuinely dynamic tariffs (``_DYNAMIC_TARIFF_MIN_TIERS`` or
    more distinct prices) there is no single off-peak tier, so the cheapest
    quantile of the day's slots counts as off-peak.  Returns ``None`` when the
    rate or schedule cannot be evaluated.
    """
    if current_pence is None:
        return None
    values = _all_rates_pence(schedule)
    if not values:
        return None
    distinct = sorted({round(v, 4) for v in values})
    if len(distinct) < _DYNAMIC_TARIFF_MIN_TIERS:
        # Discrete TOU: the cheapest tier is off-peak.
        return current_pence <= distinct[0] + _RATE_MATCH_TOLERANCE_PENCE
    # Dynamic tariff: cheapest quantile of the day's slots.
    ordered = sorted(values)
    idx = min(len(ordered) - 1, int(len(ordered) * _DYNAMIC_OFF_PEAK_QUANTILE))
    return current_pence <= ordered[idx] + _RATE_MATCH_TOLERANCE_PENCE


def _time_in_off_peak_windows(
    local_time: time,
    windows: list[TariffRateWindow],
) -> bool:
    for w in windows:
        if w.name != "off_peak":
            continue
        if w.start_time <= w.end_time:
            if w.start_time <= local_time < w.end_time:
                return True
        else:
            # Wraps midnight
            if local_time >= w.start_time or local_time < w.end_time:
                return True
    return False


def _next_transition_dt(
    now_local: datetime,
    windows: list[TariffRateWindow],
) -> datetime | None:
    """Find the next off-peak boundary transition as a datetime."""
    boundaries: list[time] = []
    for w in windows:
        if w.name == "off_peak":
            boundaries.append(w.start_time)
            boundaries.append(w.end_time)
    if not boundaries:
        return None

    boundaries = sorted(set(boundaries))
    now_t = now_local.time()

    for t in boundaries:
        if t > now_t:
            return now_local.replace(
                hour=t.hour, minute=t.minute, second=0, microsecond=0
            )

    # Wrap to first boundary tomorrow
    tomorrow = now_local.date() + timedelta(days=1)
    return datetime.combine(tomorrow, boundaries[0], tzinfo=now_local.tzinfo)


def _local_day_bounds(
    day: dt_mod.date, tz: tzinfo | None
) -> tuple[datetime, datetime]:
    """Return local midnight bounds for a calendar day."""
    day_start = datetime.combine(day, time.min, tzinfo=tz)
    next_day = day + dt_mod.timedelta(days=1)
    day_end = datetime.combine(next_day, time.min, tzinfo=tz)
    return day_start, day_end


# ── Public API ─────────────────────────────────────────────────


def get_previous_rate(meter_data: dict[str, Any]) -> RateInfo | None:
    """Get the most recent rate that differs from the current rate.

    Returns the current rate for flat-rate tariffs, None when no data.
    """
    unit_rate = meter_data.get("tariff_unit_rate")
    if unit_rate is None:
        return None

    is_tou = meter_data.get("tariff_is_tou", False)
    if not is_tou:
        return RateInfo(rate=float(unit_rate))

    schedule = meter_data.get("tariff_rates_schedule") or []
    tariff_code = meter_data.get("tariff_code")
    now_utc = dt_util.utcnow()

    # Strategy 1: API schedule with time windows
    if schedule and _schedule_has_time_windows(schedule):
        current = _find_current_window(schedule, now_utc)
        if current is not None:
            try:
                current_pence = float(current["value"])
            except (TypeError, ValueError, KeyError):
                current_pence = None
            if current_pence is not None:
                candidates = []
                for e in schedule:
                    vt = _parse_dt(e.get("validTo"))
                    if vt is None or vt > now_utc:
                        continue
                    try:
                        val = float(e["value"])
                    except (TypeError, ValueError, KeyError):
                        continue
                    if val != current_pence:
                        candidates.append((vt, e))
                if candidates:
                    candidates.sort(key=lambda x: x[0], reverse=True)
                    prev = candidates[0][1]
                    try:
                        prev_val = float(prev["value"])
                    except (TypeError, ValueError, KeyError):
                        prev_val = None
                    if prev_val is not None:
                        return RateInfo(
                            rate=_pence_to_pounds(prev_val),
                            valid_from=prev.get("validFrom"),
                            valid_to=prev.get("validTo"),
                            is_off_peak=bool(_is_off_peak_rate(prev_val, schedule)),
                        )

    # Strategy 2: Pattern fallback with schedule rate values
    if schedule:
        distinct = _distinct_rates_pence(schedule)
        if len(distinct) >= 2:
            pattern = get_tariff_pattern(tariff_code)
            if pattern and pattern.windows:
                now_local = dt_util.now().time()
                in_off_peak = _time_in_off_peak_windows(
                    now_local, pattern.windows
                )
                # Currently off-peak -> previous was peak (highest rate)
                # Currently peak -> previous was off-peak (lowest rate)
                if in_off_peak:
                    return RateInfo(
                        rate=_pence_to_pounds(distinct[-1]),
                        is_off_peak=False,
                    )
                return RateInfo(
                    rate=_pence_to_pounds(distinct[0]),
                    is_off_peak=True,
                )

    return RateInfo(rate=float(unit_rate))


def get_next_rate(meter_data: dict[str, Any]) -> RateInfo | None:
    """Get the next upcoming rate that differs from the current rate.

    Returns the current rate for flat-rate tariffs, None when no data.
    """
    unit_rate = meter_data.get("tariff_unit_rate")
    if unit_rate is None:
        return None

    is_tou = meter_data.get("tariff_is_tou", False)
    if not is_tou:
        return RateInfo(rate=float(unit_rate))

    schedule = meter_data.get("tariff_rates_schedule") or []
    tariff_code = meter_data.get("tariff_code")
    now_utc = dt_util.utcnow()

    # Strategy 1: API schedule with time windows
    if schedule and _schedule_has_time_windows(schedule):
        current = _find_current_window(schedule, now_utc)
        if current is not None:
            try:
                current_pence = float(current["value"])
            except (TypeError, ValueError, KeyError):
                current_pence = None
            if current_pence is not None:
                candidates = []
                for e in schedule:
                    vf = _parse_dt(e.get("validFrom"))
                    if vf is None or vf <= now_utc:
                        continue
                    try:
                        val = float(e["value"])
                    except (TypeError, ValueError, KeyError):
                        continue
                    if val != current_pence:
                        candidates.append((vf, e))
                if candidates:
                    candidates.sort(key=lambda x: x[0])
                    nxt = candidates[0][1]
                    try:
                        nxt_val = float(nxt["value"])
                    except (TypeError, ValueError, KeyError):
                        nxt_val = None
                    if nxt_val is not None:
                        return RateInfo(
                            rate=_pence_to_pounds(nxt_val),
                            valid_from=nxt.get("validFrom"),
                            valid_to=nxt.get("validTo"),
                            is_off_peak=bool(_is_off_peak_rate(nxt_val, schedule)),
                        )

    # Strategy 2: Pattern fallback
    if schedule:
        distinct = _distinct_rates_pence(schedule)
        if len(distinct) >= 2:
            pattern = get_tariff_pattern(tariff_code)
            if pattern and pattern.windows:
                now_local = dt_util.now().time()
                in_off_peak = _time_in_off_peak_windows(
                    now_local, pattern.windows
                )
                if in_off_peak:
                    return RateInfo(
                        rate=_pence_to_pounds(distinct[-1]),
                        is_off_peak=False,
                    )
                return RateInfo(
                    rate=_pence_to_pounds(distinct[0]),
                    is_off_peak=True,
                )

    return RateInfo(rate=float(unit_rate))


def get_current_rate(meter_data: dict[str, Any]) -> RateInfo | None:
    """Get the unit rate (GBP/kWh) applicable right now.

    For flat tariffs this is the single rate.  For time-of-use tariffs it
    resolves the current half-hour window (via the API schedule, falling back
    to the tariff pattern) rather than the schedule mean - the mean is only
    used as a last resort when no window can be resolved.  Returns ``None``
    when no rate data is available.
    """
    unit_rate = meter_data.get("tariff_unit_rate")
    if unit_rate is None:
        return None

    is_tou = meter_data.get("tariff_is_tou", False)
    if not is_tou:
        return RateInfo(rate=float(unit_rate))

    schedule = meter_data.get("tariff_rates_schedule") or []
    tariff_code = meter_data.get("tariff_code")
    now_utc = dt_util.utcnow()

    # Strategy 1: API schedule with time windows.
    if schedule and _schedule_has_time_windows(schedule):
        current = _find_current_window(schedule, now_utc)
        if current is not None:
            try:
                cur_pence = float(current["value"])
            except (TypeError, ValueError, KeyError):
                cur_pence = None
            if cur_pence is not None:
                return RateInfo(
                    rate=_pence_to_pounds(cur_pence),
                    valid_from=current.get("validFrom"),
                    valid_to=current.get("validTo"),
                    is_off_peak=bool(_is_off_peak_rate(cur_pence, schedule)),
                )

    # Strategy 2: pattern fallback with schedule rate values.
    if schedule:
        distinct = _distinct_rates_pence(schedule)
        if len(distinct) >= 2:
            pattern = get_tariff_pattern(tariff_code)
            if pattern and pattern.windows:
                in_off_peak = _time_in_off_peak_windows(
                    dt_util.now().time(), pattern.windows
                )
                if in_off_peak:
                    return RateInfo(
                        rate=_pence_to_pounds(distinct[0]), is_off_peak=True
                    )
                return RateInfo(
                    rate=_pence_to_pounds(distinct[-1]), is_off_peak=False
                )

    # Last resort: the schedule mean.
    return RateInfo(rate=float(unit_rate))


def rate_for_timestamp(
    meter_data: dict[str, Any], when_utc: datetime
) -> float | None:
    """Return the unit rate (GBP/kWh) applicable at *when_utc*.

    Same resolution order as :func:`get_current_rate` but for an arbitrary
    (historical) instant - used to price past consumption per half-hour
    window.  Returns ``None`` only when no rate data exists at all.
    """
    unit_rate = meter_data.get("tariff_unit_rate")
    if unit_rate is None:
        return None

    is_tou = meter_data.get("tariff_is_tou", False)
    if not is_tou:
        return float(unit_rate)

    schedule = meter_data.get("tariff_rates_schedule") or []
    tariff_code = meter_data.get("tariff_code")

    # Strategy 1: a schedule window that actually covers this instant.
    if schedule and _schedule_has_time_windows(schedule):
        window = _find_current_window(schedule, when_utc)
        if window is not None:
            try:
                return _pence_to_pounds(float(window["value"]))
            except (TypeError, ValueError, KeyError):
                pass

    # Strategy 2: a recurring time-of-day profile from the schedule.  The live
    # schedule only returns a recent window of rates, so once a day has rolled
    # into the past no window covers it - but its repeating daily shape still
    # prices it correctly.
    if schedule:
        profile_rate = _profile_rate_pence(schedule, when_utc)
        if profile_rate is not None:
            return _pence_to_pounds(profile_rate)

    # Strategy 3: pattern by time-of-day (for tariffs with a known structure).
    if schedule:
        distinct = _distinct_rates_pence(schedule)
        if len(distinct) >= 2:
            pattern = get_tariff_pattern(tariff_code)
            if pattern and pattern.windows:
                local_time = dt_util.as_local(when_utc).time()
                if _time_in_off_peak_windows(local_time, pattern.windows):
                    return _pence_to_pounds(distinct[0])
                return _pence_to_pounds(distinct[-1])

    # Last resort: the schedule mean.
    return float(unit_rate)


def off_peak_for_timestamp(
    meter_data: dict[str, Any], when_utc: datetime
) -> bool | None:
    """Return whether *when_utc* falls in an off-peak period.

    Mirrors :func:`rate_for_timestamp`'s resolution order (schedule window,
    then tariff pattern) so a slot's cost and its peak/off-peak label always
    agree.  Returns ``None`` for flat-rate tariffs or when it cannot be
    classified - callers treat ``None`` as "no split available".
    """
    if not meter_data.get("tariff_is_tou", False):
        return None

    schedule = meter_data.get("tariff_rates_schedule") or []
    tariff_code = meter_data.get("tariff_code")

    # Strategy 1: a schedule window that actually covers this instant.
    if schedule and _schedule_has_time_windows(schedule):
        window = _find_current_window(schedule, when_utc)
        if window is not None:
            try:
                val: float | None = float(window["value"])
            except (TypeError, ValueError, KeyError):
                val = None
            result = _is_off_peak_rate(val, schedule)
            if result is not None:
                return result

    # Strategy 2: a recurring time-of-day profile from the schedule, so a past
    # day still classifies once the live schedule has rolled past it.
    if schedule:
        profile_rate = _profile_rate_pence(schedule, when_utc)
        if profile_rate is not None:
            result = _is_off_peak_rate(profile_rate, schedule)
            if result is not None:
                return result

    # Strategy 3: pattern by time-of-day (for tariffs with a known structure).
    if schedule:
        distinct = _distinct_rates_pence(schedule)
        if len(distinct) >= 2:
            pattern = get_tariff_pattern(tariff_code)
            if pattern and pattern.windows:
                local_time = dt_util.as_local(when_utc).time()
                return _time_in_off_peak_windows(local_time, pattern.windows)

    return None


# Consumption entries coarser than this are daily/hourly buckets, not genuine
# half-hourly slots, so they cannot be split by time-of-use window.
_MAX_SPLITTABLE_INTERVAL = timedelta(minutes=31)


def split_consumption_by_peak(
    meter_data: dict[str, Any],
    entries: list[dict[str, Any]],
    rate_lookup: RateLookup | None = None,
) -> dict[str, PeakSplit] | None:
    """Split half-hourly consumption into per-day peak/off-peak kWh and cost.

    Groups ``entries`` (``interval_start`` + ``consumption`` kWh) by local
    calendar day and, within each day, apportions usage and cost between peak
    and off-peak.  Each slot is priced via ``rate_lookup`` (the true historic
    rate) when supplied, falling back to the current tariff windows otherwise;
    off-peak classification always uses the time-of-day windows.  Entries
    coarser than half-hourly (daily/hourly buckets, detected via
    ``interval_end``) are skipped so they are never mislabelled as a single
    off-peak slot.

    Returns ``{ISO-date: PeakSplit}`` for time-of-use tariffs, or ``None`` for
    flat-rate tariffs / when nothing could be split.
    """
    if not meter_data.get("tariff_is_tou", False):
        return None

    totals: dict[str, list[float]] = {}
    for entry in entries:
        interval_start = entry.get("interval_start")
        consumption = entry.get("consumption")
        if interval_start is None or consumption is None:
            continue
        when = _parse_dt(str(interval_start))
        if when is None:
            continue
        interval_end = _parse_dt(str(entry.get("interval_end") or ""))
        if interval_end is not None and (
            interval_end - when
        ) > _MAX_SPLITTABLE_INTERVAL:
            continue
        try:
            kwh = float(consumption)
        except (TypeError, ValueError):
            continue
        when_utc = dt_util.as_utc(when)
        rate = _resolve_rate(meter_data, when_utc, rate_lookup)
        off_peak = off_peak_for_timestamp(meter_data, when_utc)
        if rate is None or off_peak is None:
            continue
        day = dt_util.as_local(when_utc).date().isoformat()
        # [peak_kwh, offpeak_kwh, peak_cost, offpeak_cost]
        acc = totals.setdefault(day, [0.0, 0.0, 0.0, 0.0])
        cost = kwh * rate
        if off_peak:
            acc[1] += kwh
            acc[3] += cost
        else:
            acc[0] += kwh
            acc[2] += cost

    if not totals:
        return None

    return {
        day: PeakSplit(
            peak_kwh=round(acc[0], 3),
            offpeak_kwh=round(acc[1], 3),
            peak_cost=round(acc[2], 4),
            offpeak_cost=round(acc[3], 4),
        )
        for day, acc in totals.items()
    }


def split_hours_by_peak(
    meter_data: dict[str, Any],
    hours: list[tuple[datetime, float]],
    rate_lookup: RateLookup | None = None,
) -> dict[str, PeakSplit] | None:
    """Split hourly ``(hour_start_utc, kWh)`` rows into per-day peak/off-peak.

    The hourly counterpart of :func:`split_consumption_by_peak`, for stored
    statistics rather than the live half-hourly buffer.  A day needs more than
    one hour to be split, so a lone daily-bucket row (older history imported at
    daily granularity) is left alone instead of being mislabelled as a single
    off-peak hour.

    Hourly resolution is exact when the tariff's off-peak boundary lands on the
    hour (e.g. 00:00-06:00); for a tariff that switches on a half-hour the
    boundary hour is assigned whole - a small approximation, flagged to users.

    Returns ``{ISO-date: PeakSplit}`` for time-of-use tariffs, or ``None``.
    """
    if not meter_data.get("tariff_is_tou", False):
        return None

    by_day: dict[str, list[tuple[datetime, float]]] = {}
    for start_utc, kwh in hours:
        day = dt_util.as_local(start_utc).date().isoformat()
        by_day.setdefault(day, []).append((start_utc, kwh))

    totals: dict[str, PeakSplit] = {}
    for day, day_hours in by_day.items():
        if len(day_hours) <= 1:
            # A single row is a daily bucket, not genuine hourly data.
            continue
        acc = [0.0, 0.0, 0.0, 0.0]  # peak_kwh, offpeak_kwh, peak_cost, offpeak_cost
        priced_any = False
        for start_utc, kwh in day_hours:
            rate = _resolve_rate(meter_data, start_utc, rate_lookup)
            off_peak = off_peak_for_timestamp(meter_data, start_utc)
            if rate is None or off_peak is None:
                continue
            cost = kwh * rate
            if off_peak:
                acc[1] += kwh
                acc[3] += cost
            else:
                acc[0] += kwh
                acc[2] += cost
            priced_any = True
        if priced_any:
            totals[day] = PeakSplit(
                peak_kwh=round(acc[0], 3),
                offpeak_kwh=round(acc[1], 3),
                peak_cost=round(acc[2], 4),
                offpeak_cost=round(acc[3], 4),
            )
    return totals or None


def cost_consumption_entries(
    meter_data: dict[str, Any],
    entries: list[dict[str, Any]],
    rate_lookup: RateLookup | None = None,
) -> float | None:
    """Cost half-hourly consumption entries per applicable rate.

    Each entry (``interval_start`` + ``consumption`` kWh) is priced via
    ``rate_lookup`` (the true historic rate) when supplied, falling back to the
    rate in effect at its own interval from the current schedule - correct for
    time-of-use tariffs where a flat/average rate materially misprices
    overnight-heavy usage.  Returns the total energy cost in GBP (excluding
    standing charge), or ``None`` when nothing could be priced.
    """
    total = 0.0
    priced_any = False
    for entry in entries:
        interval_start = entry.get("interval_start")
        consumption = entry.get("consumption")
        if interval_start is None or consumption is None:
            continue
        when = _parse_dt(str(interval_start))
        if when is None:
            continue
        try:
            kwh = float(consumption)
        except (TypeError, ValueError):
            continue
        rate = _resolve_rate(meter_data, dt_util.as_utc(when), rate_lookup)
        if rate is None:
            continue
        total += kwh * rate
        priced_any = True

    return round(total, 4) if priced_any else None


def is_off_peak(meter_data: dict[str, Any]) -> bool | None:
    """Determine whether the current time falls in an off-peak period.

    Returns True/False for ToU tariffs, None when flat-rate or unknown.
    """
    is_tou = meter_data.get("tariff_is_tou", False)
    if not is_tou:
        return None

    schedule = meter_data.get("tariff_rates_schedule") or []
    tariff_code = meter_data.get("tariff_code")

    # API schedule with time windows
    if schedule and _schedule_has_time_windows(schedule):
        now_utc = dt_util.utcnow()
        current = _find_current_window(schedule, now_utc)
        if current is not None:
            try:
                cur_val = float(current["value"])
            except (TypeError, ValueError, KeyError):
                cur_val = None
            return _is_off_peak_rate(cur_val, schedule)

    # Pattern registry fallback
    pattern = get_tariff_pattern(tariff_code)
    if pattern and pattern.windows:
        now_local = dt_util.now().time()
        return _time_in_off_peak_windows(now_local, pattern.windows)

    return None


def get_off_peak_metadata(
    meter_data: dict[str, Any],
) -> dict[str, Any]:
    """Return off-peak metadata: current_rate_name and next_transition."""
    result: dict[str, Any] = {}

    is_tou = meter_data.get("tariff_is_tou", False)
    if not is_tou:
        return result

    schedule = meter_data.get("tariff_rates_schedule") or []
    tariff_code = meter_data.get("tariff_code")

    # API schedule with time windows
    if schedule and _schedule_has_time_windows(schedule):
        now_utc = dt_util.utcnow()
        current = _find_current_window(schedule, now_utc)
        if current is not None:
            try:
                cur_val = float(current["value"])
            except (TypeError, ValueError, KeyError):
                cur_val = None
            is_off = bool(_is_off_peak_rate(cur_val, schedule))
            result["current_rate_name"] = "off_peak" if is_off else "peak"
            result["next_transition"] = current.get("validTo")
            return result
        # No window covers "now" (stale/gapped schedule) - fall through to the
        # pattern registry, matching is_off_peak/get_current_rate so the
        # boundary-refresh mixin still gets a next_transition to schedule on.

    # Pattern registry fallback
    pattern = get_tariff_pattern(tariff_code)
    if pattern and pattern.windows:
        now_local = dt_util.now()
        in_off_peak = _time_in_off_peak_windows(now_local.time(), pattern.windows)
        result["current_rate_name"] = "off_peak" if in_off_peak else "peak"

        next_dt = _next_transition_dt(now_local, pattern.windows)
        if next_dt is not None:
            result["next_transition"] = next_dt.isoformat()

    return result


def build_day_rates(meter_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Build today's rate schedule.

    Returns a list of ``{start, end, rate, is_off_peak}`` dicts with
    rates in GBP/kWh.  Returns an empty list when no data is available.
    """
    schedule = meter_data.get("tariff_rates_schedule") or []
    is_tou = meter_data.get("tariff_is_tou", False)
    unit_rate = meter_data.get("tariff_unit_rate")
    tariff_code = meter_data.get("tariff_code")

    if unit_rate is None:
        return []

    now = dt_util.now()
    today = now.date()

    # Flat rate: single window
    if not is_tou:
        day_start, day_end = _local_day_bounds(today, now.tzinfo)
        return [
            {
                "start": day_start.isoformat(),
                "end": day_end.isoformat(),
                "rate": float(unit_rate),
                "is_off_peak": False,
            }
        ]

    # API schedule with time windows - filter to today
    if schedule and _schedule_has_time_windows(schedule):
        day_start, day_end = _local_day_bounds(today, now.tzinfo)
        day_start_utc = dt_util.as_utc(day_start)
        day_end_utc = dt_util.as_utc(day_end)

        rates: list[dict[str, Any]] = []
        for entry in schedule:
            vf = _parse_dt(entry.get("validFrom"))
            vt = _parse_dt(entry.get("validTo"))
            if vf is None or vt is None:
                continue
            if vt <= day_start_utc or vf >= day_end_utc:
                continue
            try:
                val = float(entry["value"])
            except (TypeError, ValueError, KeyError):
                continue
            start_local = dt_util.as_local(max(vf, day_start_utc))
            end_local = dt_util.as_local(min(vt, day_end_utc))
            rates.append(
                {
                    "start": start_local.isoformat(),
                    "end": end_local.isoformat(),
                    "rate": _pence_to_pounds(val),
                    "is_off_peak": bool(_is_off_peak_rate(val, schedule)),
                }
            )
        rates.sort(key=lambda r: r["start"])
        if rates:
            return rates

    # Pattern fallback - construct windows from the known tariff structure.
    # The pattern alone fixes the peak/off-peak *window times*, so we can draw
    # them even before the half-hourly schedule arrives (e.g. just after a
    # restart, when E.ON's first agreements response omits the inline rates).
    # When we have two distinct schedule rates we use them; otherwise we show
    # the window times with the mean unit rate as a placeholder for both tiers
    # until the real per-tier rates land.  Consumers that surface per-tier
    # prices ignore an equal split, so no misleading rate is shown.
    pattern = get_tariff_pattern(tariff_code)
    if pattern and pattern.windows:
        distinct = _distinct_rates_pence(schedule) if schedule else []
        if len(distinct) >= 2:
            off_peak_rate = _pence_to_pounds(distinct[0])
            peak_rate = _pence_to_pounds(distinct[-1])
        else:
            off_peak_rate = peak_rate = float(unit_rate)
        return _build_pattern_day_windows(
            today, now.tzinfo, pattern.windows, off_peak_rate, peak_rate
        )

    return []


def _build_pattern_day_windows(
    today: dt_mod.date,
    tz: tzinfo | None,
    windows: list[TariffRateWindow],
    off_peak_rate: float,
    peak_rate: float,
) -> list[dict[str, Any]]:
    """Construct a full day of rate windows from a tariff pattern."""
    day_start, day_end = _local_day_bounds(today, tz)

    # Collect off-peak intervals as datetime ranges within today
    dt_intervals: list[tuple[datetime, datetime]] = []
    for w in windows:
        if w.name != "off_peak":
            continue
        if w.start_time <= w.end_time:
            dt_intervals.append(
                (
                    datetime.combine(today, w.start_time, tzinfo=tz),
                    datetime.combine(today, w.end_time, tzinfo=tz),
                )
            )
        else:
            # Wraps midnight
            dt_intervals.append(
                (datetime.combine(today, w.start_time, tzinfo=tz), day_end)
            )
            dt_intervals.append(
                (day_start, datetime.combine(today, w.end_time, tzinfo=tz))
            )

    dt_intervals.sort(key=lambda x: x[0])

    # Fill the day with off-peak and peak windows
    result: list[dict[str, Any]] = []
    cursor = day_start
    for start, end in dt_intervals:
        if start > cursor:
            result.append(
                {
                    "start": cursor.isoformat(),
                    "end": start.isoformat(),
                    "rate": peak_rate,
                    "is_off_peak": False,
                }
            )
        actual_start = max(cursor, start)
        if end > actual_start:
            result.append(
                {
                    "start": actual_start.isoformat(),
                    "end": end.isoformat(),
                    "rate": off_peak_rate,
                    "is_off_peak": True,
                }
            )
            cursor = end

    if cursor < day_end:
        result.append(
            {
                "start": cursor.isoformat(),
                "end": day_end.isoformat(),
                "rate": peak_rate,
                "is_off_peak": False,
            }
        )

    return result

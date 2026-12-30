/**
 * Data helpers for the redesigned dashboard.
 *
 * Two data paths feed the pages (see the design handoff):
 *  - the WebSocket API (`dashboard_summary`, `consumption_history`, …) for the
 *    core numbers, exposed as typed API functions elsewhere; and
 *  - HA entity states/attributes (Path B) for the richer tariff detail the WS
 *    API does not carry (previous/next rates, off-peak windows, today's rate
 *    shape, account balance).
 *
 * The WS API exposes *current* rates only - there is no historical rate series
 * - so multi-day cost bars are `historical kWh × today's rates` (an
 * approximation). Callers surface a footnote where that matters.
 */

import type { BackfillStatusResponse, ConsumptionHistoryEntry } from '../api'
import type { DashboardSummary, HassEntity, HomeAssistant, MeterSummary } from '../types'

/** Backfill progress weighted by days across all meters (not meter count). */
export interface BackfillProgress {
  doneDays: number
  totalDays: number
  /** Day-weighted percent (0-100), or null when it can't be determined. */
  pct: number | null
}

/**
 * Backfill progress as `sum(days_completed) / sum(days_completed + days_remaining)`
 * across every meter, so two meters at 12/40 and 10/40 days read as 22/80 = 28%
 * rather than "0 of 2 meters complete". Falls back to the meter-count ratio, then
 * null, when per-meter day counts are unavailable.
 *
 * A finished meter counts as fully done even though `days_completed` stops a day
 * or two short of the lookback: the backfill never fetches today (the live path
 * owns it), and some meters have less history than the lookback, so those days
 * are not a gap. Without this a completed backfill would read e.g. 78/80.
 */
export function backfillProgress(
  status: BackfillStatusResponse | null | undefined
): BackfillProgress {
  let doneDays = 0
  let totalDays = 0
  for (const m of status?.meters ?? []) {
    const meterTotal = Math.max(0, (m.days_completed ?? 0) + (m.days_remaining ?? 0))
    doneDays += m.done ? meterTotal : Math.max(0, m.days_completed ?? 0)
    totalDays += meterTotal
  }
  let pct: number | null = null
  if (totalDays > 0) {
    pct = Math.round((doneDays / totalDays) * 100)
  } else if (status && status.total_meters > 0) {
    pct = Math.round((status.completed_meters / status.total_meters) * 100)
  }
  return { doneDays, totalDays, pct }
}

export type FuelKind = 'electricity' | 'gas'

/** A single stacked bar: energy-used segment sits on top of the fixed standing charge. */
export interface StackedBar {
  usagePct: number
  standPct: number
  label: string
  /** Absolute pound values, for tooltips / accessibility. */
  usageCost: number
  standCost: number
  /** No reading received for this day yet - rendered as a shaded placeholder. */
  missing?: boolean
  /**
   * Time-of-use split: when set, the usage segment is drawn as off-peak
   * (bottom) + peak (top) instead of a single block. Present only for TOU
   * tariffs on days with half-hourly data; absent days render a single bar.
   */
  splitAvailable?: boolean
  offpeakPct?: number
  peakPct?: number
  offpeakCost?: number
  peakCost?: number
  /**
   * Monthly bars only: usage on days with no time-of-use split (older days with
   * a daily total only), priced at the flat rate. Drawn as a third, plainly
   * coloured segment between peak and off-peak so a month that mixes split and
   * unsplit days still totals correctly. Zero/absent when every day split.
   */
  plainPct?: number
  plainCost?: number
}

/** Rate window read from a `*_unit_rate` sensor's attributes. */
export interface RateWindow {
  rate: number | null
  validFrom: string | null
  validTo: string | null
}

// --- Meter selection --------------------------------------------------------

export function findMeter(
  summary: DashboardSummary | null,
  kind: FuelKind
): MeterSummary | null {
  if (!summary) return null
  return summary.meters.find((m) => normaliseType(m.type) === kind) ?? null
}

export function normaliseType(type: string | null): FuelKind {
  return type === 'gas' ? 'gas' : 'electricity'
}

/** Per-fuel presentation: label, icon, tile class and chart colours. */
export interface FuelDescriptor {
  label: string
  icon: string
  tileClass: string
  usageColor: string
  standColor: string
}

export const FUEL: Record<FuelKind, FuelDescriptor> = {
  electricity: {
    label: 'Electricity',
    icon: 'mdi:lightning-bolt',
    tileClass: 'tile--elec',
    usageColor: 'var(--eon-elec)',
    standColor: 'var(--eon-elec-standing)'
  },
  gas: {
    label: 'Gas',
    icon: 'mdi:fire',
    tileClass: 'tile--gas',
    usageColor: 'var(--eon-gas)',
    standColor: 'var(--eon-gas-standing)'
  }
}

// --- HA entity-state lookups (Path B) ---------------------------------------

/** Slugify a serial/name the way HA derives entity object-ids from names. */
function slug(value: string): string {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '_')
    .replace(/^_+|_+$/g, '')
}

/**
 * Per-`states`-object cache. HA replaces the whole `states` map on every state
 * tick, and pages re-render on every tick, so an entity lookup that falls
 * through to scanning every entity (the common flat-rate case, where the direct
 * id misses) would otherwise re-scan hundreds-to-thousands of entities several
 * times per render. Keying on the map's identity makes repeated lookups within
 * a tick O(1) while staying fresh across ticks.
 */
const lookupCache = new WeakMap<object, Map<string, HassEntity | null>>()

function cachedLookup(
  states: HomeAssistant['states'],
  key: string,
  compute: () => HassEntity | null
): HassEntity | null {
  let byKey = lookupCache.get(states)
  if (!byKey) {
    byKey = new Map()
    lookupCache.set(states, byKey)
  }
  if (byKey.has(key)) return byKey.get(key) ?? null
  const result = compute()
  byKey.set(key, result)
  return result
}

/**
 * Find an entity for a meter by its `<serial> <name>`-derived object-id.
 *
 * Entity ids are `sensor.<slug(serial)>_<suffix>` (single underscores), while
 * the integration's *unique_ids* use a `<serial>__<suffix>` form - so we match
 * against the state map rather than assuming an exact id.
 */
export function findMeterEntity(
  hass: HomeAssistant | undefined,
  domain: string,
  serial: string | null,
  suffix: string
): HassEntity | null {
  if (!hass?.states || !serial) return null
  const states = hass.states
  return cachedLookup(states, `${domain}|${serial}|${suffix}`, () => {
    const wanted = `${domain}.${slug(serial)}_${suffix}`
    const direct = states[wanted]
    if (direct) return direct

    const serialSlug = slug(serial)
    const suffixSlug = `_${suffix}`
    for (const [entityId, state] of Object.entries(states)) {
      if (!entityId.startsWith(`${domain}.`)) continue
      if (entityId.includes(serialSlug) && entityId.endsWith(suffixSlug)) {
        return state
      }
    }
    return null
  })
}

/** Account balance in pounds (positive = in credit). */
export function findAccountBalance(hass: HomeAssistant | undefined): number | null {
  if (!hass?.states) return null
  const entity = cachedLookup(hass.states, 'account_balance', () => {
    for (const [entityId, state] of Object.entries(hass.states)) {
      if (entityId.startsWith('sensor.') && entityId.endsWith('_account_balance')) {
        return state
      }
    }
    return null
  })
  return numericState(entity)
}

function numericState(entity: HassEntity | null): number | null {
  if (!entity) return null
  const n = Number(entity.state)
  return Number.isFinite(n) ? n : null
}

/** Read a `*_unit_rate` sensor into a rate window. */
export function readRateWindow(
  hass: HomeAssistant | undefined,
  serial: string | null,
  suffix: 'current_unit_rate' | 'previous_unit_rate' | 'next_unit_rate'
): RateWindow {
  const entity = findMeterEntity(hass, 'sensor', serial, suffix)
  return {
    rate: numericState(entity),
    validFrom: attrString(entity, 'valid_from'),
    validTo: attrString(entity, 'valid_to')
  }
}

/** Read a string attribute off an entity, treating empty strings as absent. */
export function attrString(entity: HassEntity | null, key: string): string | null {
  const v = entity?.attributes?.[key]
  return typeof v === 'string' && v !== '' ? v : null
}

/** Half-hour rate window for the today's-rate strip. */
export interface DayRate {
  start: string
  end: string
  rate: number
  isOffPeak: boolean
}

/** Read today's rate schedule from the `*_current_day_rates` event entity. */
export function readDayRates(
  hass: HomeAssistant | undefined,
  serial: string | null
): DayRate[] {
  const entity = findMeterEntity(hass, 'event', serial, 'current_day_rates')
  const raw = entity?.attributes?.rates
  if (!Array.isArray(raw)) return []
  const out: DayRate[] = []
  for (const item of raw) {
    if (!item || typeof item !== 'object') continue
    const r = item as Record<string, unknown>
    const rate = Number(r.rate)
    if (!Number.isFinite(rate)) continue
    out.push({
      start: typeof r.start === 'string' ? r.start : '',
      end: typeof r.end === 'string' ? r.end : '',
      rate,
      isOffPeak: r.is_off_peak === true
    })
  }
  return out
}

/**
 * Derive a single peak and off-peak unit rate (£/kWh) from today's rate windows.
 * Off-peak is the cheapest off-peak window, peak the dearest peak window, so a
 * two-tier tariff resolves to its two rates and a multi-tier one to its extremes.
 */
export function splitDayRates(rates: DayRate[]): {
  peak: number | null
  offPeak: number | null
} {
  let peak: number | null = null
  let offPeak: number | null = null
  for (const w of rates) {
    if (!Number.isFinite(w.rate)) continue
    if (w.isOffPeak) {
      offPeak = offPeak === null ? w.rate : Math.min(offPeak, w.rate)
    } else {
      peak = peak === null ? w.rate : Math.max(peak, w.rate)
    }
  }
  return { peak, offPeak }
}

/** Today's schedule summarised as off-peak and peak time ranges (local time). */
export interface RateWindowsSummary {
  offPeak: string[]
  peak: string[]
}

/**
 * Collapse today's rate windows into off-peak and peak time ranges, merging
 * adjacent windows of the same kind. Times are local `HH:MM`; a window ending
 * at midnight shows as `24:00`. Empty arrays when there are no rates.
 */
export function summariseRateWindows(rates: DayRate[]): RateWindowsSummary {
  const merged: { offPeak: boolean; start: string; end: string }[] = []
  for (const w of rates) {
    const last = merged[merged.length - 1]
    if (last && last.offPeak === w.isOffPeak) {
      last.end = w.end
    } else {
      merged.push({ offPeak: w.isOffPeak, start: w.start, end: w.end })
    }
  }

  const fmt = (iso: string, isEnd: boolean): string => {
    const d = new Date(iso)
    if (isNaN(d.getTime())) return ''
    const h = d.getHours()
    const m = d.getMinutes()
    if (isEnd && h === 0 && m === 0) return '24:00'
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}`
  }

  const out: RateWindowsSummary = { offPeak: [], peak: [] }
  for (const w of merged) {
    const range = `${fmt(w.start, false)}–${fmt(w.end, true)}`
    ;(w.offPeak ? out.offPeak : out.peak).push(range)
  }
  return out
}

/** Whether a meter is on a time-of-use tariff (has an off-peak binary sensor). */
export function isTimeOfUse(
  hass: HomeAssistant | undefined,
  serial: string | null
): boolean {
  const entity = findMeterEntity(hass, 'binary_sensor', serial, 'off_peak')
  return entity != null && entity.state !== 'unavailable' && entity.state !== 'unknown'
}

// --- Formatting -------------------------------------------------------------

/** `£11.52` - money is already in pounds. */
export function formatPounds(value: number | null | undefined, dp = 2): string {
  if (value == null || !Number.isFinite(value)) return '-'
  return `£${value.toFixed(dp)}`
}

/** `21.17p` - a GBP/kWh rate shown in pence. */
export function formatPence(rate: number | null | undefined, dp = 2): string {
  if (rate == null || !Number.isFinite(rate)) return '-'
  return `${(rate * 100).toFixed(dp)}p`
}

/** `£0.2117` - a GBP/kWh rate shown to full precision. */
export function formatRatePounds(rate: number | null | undefined): string {
  if (rate == null || !Number.isFinite(rate)) return '-'
  return `£${rate.toFixed(4)}`
}

/** Human date like `6 Jul`. */
export function formatShortDate(value: string | null | undefined, locale = 'en'): string {
  if (!value) return '-'
  const d = new Date(value.length <= 10 ? `${value}T00:00:00` : value)
  if (isNaN(d.getTime())) return value
  return d.toLocaleDateString(locale, { day: 'numeric', month: 'short' })
}

/** Relative "updated" label, e.g. `just now`, `2 hrs ago`. */
export function formatRelative(from: Date | null): string {
  if (!from) return '-'
  const secs = Math.max(0, Math.round((Date.now() - from.getTime()) / 1000))
  if (secs < 45) return 'just now'
  const mins = Math.round(secs / 60)
  if (mins < 60) return `${mins} min${mins === 1 ? '' : 's'} ago`
  const hrs = Math.round(mins / 60)
  if (hrs < 24) return `${hrs} hr${hrs === 1 ? '' : 's'} ago`
  const days = Math.round(hrs / 24)
  return `${days} day${days === 1 ? '' : 's'} ago`
}

// --- Stacked-bar computation ------------------------------------------------

/**
 * Turn daily consumption entries into normalised stacked bars.
 *
 * For each day: `usageCost = kWh × rate`, `standCost = standingPerDay`,
 * `total = usageCost + standCost`; each segment's height is its share of the
 * max total in the visible series. Bars are labelled sparsely for long ranges.
 */
export function toStackedBars(
  entries: ConsumptionHistoryEntry[],
  rate: number | null | undefined,
  standingPerDay: number | null | undefined,
  totalDays: number,
  locale = 'en'
): StackedBar[] {
  const r = rate ?? 0
  const stand = standingPerDay ?? 0

  const computed = entries.map((e) => {
    // Prefer the backend's time-of-use split (actual per-slot cost) over the
    // flat-rate approximation when it is available for this day.
    const split =
      e.split_available === true && e.peak_cost != null && e.offpeak_cost != null
    const offpeakCost = split ? Math.max(0, e.offpeak_cost as number) : 0
    const peakCost = split ? Math.max(0, e.peak_cost as number) : 0
    const usageCost = split ? offpeakCost + peakCost : Math.max(0, e.consumption) * r
    return {
      date: e.date,
      usageCost,
      offpeakCost,
      peakCost,
      split,
      standCost: stand,
      missing: e.missing === true
    }
  })

  const max = Math.max(0.0001, ...computed.map((c) => c.usageCost + c.standCost))

  return computed.map((c, i) => ({
    usagePct: (c.usageCost / max) * 100,
    standPct: (c.standCost / max) * 100,
    usageCost: c.usageCost,
    standCost: c.standCost,
    splitAvailable: c.split,
    offpeakPct: c.split ? (c.offpeakCost / max) * 100 : undefined,
    peakPct: c.split ? (c.peakCost / max) * 100 : undefined,
    offpeakCost: c.split ? c.offpeakCost : undefined,
    peakCost: c.split ? c.peakCost : undefined,
    missing: c.missing,
    label: barLabel(c.date, i, entries.length, totalDays, locale)
  }))
}

/** Aggregated peak/off-peak usage and spend across the days that carry a split. */
export interface SplitSummary {
  days: number
  offpeakKwh: number
  peakKwh: number
  offpeakCost: number
  peakCost: number
}

/**
 * Sum the peak/off-peak breakdown over every entry that has one. Returns null
 * when no day carries a split (flat-rate tariff, gas, or no half-hourly data),
 * so the caller can hide the summary entirely.
 */
export function summariseSplit(entries: ConsumptionHistoryEntry[]): SplitSummary | null {
  const s: SplitSummary = {
    days: 0,
    offpeakKwh: 0,
    peakKwh: 0,
    offpeakCost: 0,
    peakCost: 0
  }
  for (const e of entries) {
    if (e.split_available !== true || e.peak_cost == null || e.offpeak_cost == null) {
      continue
    }
    s.days += 1
    s.offpeakKwh += Math.max(0, e.offpeak_kwh ?? 0)
    s.peakKwh += Math.max(0, e.peak_kwh ?? 0)
    s.offpeakCost += Math.max(0, e.offpeak_cost)
    s.peakCost += Math.max(0, e.peak_cost)
  }
  return s.days > 0 ? s : null
}

/**
 * Aggregate daily entries into monthly buckets for the 1-year view, so the
 * standing charge scales with the days in each month and the stack stays
 * proportional.
 *
 * Carries the time-of-use split forward: days that have a peak/off-peak
 * breakdown contribute their actual off-peak and peak cost, and days without
 * one (older daily-only days) contribute a flat-rate "plain" remainder. A month
 * that has at least one split day draws three usage sub-segments (off-peak,
 * peak, plain); a month with none stays a single usage block.
 */
export function toMonthlyStackedBars(
  entries: ConsumptionHistoryEntry[],
  rate: number | null | undefined,
  standingPerDay: number | null | undefined,
  locale = 'en'
): StackedBar[] {
  const r = rate ?? 0
  const stand = standingPerDay ?? 0

  interface Bucket {
    plainKwh: number // kWh on days with no split, priced at the flat rate
    offpeakCost: number
    peakCost: number
    splitDays: number
    days: number
    realDays: number
    date: Date
  }
  const buckets = new Map<string, Bucket>()
  for (const e of entries) {
    const d = new Date(`${e.date}T00:00:00`)
    if (isNaN(d.getTime())) continue
    const key = `${d.getFullYear()}-${d.getMonth()}`
    const bucket =
      buckets.get(key) ??
      ({
        plainKwh: 0,
        offpeakCost: 0,
        peakCost: 0,
        splitDays: 0,
        days: 0,
        realDays: 0,
        date: new Date(d.getFullYear(), d.getMonth(), 1)
      } satisfies Bucket)
    bucket.days += 1
    if (e.missing !== true) bucket.realDays += 1
    if (e.split_available === true && e.peak_cost != null && e.offpeak_cost != null) {
      bucket.offpeakCost += Math.max(0, e.offpeak_cost)
      bucket.peakCost += Math.max(0, e.peak_cost)
      bucket.splitDays += 1
    } else {
      bucket.plainKwh += Math.max(0, e.consumption)
    }
    buckets.set(key, bucket)
  }

  const ordered = [...buckets.values()].sort(
    (a, b) => a.date.getTime() - b.date.getTime()
  )
  const computed = ordered.map((b) => {
    const plainCost = b.plainKwh * r
    const split = b.splitDays > 0
    return {
      date: b.date,
      offpeakCost: b.offpeakCost,
      peakCost: b.peakCost,
      plainCost,
      usageCost: b.offpeakCost + b.peakCost + plainCost,
      standCost: b.days * stand,
      split,
      missing: b.realDays === 0
    }
  })
  const max = Math.max(0.0001, ...computed.map((c) => c.usageCost + c.standCost))

  return computed.map((c) => ({
    usagePct: (c.usageCost / max) * 100,
    standPct: (c.standCost / max) * 100,
    usageCost: c.usageCost,
    standCost: c.standCost,
    splitAvailable: c.split,
    offpeakPct: c.split ? (c.offpeakCost / max) * 100 : undefined,
    peakPct: c.split ? (c.peakCost / max) * 100 : undefined,
    plainPct: c.split ? (c.plainCost / max) * 100 : undefined,
    offpeakCost: c.split ? c.offpeakCost : undefined,
    peakCost: c.split ? c.peakCost : undefined,
    plainCost: c.split ? c.plainCost : undefined,
    missing: c.missing,
    label: c.date.toLocaleDateString(locale, { month: 'narrow' })
  }))
}

function barLabel(
  date: string,
  index: number,
  count: number,
  totalDays: number,
  locale: string
): string {
  const d = new Date(`${date}T00:00:00`)
  if (isNaN(d.getTime())) return ''
  if (totalDays <= 14) {
    return d.toLocaleDateString(locale, { weekday: 'short' })
  }
  // Sparse labels for dense ranges: roughly every 5th (30d) / every 15th (90d).
  const stride = totalDays <= 31 ? 5 : 15
  if (index % stride !== 0 && index !== count - 1) return ''
  // Always include the month: bare day numbers read as a broken axis when the
  // range crosses a month boundary (…"28", "3", "7"…).
  return d.toLocaleDateString(locale, { day: 'numeric', month: 'short' })
}

// --- Month-to-date / projection ---------------------------------------------

/**
 * The usage cost of one day: the backend's actual off-peak + peak cost when a
 * time-of-use split is available for that day, otherwise flat consumption ×
 * rate. This keeps month totals consistent with the per-day peak/off-peak bars
 * instead of pricing every kWh at a single (peak/averaged) rate.
 */
function entryUsageCost(e: ConsumptionHistoryEntry, rate: number): number {
  if (e.split_available === true && e.peak_cost != null && e.offpeak_cost != null) {
    return Math.max(0, e.offpeak_cost) + Math.max(0, e.peak_cost)
  }
  return Math.max(0, e.consumption) * rate
}

export interface MonthCost {
  /**
   * Cost so far this calendar month: each day's time-of-use split cost when
   * available (else usage × current rate), plus the standing charge per day.
   */
  monthToDate: number
  /** Days of the current month with data. */
  daysWithData: number
  /** Full cost of the previous calendar month, or null if not enough history. */
  previousMonth: number | null
}

/**
 * Compute month-to-date and previous-month cost for one meter from its
 * consumption history, using the meter's *current* rate + standing charge.
 */
export function computeMonthCost(
  entries: ConsumptionHistoryEntry[],
  rate: number | null | undefined,
  standingPerDay: number | null | undefined,
  now: Date
): MonthCost {
  const r = rate ?? 0
  const stand = standingPerDay ?? 0

  const curYear = now.getFullYear()
  const curMonth = now.getMonth()
  const prev = new Date(curYear, curMonth - 1, 1)
  const prevYear = prev.getFullYear()
  const prevMonth = prev.getMonth()

  let mtd = 0
  let mtdDays = 0
  let prevCost = 0
  let prevDays = 0
  for (const e of entries) {
    const d = new Date(`${e.date}T00:00:00`)
    if (isNaN(d.getTime())) continue
    const cost = entryUsageCost(e, r) + stand
    if (d.getFullYear() === curYear && d.getMonth() === curMonth) {
      mtd += cost
      mtdDays++
    } else if (d.getFullYear() === prevYear && d.getMonth() === prevMonth) {
      prevCost += cost
      prevDays++
    }
  }

  return {
    monthToDate: round2(mtd),
    daysWithData: mtdDays,
    previousMonth: prevDays > 0 ? round2(prevCost) : null
  }
}

export interface MonthSplit {
  usage: number
  standing: number
  total: number
  days: number
  /**
   * Days this month with *actual* consumption data (not gap-filled). E.ON's
   * usage lags 1-2 days, so the latest calendar days are often still missing;
   * the projection divides by this, not calendar days, so a lagged run-rate
   * isn't dragged toward zero.
   */
  usageDays: number
}

/** Split this calendar month's cost into usage vs standing charge for one meter. */
export function computeMonthSplit(
  entries: ConsumptionHistoryEntry[],
  rate: number | null | undefined,
  standingPerDay: number | null | undefined,
  now: Date
): MonthSplit {
  const r = rate ?? 0
  const stand = standingPerDay ?? 0
  const curYear = now.getFullYear()
  const curMonth = now.getMonth()

  let usage = 0
  let standing = 0
  let days = 0
  let usageDays = 0
  for (const e of entries) {
    const d = new Date(`${e.date}T00:00:00`)
    if (isNaN(d.getTime())) continue
    if (d.getFullYear() === curYear && d.getMonth() === curMonth) {
      usage += entryUsageCost(e, r)
      standing += stand
      days++
      if (!e.missing) usageDays++
    }
  }
  return {
    usage: round2(usage),
    standing: round2(standing),
    total: round2(usage + standing),
    days,
    usageDays
  }
}

/**
 * Fewer days of real usage than this leaves the month-to-date run-rate too
 * noisy (or, on day 1-2 with the usual data lag, effectively zero) to project
 * from - the projection is suppressed until there are at least this many.
 */
export const MIN_PROJECTION_DAYS = 3

/**
 * Straight-line projection of a month's spend. Usage is extrapolated from the
 * run-rate over days that actually have data (not calendar days - the latest
 * days usually lag); the standing charge is applied across the whole month.
 * Returns null when there isn't yet enough real data to project meaningfully.
 */
export function projectMonth(
  monthUsage: number,
  usageDays: number,
  standingPerDay: number | null | undefined,
  now: Date
): number | null {
  if (usageDays < MIN_PROJECTION_DAYS) return null
  const daysInMonth = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate()
  const projectedUsage = (monthUsage / usageDays) * daysInMonth
  const projectedStanding = Math.max(0, standingPerDay ?? 0) * daysInMonth
  return round2(projectedUsage + projectedStanding)
}

export function round2(value: number): number {
  return Math.round(value * 100) / 100
}

/** A friendly greeting for the current time of day. */
export function greeting(now: Date): string {
  const h = now.getHours()
  if (h < 12) return 'Good morning'
  if (h < 18) return 'Good afternoon'
  return 'Good evening'
}

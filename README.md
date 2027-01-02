<img src="frontend/brand/eon-next-icon-terracotta-512.png" alt="EON Next" width="88" align="left" />

# E.ON Next for Home Assistant

A custom integration that brings your E.ON Next electricity, gas and EV‑charging data into Home Assistant - with a purpose‑built **dashboard app** in the sidebar, Energy Dashboard integration, tariff‑aware sensors, and Lovelace cards.

<br clear="left" />

[![Validate with hassfest](https://github.com/monsagri/eon-next-v2/actions/workflows/hassfest.yml/badge.svg)](https://github.com/monsagri/eon-next-v2/actions/workflows/hassfest.yml)
[![HACS Validate](https://github.com/monsagri/eon-next-v2/actions/workflows/validate.yml/badge.svg)](https://github.com/monsagri/eon-next-v2/actions/workflows/validate.yml)
[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
![downloads](https://img.shields.io/github/downloads/monsagri/eon-next-v2/total.svg)
![latest downloads](https://img.shields.io/github/downloads/monsagri/eon-next-v2/latest/total.svg)

[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%9D%A4-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/monsagri)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/monsagri)

> [!TIP]
> **There is a newer integration by the same author: [Fusebox](https://github.com/monsagri/ha-fusebox-energy).**
> It does most of what this one does for E.ON Next, and adds a comparison with other suppliers' plans, a check of your bills, a monthly budget and support for several homes. Octopus, EDF and Good Energy accounts work too, in beta.
>
> Both can run side by side with the same API key. See [what moves over and how](https://github.com/monsagri/ha-fusebox-energy/blob/main/docs/migrating-from-eon-next.md).

---

## The EON Next dashboard

After installation an **EON Next** entry appears in the Home Assistant sidebar (marked with the ⚡ lightning‑bolt brand). It opens a zero‑config dashboard app with a left‑nav page switcher. The design leads with **money and comparison** rather than a live "today" total, and keeps the **fixed daily standing charge visible everywhere** - consumption charts are stacked bars where energy used sits on top of the standing‑charge floor, so you can see what you pay before using anything.

<p align="center">
  <img src="docs/screenshots/dashboard-overview.png" width="880" alt="Overview page: month-to-date spend, per-fuel summary cards, tariff at a glance and meter health" />
</p>

<table>
  <tr>
    <td width="33%" valign="top">
      <img src="docs/screenshots/dashboard-electricity.png" alt="Electricity page" /><br />
      <sub><b>Electricity / Gas</b> - stacked daily-cost chart with a 7d/30d/90d/1y range toggle and headline stats.</sub>
    </td>
    <td width="33%" valign="top">
      <img src="docs/screenshots/dashboard-tariff.png" alt="Tariff and rates page" /><br />
      <sub><b>Tariff &amp; rates</b> - current/previous/next rates and today's price shape.</sub>
    </td>
    <td width="33%" valign="top">
      <img src="docs/screenshots/dashboard-ev.png" alt="EV charging page" /><br />
      <sub><b>EV charging</b> - smart-charge status and the half-hourly schedule strip.</sub>
    </td>
  </tr>
</table>

<sub>Screenshots use sample data.</sub>

| Page | What it shows |
|---|---|
| **Overview** | Month‑to‑date spend, a projected month‑end total vs last month, a usage‑vs‑standing‑charge split bar, per‑fuel summary cards with 7‑day mini charts, your tariff at a glance, and meter health. |
| **Electricity** / **Gas** | A stacked daily‑cost chart (usage on top of the standing charge) with a 7d / 30d / 90d / 1y range toggle, headline stat cards (this month, yesterday, unit rate, standing charge), and the latest meter reading. On time‑of‑use tariffs, recent days split the usage segment into **off‑peak vs peak** and a summary shows off‑peak vs peak kWh and spend. |
| **Tariff & rates** | Current / previous / next unit rates and standing charges, plus today's rate shape - flat, or shaded off‑peak windows for time‑of‑use tariffs. |
| **EV charging** | Smart‑charging status, the next scheduled charges, and a half‑hourly schedule strip. |
| **Settings** | Where account, refresh‑interval and backfill controls live (managed from the integration options), plus historical‑backfill status. |

Notes:

- The panel uses data already fetched by the integration's coordinator - **no extra API calls**.
- Consumption cost bars for days **without** a time‑of‑use split apply **today's** unit rate to that day's usage (an approximation, surfaced as a footnote in the app); time‑of‑use split days are priced at the historic rate (see below). Standing‑charge segments use the fixed per‑day charge.
- **Peak vs off‑peak split (time‑of‑use tariffs).** Any day with sub‑daily consumption is split into off‑peak and peak, priced at the **unit rate in force at the time** — the same published rate history the Energy Dashboard cost statistic uses, so the two agree — falling back to the current rate windows only where no history is available. Coverage grows on its own: each day the integration imports the last few days at **half‑hourly** resolution and keeps them, so after a week you have about a week of split days, after a month about a month, and so on. To split days from **before you installed** the integration, enable the historical backfill — on a time‑of‑use tariff it fetches that history at **half‑hourly** resolution so those days split too (back to the limit of E.ON's half‑hourly data; older still‑daily days render as a single usage segment). See *Historical backfill*.
  - **Half‑hourly vs hourly resolution.** The most recent few days (the live window) are split from genuine **half‑hourly** data; older days are split from the **hourly** statistics that Home Assistant retains long‑term. This only makes a difference for tariffs whose off‑peak boundary falls on a **half‑hour** (e.g. a switch at 05:30): on older days the boundary hour is then assigned whole, a small approximation. For boundaries on the hour (e.g. off‑peak 00:00–06:00) hourly and half‑hourly give identical results.
- "Month to date" is a running total computed from daily consumption history; charts offer 7‑day, 30‑day, 90‑day and 1‑year ranges with adaptive labels.
- Tapping the brand logo opens the Home Assistant sidebar, so you can always navigate away from the dashboard - including on phones and the iOS/Android Companion apps, where the panel fills the screen.
- The panel is enabled by default. To hide it, go to **Settings → Devices & Services → Eon Next → Configure** and disable "Show EON Next dashboard in sidebar".

## What this integration provides

### Meters, readings and consumption

- Latest electricity and gas meter readings, with reading‑date sensors.
- Gas conversion from m³ to kWh, for meter readings and for consumption from meters that report m³, with a configurable calorific value.
- Daily consumption sensors with a deliberate fallback chain: REST half‑hourly → REST daily.
- Previous‑day consumption sensor (kWh) with data‑quality attributes (`entry_count`, `data_complete`).

### Tariffs, rates and cost

- Daily standing charge sensor (inc VAT) for electricity and gas.
- Previous‑day total cost sensor (inc VAT) for electricity and gas.
- Current unit rate sensor (£/kWh, inc VAT) - compatible with the Energy Dashboard's "use an entity with current price" option.
- Current tariff name sensor with agreement metadata (code, type, validity period) and published unit rate.
- Account balance sensor per account (£), refreshed on coordinator updates.
- **Previous** and **next** unit‑rate sensors - the last/upcoming rate that differs from the current rate, enabling tariff‑aware automations (e.g. "run the dishwasher when the cheap rate starts").
- **Off‑peak** binary sensor - `on` during off‑peak windows for time‑of‑use tariffs, `unavailable` for flat‑rate tariffs. The off‑peak sensor and the Current/Previous/Next unit‑rate sensors update exactly at each rate‑window boundary (not only on the 30‑minute poll), so boundary‑triggered automations fire on time.
- **Current‑day rates** event entity - fires `rates_updated` when the day's schedule or tariff changes (and at midnight rollover), with today's full schedule (start, end, rate, `is_off_peak` per window) also exposed as a persistent `rates` attribute for template sensors.
- **Export** unit‑rate and export daily‑consumption sensors - created automatically for detected export meters (solar/battery). Export meters get these dedicated Export sensors only, so they no longer show duplicate entity pairs.

### Cost trackers

Per‑device cost tracking with persistent storage, managed via services:

- `eon_next.add_cost_tracker` - create a tracker for a selected power/energy entity and meter tariff.
- `eon_next.reset_cost_tracker` - zero one or more trackers.
- `eon_next.update_cost_tracker` - enable/disable one or more trackers.
- `eon_next.remove_cost_tracker` - delete one or more trackers and their sensor entities.

Reset/update/remove accept device/area/label targets (not only entities) and reject entities that aren't E.ON Next cost trackers instead of silently doing nothing. The cost‑breakdown UI includes a tracker‑powered "tracked vs untracked usage (today)" view and a per‑tracker cost list when trackers exist for the selected meter.

### EV smart charging

When SmartFlex devices are available: smart‑charging schedule status, next charge start/end, and second charge start/end - surfaced on the dashboard's **EV charging** page.

### Energy Dashboard & statistics

- Current‑price and consumption entities wire directly into Home Assistant's Energy Dashboard.
- Recent consumption is kept up to date automatically: every refresh re‑imports a **rolling window** (the last three full days plus today) at half‑hourly resolution, so hours that E.ON delivers late or in pieces are corrected on the next refresh.
- A slow, resumable **historical backfill** imports older long‑term statistics (see below).
- Each meter also gets a **cost statistic** in GBP (`eon_next:<fuel>_<serial>_cost`) for the Energy Dashboard's "Use an entity tracking the total costs" option. Each hour is priced at the unit rate in force at the time, including VAT, from E.ON's published rates for your tariff and payment method. Single‑register time‑of‑use tariffs (e.g. NEXT Drive) are priced from their published peak/off‑peak history; two‑register Economy‑7 tariffs are not yet costed.
- Turn on **Include standing charges in Energy Dashboard costs** (Settings → Devices & Services → Eon Next → Configure) to add standing charges to the cost statistic. Each hour, with or without usage data, carries its share of that day's charge, so daily and monthly costs match the bill's totals. Changing the option reprices the whole history.
- A diagnostic status sensor reports backfill progress.

### Reliability

- Home Assistant re‑auth support when sign‑in fails or the API key is rotated or revoked.
- A refresh token rejected by E.ON falls back automatically to the stored API key, so a routine token expiry no longer triggers a manual re‑auth prompt.
- Transient connectivity failures during login defer setup instead of invalidating stored credentials.
- Auth/login GraphQL requests retry once over IPv4 after connector‑level network‑unreachable failures.

## Energy Dashboard setup

Configure the Energy Dashboard under **Settings → Energy**. Each meter has two statistics to wire up.

### Which statistics to use

| Fuel | Field | Statistic ID |
|---|---|---|
| Electricity | Electricity consumption | `eon_next:electricity_<serial>_consumption` |
| Electricity | Cost | `eon_next:electricity_<serial>_cost` |
| Gas | Gas consumption | `eon_next:gas_<serial>_consumption` |
| Gas | Cost | `eon_next:gas_<serial>_cost` |

Replace `<serial>` with your meter's serial number. You can find it on any sensor entity — for example `sensor.23j0002846_current_unit_rate` → serial is `23j0002846`.

Use the **`_cost` external statistic** for the cost field, not the `sensor.<serial>_gas_kwh_cost` cost-tracker entity. The statistic is priced from E.ON's published rate history so it handles rate changes correctly and stays monotonically increasing, while the cost-tracker sensor resets monthly and can produce negative readings in the Energy Dashboard.

### After a fresh install or an update that adds new statistics

HA loads its list of available statistics at startup. A statistic written for the first time **after** a restart — for example the gas cost statistic added in v2.7.0 — won't appear in the Energy Dashboard selector until the next restart:

1. Install the update (or complete a fresh install) and restart HA.
2. Wait for the first coordinator poll (~30 minutes) — this writes the new statistics to the recorder.
3. **Restart HA a second time.** The new statistics now appear in the **Cost** dropdown in the Energy Dashboard.

This two-restart sequence is only needed once per new statistic. On all subsequent restarts the statistics are already in the recorder and appear in the selector immediately.

## Lovelace cards

Alongside the sidebar dashboard, the integration ships embeddable Lovelace cards for custom dashboards:

- **EON Next Summary** (`custom:eon-next-summary-card`) - compact all‑in‑one overview.
- **EON Next Consumption** (`custom:eon-next-consumption-card`) - daily consumption bar chart with a 7d/30d/90d/1y picker, missing days shown as zero, and an estimated daily‑cost overlay when tariff pricing is available.
- **EON Next Cost Breakdown** (`custom:eon-next-consumption-breakdown-card`) - usage vs standing‑charge pie chart with day/week/month views.
- **EON Next Costs** (`custom:eon-next-cost-card`) - today/yesterday costs, month‑to‑date running total, standing charge, and unit rate.
- **EON Next Meter Reading** (`custom:eon-next-reading-card`) - latest reading, date, and tariff.
- **EON Next EV Charger** (`custom:eon-next-ev-card`) - EV smart‑charging status and upcoming slots.

All cards include visual config editors in the Lovelace card picker - no YAML required to set meter type, serial, or display options.

The summary card is registered by default and appears in the card picker (storage mode). To disable it, go to **Settings → Devices & Services → Eon Next → Configure** and turn off "Register EON Next summary card for Lovelace dashboards". For YAML‑mode dashboards, add the resource manually:

```yaml
resources:
  - url: /eon_next/cards
    type: module
```

## Requirements

- Home Assistant `2026.3.0` or newer (which requires Python 3.14).
- An active E.ON Next account.
- An E.ON Next **API key** (`sk_live_…`) — E.ON no longer accepts email/password logins, so a key is required. See [Signing in with an API key](#signing-in-with-an-api-key) below.

## Install with HACS (recommended)

The quickest way - click to open this repository directly in your Home Assistant's HACS:

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=monsagri&repository=eon-next-v2&category=integration)

Then click **Download**, restart Home Assistant, and add the integration:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=eon_next)

Or add it manually:

1. Open HACS in Home Assistant.
2. Go to **Integrations**.
3. If this repository is not already listed, add it as a custom repository:
   - URL: `https://github.com/monsagri/eon-next-v2`
   - Category: **Integration**
4. Find **Eon Next Integration** in HACS and install it.
5. Restart Home Assistant.
6. Go to **Settings → Devices & Services → Add Integration**.
7. Search for **Eon Next** and complete login.

## Manual installation

1. Copy `custom_components/eon_next` into your Home Assistant `custom_components` directory.
2. Restart Home Assistant.
3. Add the integration from **Settings → Devices & Services**.

## Reauthentication

If your login expires or your API key changes, Home Assistant prompts for re‑authentication. Open the integration card and complete the re‑auth flow to restore updates. In most cases you can **reuse the same API key** you saved when first setting up — the key is long‑lived, so you only need to generate a new one from the E.ON website if it has been rotated or revoked.

### Signing in with an API key

E.ON has removed password logins from its API, so the integration signs in with a long-lived per-account API key, entered in the **API key** field of the setup or re-auth form. Existing entries that still hold a password will ask for re-authentication once; the stored password is cleared when you submit the key.

To create a key:

1. Log in to your account at [www.eonnext.com](https://www.eonnext.com) in a desktop browser.
2. Open the browser developer tools (F12) and go to the **Console** tab. Browsers may ask you to type `allow pasting` first.
3. Paste the script below and press Enter. It reads the session token your browser already holds, only talks to `api.eonnext-kraken.energy`, and creates a key only if you do not already have one.
4. Copy the key (it starts with `sk_live_`), store it in a password manager, and paste it into Home Assistant. Treat it like a password: never post it, for example in an issue or a screenshot.

```js
(async () => {
  const url = 'https://api.eonnext-kraken.energy/v1/graphql/';
  const entry = Object.keys(localStorage).find((k) => {
    if (!k.startsWith('@@auth0spajs@@')) return false;
    try { return !!JSON.parse(localStorage[k]).id_token; } catch { return false; }
  });
  if (!entry) return console.log('No logged-in session found - log in first.');
  const token = JSON.parse(localStorage[entry]).id_token;
  const gql = (query) => fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', authorization: 'Bearer ' + token },
    body: JSON.stringify({ query }),
  }).then((r) => r.json());
  const existing = await gql('query { viewer { liveSecretKey } }');
  if (existing.errors) {
    return console.log('E.ON refused the request:', existing.errors.map((e) => e.message).join('; '));
  }
  const key = existing.data.viewer.liveSecretKey;
  if (key) return console.log('You already have an API key. Keep it secret:', key);
  const created = await gql('mutation { regenerateSecretKey { key } }');
  if (created.errors) {
    return console.log('E.ON did not create a key:', created.errors.map((e) => e.message).join('; '));
  }
  console.log('Your new API key. Keep it secret:', created.data.regenerateSecretKey.key);
})();
```

Only run console scripts you have read and understand. If you already have a key, the script shows that one and does not replace it. If E.ON refused the request, your sign-in has probably expired: reload the page, log in and run it again.

## Historical backfill (configurable)

The integration supports a slow, resumable historical backfill for Energy Dashboard statistics.

The two importers split the timeline so they never double‑count: the live refresh owns the rolling window (from local midnight three days ago until now), and the backfill is for anything older. On a new install the Energy Dashboard therefore fills in the last few days straight away; enable the backfill if you also want earlier history. Days outside the window are not revisited automatically, so after an outage longer than three days, extend the backfill look‑back to fill the gap.

- Configure it in **Settings → Devices & Services → Eon Next → Configure**.
- Progress is persisted and resumes across Home Assistant restarts.
- To force a true full‑history rebuild, enable the option to clear/rebuild existing Eon statistics first.
- Backfill runs **alongside** live 30‑minute imports rather than suspending them: each historical chunk is spliced into the existing statistics and later cumulative sums are recomputed, so current‑day Energy Dashboard data keeps updating while history fills in.
- **Per‑fuel control.** Electricity and gas each have their own "Backfill … meters" switch (both on by default). Turning one off leaves that fuel's statistics completely untouched. To **re‑run just one fuel** — for example to rebuild gas after the m³→kWh fix without disturbing electricity — turn that fuel **off, save, then on again**: re‑including a fuel resets only its meters, so it re‑clears (if rebuild is on) and re‑imports that fuel alone.
- **Resolution is tariff‑driven.** Meters on a **time‑of‑use** tariff (e.g. NEXT Drive) are backfilled at **half‑hourly** resolution so historic days can be split into off‑peak vs peak; **flat‑rate** meters are backfilled as cheaper daily totals. Where E.ON holds no half‑hourly data for an older period, a time‑of‑use meter falls back to daily for those days automatically. There is no separate switch — this follows the meter's tariff.

Conservative defaults:

| Option | Default |
|---|---|
| Backfill enabled | off |
| Backfill electricity meters | on |
| Backfill gas meters | on |
| Lookback | `3650` days |
| Chunk size | `1` day per request |
| Requests per run | `1` |
| Run interval | `180` minutes |
| Delay between requests | `300` seconds |

## Gas calorific value

Gas readings and m³ consumption are converted to kWh with a calorific value of `38` MJ/m³ by default. Your supplier uses the real value for your area, which is shown on your gas bill. Set it in **Settings → Devices & Services → Eon Next → Configure** so the kWh figures match your bill. The new value applies to readings imported from then on; to recalculate older statistics, rebuild them with the backfill.

## Upgrade notes

**Gas from m³ meters is now converted to kWh.** Smart gas meters that report in cubic metres were previously stored as kWh, making gas consumption, cost and the Energy Dashboard roughly **11× too low**. New data is now correct automatically. However, **gas statistics already imported in m³ are not re‑converted on their own** — the backfill keeps a per‑meter cursor and won't re‑fetch finished days — so you may see a step in the gas Energy Dashboard (old m³ values next to new kWh ones). To fix the history, re‑run the gas backfill on its own: **Settings → Devices & Services → Eon Next → Configure**, turn **Backfill gas meters** off and save, then turn it back on (with "Clear and rebuild statistics" enabled). This rebuilds gas in kWh and leaves electricity untouched. See *Historical backfill → Per‑fuel control*.

Consumption statistics now use a rolling live window (see *Historical backfill*). On first refresh after upgrading, any daily statistic that backfill left within the last three days is replaced by that day's real half‑hourly hours rather than added to. Older statistics are untouched.

E.ON's consumption endpoint rejects `group_by=half_hour`, which previously left the integration permanently on daily data; the live request now omits `group_by`, which returns half‑hourly slots.

In `1.2.0`, the `Daily Consumption` sensor state class changed to `total` and now provides a data‑driven `last_reset` for improved Energy Dashboard compatibility. If your instance still has long‑term statistics from older semantics (`measurement` or `total_increasing`), you may need to recreate affected statistics/dashboard cards.

Several sensors had invalid device‑class/state‑class combinations corrected to stop Home Assistant repair issues and spurious long‑term statistics:

- The unit‑rate sensors (`Current`/`Previous`/`Next`/`Export Unit Rate`) no longer use the `monetary` device class - a `£/kWh` price is not an ISO‑4217 currency amount. They keep their value and unit; only the device class is removed.
- `Standing Charge`, `Previous Day Cost`, and `Previous Day Consumption` no longer carry a `state_class`, as they are fixed fees or per‑day snapshots rather than cumulative totals. They stop generating long‑term statistics; old statistics can be recreated or deleted.

On time‑of‑use tariffs (e.g. Next Drive), the `Current Unit Rate` sensor reports the rate for the current half‑hour window instead of the schedule average, `Previous Day Cost` prices each half‑hour against its own rate window, and cost trackers accrue at the live time‑of‑use rate. Expect these values to differ from earlier flat/average‑rate releases.

The meter register‑reading sensors (`Electricity`, `Gas kWh`, `Gas`) use the `total_increasing` state class (a monotonic meter counter) and keep the reading's decimal precision instead of rounding to whole units. Older `total` long‑term statistics for these entities may need recreating.

Export meters no longer create the generic `Daily Consumption` and `Current Unit Rate` sensors - they duplicated the dedicated `Export Daily Consumption` and `Export Unit Rate` sensors. On existing installs those two generic entities become unavailable for export meters and can be deleted from the entity registry.

## Development and releases

Maintainer and release workflow is documented in [DEVELOPMENT.md](DEVELOPMENT.md).

- Contributors use Conventional Commit messages (`feat: …`, `fix: …`) and matching PR titles, because squash merges use PR titles as final commit subjects.
- Releases use a draft release‑PR flow (`release-please`): merges to `main` prepare release metadata, and maintainers approve/merge the release PR to publish.
- The Lit + TypeScript frontend lives in `frontend/` and builds committed bundles into `custom_components/eon_next/frontend/`, so HACS installs need no build step. See [`frontend/AGENTS.md`](frontend/AGENTS.md).
- Node.js is pinned in `.nvmrc` (`24.13.1`); Python is pinned in `.python-version` (`3.13`).

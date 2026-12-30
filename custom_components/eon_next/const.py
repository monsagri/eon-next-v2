"""Constants for the Eon Next integration."""

DOMAIN = "eon_next"
INTEGRATION_VERSION = "2.7.1"  # x-release-please-version

# Authentication
CONF_EMAIL = "email"
CONF_PASSWORD = "password"
CONF_REFRESH_TOKEN = "refresh_token"
CONF_API_KEY = "api_key"

# Frontend / dashboard
CONF_SHOW_PANEL = "show_panel"
CONF_SHOW_CARD = "show_card"
DEFAULT_SHOW_PANEL = True
DEFAULT_SHOW_CARD = True
PANEL_TITLE = "EON Next"
PANEL_ICON = "mdi:lightning-bolt"
PANEL_URL = f"/api/{DOMAIN}/panel"
CARDS_URL = f"/{DOMAIN}/cards"

# Backfill
CONF_BACKFILL_ENABLED = "backfill_enabled"
CONF_BACKFILL_LOOKBACK_DAYS = "backfill_lookback_days"
CONF_BACKFILL_CHUNK_DAYS = "backfill_chunk_days"
CONF_BACKFILL_REQUESTS_PER_RUN = "backfill_requests_per_run"
CONF_BACKFILL_RUN_INTERVAL_MINUTES = "backfill_run_interval_minutes"
CONF_BACKFILL_DELAY_SECONDS = "backfill_delay_seconds"
CONF_BACKFILL_REBUILD_STATISTICS = "backfill_rebuild_statistics"
CONF_BACKFILL_INCLUDE_ELECTRICITY = "backfill_include_electricity"
CONF_BACKFILL_INCLUDE_GAS = "backfill_include_gas"
CONF_GAS_CALORIFIC_VALUE = "gas_calorific_value"
CONF_INCLUDE_STANDING_CHARGE = "include_standing_charge"
PLATFORMS = ["sensor", "binary_sensor", "event"]
DEFAULT_UPDATE_INTERVAL_MINUTES = 30
DEFAULT_BACKFILL_ENABLED = False
DEFAULT_BACKFILL_LOOKBACK_DAYS = 3650
DEFAULT_BACKFILL_CHUNK_DAYS = 1
DEFAULT_BACKFILL_REQUESTS_PER_RUN = 1
DEFAULT_BACKFILL_RUN_INTERVAL_MINUTES = 180
DEFAULT_BACKFILL_DELAY_SECONDS = 300
DEFAULT_BACKFILL_REBUILD_STATISTICS = True
DEFAULT_BACKFILL_INCLUDE_ELECTRICITY = True
DEFAULT_BACKFILL_INCLUDE_GAS = True
DEFAULT_INCLUDE_STANDING_CHARGE = False
API_BASE_URL = "https://api.eonnext-kraken.energy/v1"
GAS_CALORIC_VALUE = 38
GAS_VOLUME_CORRECTION = 1.02264

# The live (coordinator) path owns a rolling window of recent history: from
# local midnight LIVE_WINDOW_DAYS days ago up to now.  Each poll re-fetches that
# window and splices it into the statistics, so late-arriving or partial hours
# are corrected automatically.  Anything older is the historical backfill's job.
LIVE_WINDOW_DAYS = 3
# Whole days in the window plus today, at 48 half-hours a day, plus headroom for
# a 25-hour DST day.
LIVE_PAGE_SIZE = (LIVE_WINDOW_DAYS + 1) * 48 + 48

# Time-of-use meters are backfilled at half-hourly resolution so historic days
# can be split into peak/off-peak.  A half-hourly chunk returns ~48 slots a day,
# so cap its span to keep page_size under E.ON's limit (30 * 48 + 48 = 1488).
BACKFILL_HH_MAX_CHUNK_DAYS = 30

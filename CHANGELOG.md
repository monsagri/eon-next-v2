# Changelog

All notable changes to this project will be documented in this file.

This project is a fork of [monsagri/eon-next-v2](https://github.com/monsagri/eon-next-v2/) which it itself a fork of [madmachinations/eon-next-v2](https://github.com/madmachinations/eon-next-v2). Much appreciation to those who worked on all of this before us.

## [3.0.0](https://github.com/monsagri/eon-next-v2/compare/v2.7.1...v3.0.0) (2026-12-30)


### ⚠ BREAKING CHANGES

* **auth:** signing in needs an E.ON Next API key. Existing entries are asked to re-authenticate.
* **auth:** email/password login is removed. Existing installs must re-authenticate with an E.ON API key (sk_live_...). See API_KEY.md.
* raise minimum Home Assistant to 2026.3.0 (Python 3.14) ([#82](https://github.com/monsagri/eon-next-v2/issues/82))

### Features

* add cost tracking ([#9](https://github.com/monsagri/eon-next-v2/issues/9)) ([a6b7c2e](https://github.com/monsagri/eon-next-v2/commit/a6b7c2e8b7b2aa45a2736c04b1203dcfc524f370))
* add current unit rate sensor for Energy Dashboard cost tracking ([#15](https://github.com/monsagri/eon-next-v2/issues/15)) ([3ce81b8](https://github.com/monsagri/eon-next-v2/commit/3ce81b8f461fa69ea6821e6477b8f3dbfb49fcf8))
* add history backfill with diagnostic sensor ([94c498a](https://github.com/monsagri/eon-next-v2/commit/94c498ae9052af804c5eab5949a125e26ae798b1))
* add sidebar dashboard panel and Lovelace card infrastructure ([#20](https://github.com/monsagri/eon-next-v2/issues/20)) ([84c7994](https://github.com/monsagri/eon-next-v2/commit/84c7994e878ced73356219d843e27910a28536c7))
* add tariff agreement sensors with current tariff name and metadata ([#18](https://github.com/monsagri/eon-next-v2/issues/18)) ([add16e4](https://github.com/monsagri/eon-next-v2/commit/add16e4fdb4e26e3999f237e1cadbc6ba101c068))
* **auth:** merge the API-key login and statistics work from TobySmithRM's fork ([bbca5f1](https://github.com/monsagri/eon-next-v2/commit/bbca5f1eeea6544fbc60e4d692bd07b4c8bd12e8))
* **auth:** replace password login with E.ON API key ([a0a19b0](https://github.com/monsagri/eon-next-v2/commit/a0a19b007471adca7c098147aff0d17d27f48c3b))
* **backfill:** fetch half-hourly history for time-of-use meters ([#32](https://github.com/monsagri/eon-next-v2/issues/32)) ([5f4c9ca](https://github.com/monsagri/eon-next-v2/commit/5f4c9ca71b269df69dc00fd94fe76ce399b9d6ca))
* **backfill:** per-fuel include switches with re-run-one-fuel support ([eb9b48e](https://github.com/monsagri/eon-next-v2/commit/eb9b48eff0468b18c043218608b185fef5ad642c))
* **dashboard:** price peak/off-peak split at true-historic rates ([a9759e2](https://github.com/monsagri/eon-next-v2/commit/a9759e201a116f2ffcafd1d03d22f4317856bea9))
* **dashboard:** show peak and off-peak unit rates on the tariff hero ([a2fc11b](https://github.com/monsagri/eon-next-v2/commit/a2fc11b0e2b76fa5a1bb1d32e2b6764dcc0101e1))
* **dashboard:** split electricity cost chart into peak vs off-peak ([9855c5d](https://github.com/monsagri/eon-next-v2/commit/9855c5d118b3f8c64490c4eb4b71e41ddc580ac0))
* **dashboard:** split the 1-year chart into peak/off-peak per month ([#39](https://github.com/monsagri/eon-next-v2/issues/39)) ([40bf125](https://github.com/monsagri/eon-next-v2/commit/40bf1255dc243601129d17d31564c33625df6d69)), closes [#36](https://github.com/monsagri/eon-next-v2/issues/36)
* **dashboard:** weight backfill progress by days across meters ([e338c00](https://github.com/monsagri/eon-next-v2/commit/e338c0003f1ecfd15da75265524b2c8d1c2c6a69))
* **frontend:** add consumption charts and new Lovelace cards ([#31](https://github.com/monsagri/eon-next-v2/issues/31)) ([4d898f0](https://github.com/monsagri/eon-next-v2/commit/4d898f06622804d5e98f442aa442befe5e9ee7bf))
* **frontend:** add cost breakdown pie chart card with day/week/month views ([#50](https://github.com/monsagri/eon-next-v2/issues/50)) ([4e7ef94](https://github.com/monsagri/eon-next-v2/commit/4e7ef940115c5925b2a4edf929959a931a82bdbe))
* **frontend:** add EV schedule, backfill diagnostics, and enhanced summary card (Phase 3) ([d0dddd9](https://github.com/monsagri/eon-next-v2/commit/d0dddd9a6c4b2690ef9d9901c0e3cdbca901591d))
* **frontend:** add time-range picker, MTD cost, card editors, and accessibility (Phase 4) ([#41](https://github.com/monsagri/eon-next-v2/issues/41)) ([506e158](https://github.com/monsagri/eon-next-v2/commit/506e158d06d2ba101ded4c41977e23a5fdd197e8))
* **frontend:** adopt the lightning-bolt brand mark in the panel ([7d77636](https://github.com/monsagri/eon-next-v2/commit/7d776362ef7357f5580d0a489b8b2f0fb0edf79a))
* **frontend:** fill missing chart days and add cost overlay to consumption chart ([#35](https://github.com/monsagri/eon-next-v2/issues/35)) ([ccc8a94](https://github.com/monsagri/eon-next-v2/commit/ccc8a94928a6f93dfa532e486bd9348a415182f5))
* **frontend:** open the HA sidebar from the brand logo ([5eb2a74](https://github.com/monsagri/eon-next-v2/commit/5eb2a74e9989ece56099fc3de07bb4ac9f7b4dfa))
* **frontend:** redesign dashboard panel as a multi-page app ([9567c90](https://github.com/monsagri/eon-next-v2/commit/9567c9011ebb391221976ae7674065532778e1ee))
* **gas:** make the calorific value configurable ([#21](https://github.com/monsagri/eon-next-v2/issues/21)) ([64c9533](https://github.com/monsagri/eon-next-v2/commit/64c9533252d8d0ec6860d550e188c9a03be444a9))
* implement A1-A3 phase 2 architectural prerequisites ([#48](https://github.com/monsagri/eon-next-v2/issues/48)) ([6209496](https://github.com/monsagri/eon-next-v2/commit/6209496e349ab99e82746481ecae2b78ce58fd18))
* implement phase 2A tariff-aware sensors ([#51](https://github.com/monsagri/eon-next-v2/issues/51)) ([499c429](https://github.com/monsagri/eon-next-v2/commit/499c4298b73035f08cca507662e4ad9141a451e1))
* implement phase 2b cost trackers, services, and dashboard breakdown ([1140db9](https://github.com/monsagri/eon-next-v2/commit/1140db9c84bc9be12225b74625c25826a8a4cc5d))
* **overview:** show off-peak/peak hours on the tariff card, unify standing colour ([#40](https://github.com/monsagri/eon-next-v2/issues/40)) ([07629cb](https://github.com/monsagri/eon-next-v2/commit/07629cb68ae074808d204955df91780539d9fcb5))
* **overview:** show peak/off-peak electricity rates on fuel + tariff cards ([#37](https://github.com/monsagri/eon-next-v2/issues/37)) ([fa09ef7](https://github.com/monsagri/eon-next-v2/commit/fa09ef7e57673b7ca89d4b36eb98cbdfb681814b)), closes [#35](https://github.com/monsagri/eon-next-v2/issues/35)
* raise minimum Home Assistant to 2026.3.0 (Python 3.14) ([#82](https://github.com/monsagri/eon-next-v2/issues/82)) ([67a4760](https://github.com/monsagri/eon-next-v2/commit/67a4760048f70a054585fa6bb865836ab88c4c2d))
* **statistics:** add cost statistics priced at historic unit rates ([#23](https://github.com/monsagri/eon-next-v2/issues/23)) ([72e44bd](https://github.com/monsagri/eon-next-v2/commit/72e44bdecc195eb0a564fda2bffe985c10c61052))
* **statistics:** add gas cost statistic (parity with electricity) ([793763b](https://github.com/monsagri/eon-next-v2/commit/793763be190db0a4bf60a1bd7bfe47a45592ae8e)), closes [#61](https://github.com/monsagri/eon-next-v2/issues/61)
* **statistics:** optionally include standing charges in costs ([#24](https://github.com/monsagri/eon-next-v2/issues/24)) ([914337a](https://github.com/monsagri/eon-next-v2/commit/914337a495f7d1e9e433b8fbf25f3d553fc879f8))
* **statistics:** rolling live window re-spliced every poll ([3690b46](https://github.com/monsagri/eon-next-v2/commit/3690b463dad00037bb42592b8a62c3116ad151d2))
* **tariffs:** look up the price in force at any past hour ([#22](https://github.com/monsagri/eon-next-v2/issues/22)) ([79ff4af](https://github.com/monsagri/eon-next-v2/commit/79ff4af1d85de1d8c926a6ea4a7a6fbf5932932e))


### Bug Fixes

* add 30-second request timeout to API session ([b6d3a83](https://github.com/monsagri/eon-next-v2/commit/b6d3a83271873dd089c71f7fbaa9c5da55e0211e))
* address automated review findings for phase 2b ([5439105](https://github.com/monsagri/eon-next-v2/commit/54391053445bf93168b0c3dd960847e8d46b8b69))
* auth retry behaviour and networking issues ([#22](https://github.com/monsagri/eon-next-v2/issues/22)) ([8d9dd57](https://github.com/monsagri/eon-next-v2/commit/8d9dd57a863574797fb530eb6eb59267e0c3cb6c))
* **auth:** fall back to the API key when the refresh token is rejected ([946452a](https://github.com/monsagri/eon-next-v2/commit/946452aa3e0c922c66cb2e8ecbd577b7274dacfb))
* **auth:** note the existing API key can be reused on re-auth ([e585f2c](https://github.com/monsagri/eon-next-v2/commit/e585f2c09882c54a0bdfbff9ae8e3066e056b983))
* **auth:** refresh-and-retry once on 401 instead of forcing re-auth ([94448ff](https://github.com/monsagri/eon-next-v2/commit/94448ff4e39385394ce596fa7cf2aec6a59423d0))
* **backfill:** close statistics double-count and read-after-write; dedupe export sensors ([97ae8f3](https://github.com/monsagri/eon-next-v2/commit/97ae8f355a73af66d59d4e970ad357770a58ffb3))
* **backfill:** don't drop the first day of each daily chunk ([#44](https://github.com/monsagri/eon-next-v2/issues/44)) ([e2ff70e](https://github.com/monsagri/eon-next-v2/commit/e2ff70e67d24ce90cb39e755221b705ab81a9e8d))
* **backfill:** import history without suspending live statistics ([3ffb303](https://github.com/monsagri/eon-next-v2/commit/3ffb303bd4c1715cfa84c91244a3da1d0aed3305))
* **backfill:** reprice cost once a meter's backfill completes, not per chunk ([#54](https://github.com/monsagri/eon-next-v2/issues/54)) ([535e939](https://github.com/monsagri/eon-next-v2/commit/535e939c732cffc18692cfd96f424e35b8eea9a4)), closes [#53](https://github.com/monsagri/eon-next-v2/issues/53)
* **backfill:** stop permanent history holes and today double-counting ([35cea11](https://github.com/monsagri/eon-next-v2/commit/35cea11d6673b3e295e43ed3c3b6bf235297223a))
* **coordinator:** address PR review feedback for tariff fallback ([d7238c3](https://github.com/monsagri/eon-next-v2/commit/d7238c326e5fb098525dfbdb2731ee975df27437))
* **coordinator:** address review feedback for daily consumption aggregation ([102b862](https://github.com/monsagri/eon-next-v2/commit/102b86268bc312f692e13f9c3b0b0bd604320bb2))
* **coordinator:** derive unit rate, standing charge, and previous-day cost from tariff data ([c5047ef](https://github.com/monsagri/eon-next-v2/commit/c5047efa84f418ba6bbda2a2a9f5ff57896943f6))
* **coordinator:** diagnose missing same-day half-hourly consumption ([95aaca4](https://github.com/monsagri/eon-next-v2/commit/95aaca4757de62d205cfcd790d9a9eed3060611c))
* **coordinator:** fix daily consumption and previous-day cost showing unknown ([bbba961](https://github.com/monsagri/eon-next-v2/commit/bbba961f030ae3cf2a256ea1a3d1c3c9652684b1))
* correct entity registry test config_entry argument ([5e6f43d](https://github.com/monsagri/eon-next-v2/commit/5e6f43dd25709a1c2cde844638f3aef2c3c00260))
* correct GraphQL query shapes for gas tariffs and remove defunct consumptionDataByMpxn ([#33](https://github.com/monsagri/eon-next-v2/issues/33)) ([4a6fc6a](https://github.com/monsagri/eon-next-v2/commit/4a6fc6affb74f494981f108308c73e3d8e91ac3c))
* **cost-tracker:** debounce storage writes on tracked-entity updates ([689f586](https://github.com/monsagri/eon-next-v2/commit/689f586b21b9791c1da444f17c1ad7783f504da4))
* **dashboard:** count a finished meter as 100% backfill progress ([9ca6528](https://github.com/monsagri/eon-next-v2/commit/9ca65283cd1cab343df1780c9f91dfe3d88d9733))
* **dashboard:** decorate every day with hourly data, not just the live window ([82de400](https://github.com/monsagri/eon-next-v2/commit/82de400dfcc29e6bb07376f51066afc5b5c971eb))
* **dashboard:** keep off-peak hero rate text white, colour only the border ([c9c1804](https://github.com/monsagri/eon-next-v2/commit/c9c1804e77e71699cbac84a545747198b5c951ff))
* **dashboard:** price month-to-date with the time-of-use split ([#42](https://github.com/monsagri/eon-next-v2/issues/42)) ([b44277e](https://github.com/monsagri/eon-next-v2/commit/b44277eea3bd842e0d3fd3831175e86d124d0db4))
* drop invalid state_class from CurrentUnitRateSensor ([249e3c3](https://github.com/monsagri/eon-next-v2/commit/249e3c32e38ab26daf4f96ff931565a3c5ecf6ad))
* enable dashboard panel and cards by default on fresh install ([#29](https://github.com/monsagri/eon-next-v2/issues/29)) ([d9c5a0e](https://github.com/monsagri/eon-next-v2/commit/d9c5a0ee4c4f4e9c32597da28c2571f8bc0ac902))
* **frontend:** bump pinned Node.js to 24.22.3 for security fixes ([19d4dd2](https://github.com/monsagri/eon-next-v2/commit/19d4dd2bbc9286b52da3051f1ccc58d778c6b78a))
* **frontend:** improve diagnostics and version/schedule states ([954dc8a](https://github.com/monsagri/eon-next-v2/commit/954dc8af2476efec2737555318c5b1c6e73fad2e))
* **frontend:** render dense charts, stop page overflow, shade no-data days ([8c1c535](https://github.com/monsagri/eon-next-v2/commit/8c1c5350bddec76e5301bdaddd7413a4311deab9))
* **frontend:** resolve dashboard panel layout and chart styling issues ([658df6a](https://github.com/monsagri/eon-next-v2/commit/658df6a01e8b2001d27ce65e38b9501b35aefb44))
* **gas:** convert m³ consumption to kWh ([#19](https://github.com/monsagri/eon-next-v2/issues/19)) ([a8dd7d5](https://github.com/monsagri/eon-next-v2/commit/a8dd7d53fdd316e8f70179223979763ad32b1490))
* harden integration tests and add missing type annotations ([#12](https://github.com/monsagri/eon-next-v2/issues/12)) ([3a9ea7b](https://github.com/monsagri/eon-next-v2/commit/3a9ea7bd40880ca8963ea13f2d5a0ae3be16edd5))
* **manifest:** attribute the integration to the fork owner ([0cada5f](https://github.com/monsagri/eon-next-v2/commit/0cada5f66863d83d2e3b4d0cb12cfba4f61d4085))
* **meters:** skip inactive meters so replaced meters disappear ([#53](https://github.com/monsagri/eon-next-v2/issues/53)) ([9b48b78](https://github.com/monsagri/eon-next-v2/commit/9b48b78b820ec5e251c8f4181eaa94acb57c62f4))
* **overview:** project month spend from days with data, not calendar days ([#56](https://github.com/monsagri/eon-next-v2/issues/56)) ([df9abb7](https://github.com/monsagri/eon-next-v2/commit/df9abb7908d6b65798f1e0b4d5572fbeb0d04198)), closes [#55](https://github.com/monsagri/eon-next-v2/issues/55)
* **overview:** show 'X days of readings' using usageDays in hero-sub ([b5233f9](https://github.com/monsagri/eon-next-v2/commit/b5233f9e5034d349f36432ef553718353537ba47))
* **overview:** use data-day run-rate for 'per day' figure in hero-sub ([d48fb6e](https://github.com/monsagri/eon-next-v2/commit/d48fb6e3379c73d47669033e3d5d0f0be0511cba))
* **panel:** add sidebar toggle so the dashboard isn't a dead end on iOS ([#54](https://github.com/monsagri/eon-next-v2/issues/54)) ([08e3fbb](https://github.com/monsagri/eon-next-v2/commit/08e3fbbf75898d7440a45df3338b31eb88ba1c3a))
* **panel:** guard static path registration against duplicate aiohttp routes ([#39](https://github.com/monsagri/eon-next-v2/issues/39)) ([9e51ea2](https://github.com/monsagri/eon-next-v2/commit/9e51ea2ca2c26eb94a1b1eb7b2109c7e04f92c83))
* **panel:** stop WebSocket request storm on panel load ([21a0115](https://github.com/monsagri/eon-next-v2/commit/21a01151b6f28430fcf147d3d2d35f7990a3bf28))
* preserve auth tokens on transient network errors ([#19](https://github.com/monsagri/eon-next-v2/issues/19)) ([97f0f9a](https://github.com/monsagri/eon-next-v2/commit/97f0f9ab96bacc14084f1002c823af3a208c319d))
* **prices:** resolve payment method per agreement, not globally from active tariff ([0b93ba1](https://github.com/monsagri/eon-next-v2/commit/0b93ba187dc011fbb865e67994c2f31028b5458e))
* **prices:** treat null valid_from as agreement start in _periods ([71c6673](https://github.com/monsagri/eon-next-v2/commit/71c667313e5ce67fef53f49dee70cfa7fa98ac10))
* reload entry only on options change to stop refresh-token reload loop ([1dbf23c](https://github.com/monsagri/eon-next-v2/commit/1dbf23c3c7ec19fe5e4492bac20f60a19949e8ab))
* resolve post-fork entities always showing unknown values ([b08301b](https://github.com/monsagri/eon-next-v2/commit/b08301bff001051f94228a11ae64a6892c832e8c))
* resolve remaining medium/low code-review findings ([c46ef9f](https://github.com/monsagri/eon-next-v2/commit/c46ef9f8328ca8c2fa69746aee847a41fbe856b8))
* revert auth retry and IPv4 fallback that caused connection failures ([b88cc1c](https://github.com/monsagri/eon-next-v2/commit/b88cc1c209e9f7cbe409b4e9989cc8bc88e7e9cc))
* revert auth retry and IPv4 fallback that caused connection failures ([ff28570](https://github.com/monsagri/eon-next-v2/commit/ff2857016aec8433408a5d8b3f92a5af501e2635))
* revert manual CHANGELOG entry — release-please generates it ([dd1ed3c](https://github.com/monsagri/eon-next-v2/commit/dd1ed3c4285c67c08309045bbaf0a0961492b163))
* **sensor:** correct invalid device-class/state-class combinations ([5497fe9](https://github.com/monsagri/eon-next-v2/commit/5497fe9ebd99008a1ffb8ba525cb0ccb65dc1e85))
* **setup:** map setup errors to re-auth/retry and never leak the session ([f30af97](https://github.com/monsagri/eon-next-v2/commit/f30af97b47ac9011df9522b98e96f71d3e0094ac))
* **statistics:** don't block startup on the recorder ([#20](https://github.com/monsagri/eon-next-v2/issues/20)) ([ae3bb71](https://github.com/monsagri/eon-next-v2/commit/ae3bb7114bcf10dadf39e0c219b3829248143d78))
* **statistics:** skip import when last-stat lookup fails ([a1195d4](https://github.com/monsagri/eon-next-v2/commit/a1195d4ebe40288e5410558f47bc1525fe104474))
* **tariff:** fall back to pattern when no schedule window is current ([173b53a](https://github.com/monsagri/eon-next-v2/commit/173b53a16eca4481dc63da92cc24b022b3ae0ea0))
* **tariff:** hold last-good day rates through transient gaps; drop startup retry ([#52](https://github.com/monsagri/eon-next-v2/issues/52)) ([417afaf](https://github.com/monsagri/eon-next-v2/commit/417afaf09b06b3a8ac7f56316c37c1a3975dcc02))
* **tariff:** keep peak/off-peak split stable across day rollover ([f023774](https://github.com/monsagri/eon-next-v2/commit/f02377404b543ec842b25ee8d66fbbf195291994))
* **tariff:** price time-of-use tariffs by current window, not the mean ([670a292](https://github.com/monsagri/eon-next-v2/commit/670a292827ba90423eee08dc2d4ee872f07ba34f))
* **tariff:** show off-peak/peak window times at startup even before rates load ([#50](https://github.com/monsagri/eon-next-v2/issues/50)) ([c4c1462](https://github.com/monsagri/eon-next-v2/commit/c4c1462bac89eb3b32c3bd2f16885a71fb4e3add)), closes [#47](https://github.com/monsagri/eon-next-v2/issues/47)
* **tariff:** show peak/off-peak windows at startup and retry a missing rate schedule ([#48](https://github.com/monsagri/eon-next-v2/issues/48)) ([147fbb9](https://github.com/monsagri/eon-next-v2/commit/147fbb9a526ced3d96fe3c99b0fa8925a390ebd5)), closes [#47](https://github.com/monsagri/eon-next-v2/issues/47)
* use state class `total` for monetary sensors ([8cadab5](https://github.com/monsagri/eon-next-v2/commit/8cadab5f3a0861aeb781797480b0efaf0b573562))
* **websocket:** cover ev/backfill commands and stabilize ordering ([0df57a2](https://github.com/monsagri/eon-next-v2/commit/0df57a27de895b2671cd15329ad398694e90422f))
* widen cost fallback gate and add test coverage ([7ac4563](https://github.com/monsagri/eon-next-v2/commit/7ac45635cbb9f1ac8aadee4d079190baa53e622d))

## [2.7.1](https://github.com/TobySmithRM/eon-next-v2/compare/v2.7.0...v2.7.1) (2026-12-14)

**Three bug fixes** — no new features, no breaking changes, no migration needed.

### Historical costs go to £0.00 after switching to a fixed-rate tariff

If you moved from a variable tariff (such as Next Flex) to a fixed-rate product like **Next Smart Saver**, your pre-switch electricity and gas costs would appear as £0.00 in the Energy Dashboard, even though the usage readings were correct.

The cause: fixed-rate tariffs publish their rates without a payment-method label (Direct Debit, pay-on-bill, etc.), and the integration was applying that "no label" rule globally to your entire history, silently excluding all historical Direct Debit rates.

The fix resolves the payment method separately for each tariff agreement — your Smart Saver period uses its single rate directly, and your historical Next Flex period still picks the correct Direct Debit rate. No manual backfill is needed: on the next HA restart after updating, the integration automatically reprices all stored consumption.

Thanks to [@nyitrai87](https://github.com/nyitrai87) for the detailed report and exact API payloads that made this straightforward to diagnose.

### "Per day" figure in the overview card was understated

The **"about £X a day"** line under the month-to-date total was dividing by calendar days, but E.ON's usage data typically lags 1–2 days. So on day 14 of the month with only 11 days of confirmed readings, the figure was based on 11 days of usage spread over 14 — reading lower than your real daily rate.

The figure now uses the same run-rate logic as the month projection: usage is averaged over confirmed reading days, with the daily standing charge added separately.

### "X days in" relabelled to "X days of readings"

Alongside the per-day rate fix, the label now reads **"X days of readings"** and counts only the days E.ON has confirmed data for — making clear that the figures reflect actual readings, not the full calendar span.


## [2.7.0](https://github.com/TobySmithRM/eon-next-v2/compare/v2.6.0...v2.7.0) (2026-12-11)


### Features

* **statistics:** add gas cost statistic (parity with electricity) ([793763b](https://github.com/TobySmithRM/eon-next-v2/commit/793763be190db0a4bf60a1bd7bfe47a45592ae8e)), closes [#61](https://github.com/TobySmithRM/eon-next-v2/issues/61)


### Bug Fixes

* **prices:** treat null valid_from as agreement start in _periods ([71c6673](https://github.com/TobySmithRM/eon-next-v2/commit/71c667313e5ce67fef53f49dee70cfa7fa98ac10))

## [2.6.0](https://github.com/TobySmithRM/eon-next-v2/compare/v2.5.0...v2.6.0) (2026-12-02)


### Features

* **dashboard:** split the 1-year chart into peak/off-peak per month ([#39](https://github.com/TobySmithRM/eon-next-v2/issues/39)) ([40bf125](https://github.com/TobySmithRM/eon-next-v2/commit/40bf1255dc243601129d17d31564c33625df6d69)), closes [#36](https://github.com/TobySmithRM/eon-next-v2/issues/36)
* **overview:** show off-peak/peak hours on the tariff card, unify standing colour ([#40](https://github.com/TobySmithRM/eon-next-v2/issues/40)) ([07629cb](https://github.com/TobySmithRM/eon-next-v2/commit/07629cb68ae074808d204955df91780539d9fcb5))
* **overview:** show peak/off-peak electricity rates on fuel + tariff cards ([#37](https://github.com/TobySmithRM/eon-next-v2/issues/37)) ([fa09ef7](https://github.com/TobySmithRM/eon-next-v2/commit/fa09ef7e57673b7ca89d4b36eb98cbdfb681814b)), closes [#35](https://github.com/TobySmithRM/eon-next-v2/issues/35)


### Bug Fixes

* **backfill:** don't drop the first day of each daily chunk ([#44](https://github.com/TobySmithRM/eon-next-v2/issues/44)) ([e2ff70e](https://github.com/TobySmithRM/eon-next-v2/commit/e2ff70e67d24ce90cb39e755221b705ab81a9e8d))
* **backfill:** reprice cost once a meter's backfill completes, not per chunk ([#54](https://github.com/TobySmithRM/eon-next-v2/issues/54)) ([535e939](https://github.com/TobySmithRM/eon-next-v2/commit/535e939c732cffc18692cfd96f424e35b8eea9a4)), closes [#53](https://github.com/TobySmithRM/eon-next-v2/issues/53)
* **dashboard:** price month-to-date with the time-of-use split ([#42](https://github.com/TobySmithRM/eon-next-v2/issues/42)) ([b44277e](https://github.com/TobySmithRM/eon-next-v2/commit/b44277eea3bd842e0d3fd3831175e86d124d0db4))
* **overview:** project month spend from days with data, not calendar days ([#56](https://github.com/TobySmithRM/eon-next-v2/issues/56)) ([df9abb7](https://github.com/TobySmithRM/eon-next-v2/commit/df9abb7908d6b65798f1e0b4d5572fbeb0d04198)), closes [#55](https://github.com/TobySmithRM/eon-next-v2/issues/55)
* **tariff:** hold last-good day rates through transient gaps; drop startup retry ([#52](https://github.com/TobySmithRM/eon-next-v2/issues/52)) ([417afaf](https://github.com/TobySmithRM/eon-next-v2/commit/417afaf09b06b3a8ac7f56316c37c1a3975dcc02))
* **tariff:** show off-peak/peak window times at startup even before rates load ([#50](https://github.com/TobySmithRM/eon-next-v2/issues/50)) ([c4c1462](https://github.com/TobySmithRM/eon-next-v2/commit/c4c1462bac89eb3b32c3bd2f16885a71fb4e3add)), closes [#47](https://github.com/TobySmithRM/eon-next-v2/issues/47)
* **tariff:** show peak/off-peak windows at startup and retry a missing rate schedule ([#48](https://github.com/TobySmithRM/eon-next-v2/issues/48)) ([147fbb9](https://github.com/TobySmithRM/eon-next-v2/commit/147fbb9a526ced3d96fe3c99b0fa8925a390ebd5)), closes [#47](https://github.com/TobySmithRM/eon-next-v2/issues/47)

## [2.5.0](https://github.com/TobySmithRM/eon-next-v2/compare/v2.4.0...v2.5.0) (2026-11-23)


### Features

* **Peak/off-peak history for time-of-use tariffs.** The historical backfill now imports **half-hourly** data for time-of-use meters (e.g. NEXT Drive), so *past* days — not just the last few — split into **off-peak vs peak** usage and cost on the dashboard charts. Flat-rate meters are unaffected and keep the lighter daily backfill. Where E.ON has no half-hourly data for an older period, those days fall back to a daily total automatically. ([#32](https://github.com/TobySmithRM/eon-next-v2/issues/32), [5f4c9ca](https://github.com/TobySmithRM/eon-next-v2/commit/5f4c9ca71b269df69dc00fd94fe76ce399b9d6ca))


### Upgrade notes

* Only **electricity** benefits from this — gas and any flat-rate meters aren't time-of-use, so there's nothing to rebuild for them. To re-split your existing **electricity** history *without* re-doing gas, re-run just that one fuel: **Settings → Devices & Services → Eon Next → Configure**, make sure **Clear and rebuild statistics** is on, then turn **Backfill electricity meters** *off* and save, and turn it back *on* and save. Re-including a fuel resets only its own meters, so electricity re-clears and refetches at half-hourly resolution while **gas is left exactly as it is**. This is heavier than a daily backfill, so it fills in gradually in the background. New installs get the split automatically as history imports.

## [2.4.0](https://github.com/TobySmithRM/eon-next-v2/compare/v2.3.3...v2.4.0) (2026-11-19)

This release brings **true historic-rate costing** to the Energy Dashboard, more accurate **gas** figures, and **per-fuel backfill** control — most of it built on contributions from [@miquez](https://github.com/miquez).

- **Historic cost statistics (£) on the Energy Dashboard.** New cost statistics price your usage at the unit rate that was actually in force at the time — including time-of-use tariffs — instead of applying today's rate to past usage ([#22](https://github.com/TobySmithRM/eon-next-v2/issues/22), [#23](https://github.com/TobySmithRM/eon-next-v2/issues/23)). Standing charges can optionally be folded into the cost ([#24](https://github.com/TobySmithRM/eon-next-v2/issues/24)), and the dashboard peak/off-peak split now prices from the same historic rates, so the two always agree. For those on full-day tariffs, there is no need to re-import historic data - you have all you need already. For those on on/off-peak 'time of use' tariffs, the hourly energy data exists from when you first installed the integration, so no need for longer backfill there either.
- **More accurate gas.** Gas from m³ meters is now converted to kWh. Smart gas meters that report in cubic metres were previously stored as kWh, making gas consumption, cost and the Energy Dashboard roughly 11× too low. New data is now correct automatically. However, gas statistics already imported in m³ are not re‑converted on their own — the backfill keeps a per‑meter cursor and won't re‑fetch finished days — so you may see a step in the gas Energy Dashboard (old m³ values next to new kWh ones). To fix the history, re‑run the gas backfill on its own: Settings → Devices & Services → Eon Next → Configure, turn Backfill gas meters off and save, then turn it back on (with "Clear and rebuild statistics" enabled). This rebuilds gas in kWh and leaves electricity untouched. See Historical backfill → Per‑fuel control. ([#19](https://github.com/TobySmithRM/eon-next-v2/issues/19)), and the calorific value used for that conversion is configurable ([#21](https://github.com/TobySmithRM/eon-next-v2/issues/21)).
- **Per-fuel backfill control.** Dedicated include switches let you backfill — or re-run — one fuel's history independently of the other.
- **Steadier startup.** Statistics import no longer blocks Home Assistant startup while waiting on the recorder ([#20](https://github.com/TobySmithRM/eon-next-v2/issues/20)).

### New Contributors

* [@miquez](https://github.com/miquez) made their first contributions 🎉 — [#19](https://github.com/TobySmithRM/eon-next-v2/issues/19), [#20](https://github.com/TobySmithRM/eon-next-v2/issues/20), [#21](https://github.com/TobySmithRM/eon-next-v2/issues/21), [#22](https://github.com/TobySmithRM/eon-next-v2/issues/22), [#23](https://github.com/TobySmithRM/eon-next-v2/issues/23), [#24](https://github.com/TobySmithRM/eon-next-v2/issues/24)

### Features

* **backfill:** per-fuel include switches with re-run-one-fuel support ([eb9b48e](https://github.com/TobySmithRM/eon-next-v2/commit/eb9b48eff0468b18c043218608b185fef5ad642c))
* **dashboard:** price peak/off-peak split at true-historic rates ([a9759e2](https://github.com/TobySmithRM/eon-next-v2/commit/a9759e201a116f2ffcafd1d03d22f4317856bea9))
* **gas:** make the calorific value configurable ([#21](https://github.com/TobySmithRM/eon-next-v2/issues/21)) ([64c9533](https://github.com/TobySmithRM/eon-next-v2/commit/64c9533252d8d0ec6860d550e188c9a03be444a9))
* **statistics:** add cost statistics priced at historic unit rates ([#23](https://github.com/TobySmithRM/eon-next-v2/issues/23)) ([72e44bd](https://github.com/TobySmithRM/eon-next-v2/commit/72e44bdecc195eb0a564fda2bffe985c10c61052))
* **statistics:** optionally include standing charges in costs ([#24](https://github.com/TobySmithRM/eon-next-v2/issues/24)) ([914337a](https://github.com/TobySmithRM/eon-next-v2/commit/914337a495f7d1e9e433b8fbf25f3d553fc879f8))
* **tariffs:** look up the price in force at any past hour ([#22](https://github.com/TobySmithRM/eon-next-v2/issues/22)) ([79ff4af](https://github.com/TobySmithRM/eon-next-v2/commit/79ff4af1d85de1d8c926a6ea4a7a6fbf5932932e))


### Bug Fixes

* **gas:** convert m³ consumption to kWh ([#19](https://github.com/TobySmithRM/eon-next-v2/issues/19)) ([a8dd7d5](https://github.com/TobySmithRM/eon-next-v2/commit/a8dd7d53fdd316e8f70179223979763ad32b1490))
* **statistics:** don't block startup on the recorder ([#20](https://github.com/TobySmithRM/eon-next-v2/issues/20)) ([ae3bb71](https://github.com/TobySmithRM/eon-next-v2/commit/ae3bb7114bcf10dadf39e0c219b3829248143d78))

## [2.3.3](https://github.com/TobySmithRM/eon-next-v2/compare/v2.3.2...v2.3.3) (2026-11-13)


### Bug Fixes

* **frontend:** bump pinned Node.js to 24.22.3 for security fixes ([19d4dd2](https://github.com/TobySmithRM/eon-next-v2/commit/19d4dd2bbc9286b52da3051f1ccc58d778c6b78a))

## [2.3.2](https://github.com/TobySmithRM/eon-next-v2/compare/v2.3.1...v2.3.2) (2026-11-06)


### Bug Fixes

* **manifest:** attribute the integration to the fork owner ([0cada5f](https://github.com/TobySmithRM/eon-next-v2/commit/0cada5f66863d83d2e3b4d0cb12cfba4f61d4085))

## [2.3.1](https://github.com/TobySmithRM/eon-next-v2/compare/v2.3.0...v2.3.1) (2026-11-01)


### Bug Fixes

* **auth:** fall back to the API key when the refresh token is rejected ([946452a](https://github.com/TobySmithRM/eon-next-v2/commit/946452aa3e0c922c66cb2e8ecbd577b7274dacfb))
* **auth:** note the existing API key can be reused on re-auth ([e585f2c](https://github.com/TobySmithRM/eon-next-v2/commit/e585f2c09882c54a0bdfbff9ae8e3066e056b983))
* **dashboard:** keep off-peak hero rate text white, colour only the border ([c9c1804](https://github.com/TobySmithRM/eon-next-v2/commit/c9c1804e77e71699cbac84a545747198b5c951ff))

## [2.3.0](https://github.com/TobySmithRM/eon-next-v2/compare/v2.2.1...v2.3.0) (2026-10-30)


### Features

* **dashboard:** show peak and off-peak unit rates on the tariff hero ([a2fc11b](https://github.com/TobySmithRM/eon-next-v2/commit/a2fc11b0e2b76fa5a1bb1d32e2b6764dcc0101e1))


### Bug Fixes

* **dashboard:** count a finished meter as 100% backfill progress ([9ca6528](https://github.com/TobySmithRM/eon-next-v2/commit/9ca65283cd1cab343df1780c9f91dfe3d88d9733))

## [2.2.1](https://github.com/TobySmithRM/eon-next-v2/compare/v2.2.0...v2.2.1) (2026-10-29)


### Bug Fixes

* **dashboard:** decorate every day with hourly data, not just the live window ([82de400](https://github.com/TobySmithRM/eon-next-v2/commit/82de400dfcc29e6bb07376f51066afc5b5c971eb))

## [2.2.0](https://github.com/TobySmithRM/eon-next-v2/compare/v2.1.0...v2.2.0) (2026-10-29)


### Features

* **dashboard:** weight backfill progress by days across meters ([e338c00](https://github.com/TobySmithRM/eon-next-v2/commit/e338c0003f1ecfd15da75265524b2c8d1c2c6a69))


### Bug Fixes

* **tariff:** keep peak/off-peak split stable across day rollover ([f023774](https://github.com/TobySmithRM/eon-next-v2/commit/f02377404b543ec842b25ee8d66fbbf195291994))

## [2.1.0](https://github.com/TobySmithRM/eon-next-v2/compare/v2.0.0...v2.1.0) (2026-10-28)


### Features

* **dashboard:** split the electricity daily-cost chart into off-peak vs peak usage for time-of-use tariffs, with an off-peak-vs-peak kWh and spend summary. Applies to recent days that have half-hourly data; older daily-only days render as a single usage segment. Costs use the current rate windows (consistent with the existing current-rates basis).
* **websocket:** `consumption_history` entries now carry an optional peak/off-peak breakdown (`split_available`, `peak_kwh`, `offpeak_kwh`, `peak_cost`, `offpeak_cost`).

## [2.0.0](https://github.com/TobySmithRM/eon-next-v2/compare/v1.10.0...v2.0.0) (2026-10-27)


### ⚠ BREAKING CHANGES

* **auth:** Email/password login has been removed. E.ON's Kraken API no longer
  accepts password authentication, so the integration now requires a per-account
  API key (`sk_live_…`). Existing entries will prompt for re-authentication;
  enter an API key to restore updates. See [API_KEY.md](API_KEY.md) for how to
  generate one. Any password previously stored in the config entry is scrubbed
  on re-auth.


### Features

* **auth:** add API key login and require it for new and re-authenticated entries
* **auth:** redact credentials, tokens, and emails from all log output
* **statistics:** import live consumption via a rolling window that is re-spliced every poll, so late-arriving and partial hours are corrected instead of being stuck until a backfill catch-up


### Bug Fixes

* **api:** request half-hourly consumption without `group_by` (E.ON rejects `group_by=half_hour` with HTTP 400) and fetch the live window via `period_from`
* **statistics:** supersede stale daily buckets with real hourly data instead of double-counting them
* **coordinator:** diagnose missing same-day half-hourly consumption with a one-off per-run probe

## [1.10.0](https://github.com/monsagri/eon-next-v2/compare/v1.9.3...v1.10.0) (2026-07-11)


### Features

* **frontend:** adopt the lightning-bolt brand mark in the panel ([7d77636](https://github.com/monsagri/eon-next-v2/commit/7d776362ef7357f5580d0a489b8b2f0fb0edf79a))
* **frontend:** open the HA sidebar from the brand logo ([5eb2a74](https://github.com/monsagri/eon-next-v2/commit/5eb2a74e9989ece56099fc3de07bb4ac9f7b4dfa))
* **frontend:** redesign dashboard panel as a multi-page app ([9567c90](https://github.com/monsagri/eon-next-v2/commit/9567c9011ebb391221976ae7674065532778e1ee))


### Bug Fixes

* **frontend:** render dense charts, stop page overflow, shade no-data days ([8c1c535](https://github.com/monsagri/eon-next-v2/commit/8c1c5350bddec76e5301bdaddd7413a4311deab9))
* **frontend:** resolve dashboard panel layout and chart styling issues ([658df6a](https://github.com/monsagri/eon-next-v2/commit/658df6a01e8b2001d27ce65e38b9501b35aefb44))

## [1.9.3](https://github.com/monsagri/eon-next-v2/compare/v1.9.2...v1.9.3) (2026-07-09)


### Bug Fixes

* **tariff:** fall back to pattern when no schedule window is current ([173b53a](https://github.com/monsagri/eon-next-v2/commit/173b53a16eca4481dc63da92cc24b022b3ae0ea0))

## [1.9.2](https://github.com/monsagri/eon-next-v2/compare/v1.9.1...v1.9.2) (2026-07-08)


### Bug Fixes

* **panel:** stop WebSocket request storm on panel load ([21a0115](https://github.com/monsagri/eon-next-v2/commit/21a01151b6f28430fcf147d3d2d35f7990a3bf28))

## [1.9.1](https://github.com/monsagri/eon-next-v2/compare/v1.9.0...v1.9.1) (2026-07-08)


### Bug Fixes

* **auth:** refresh-and-retry once on 401 instead of forcing re-auth ([94448ff](https://github.com/monsagri/eon-next-v2/commit/94448ff4e39385394ce596fa7cf2aec6a59423d0))
* **backfill:** close statistics double-count and read-after-write; dedupe export sensors ([97ae8f3](https://github.com/monsagri/eon-next-v2/commit/97ae8f355a73af66d59d4e970ad357770a58ffb3))
* **backfill:** import history without suspending live statistics ([3ffb303](https://github.com/monsagri/eon-next-v2/commit/3ffb303bd4c1715cfa84c91244a3da1d0aed3305))
* **backfill:** stop permanent history holes and today double-counting ([35cea11](https://github.com/monsagri/eon-next-v2/commit/35cea11d6673b3e295e43ed3c3b6bf235297223a))
* **cost-tracker:** debounce storage writes on tracked-entity updates ([689f586](https://github.com/monsagri/eon-next-v2/commit/689f586b21b9791c1da444f17c1ad7783f504da4))
* **meters:** skip inactive meters so replaced meters disappear ([#53](https://github.com/monsagri/eon-next-v2/issues/53)) ([9b48b78](https://github.com/monsagri/eon-next-v2/commit/9b48b78b820ec5e251c8f4181eaa94acb57c62f4))
* **panel:** add sidebar toggle so the dashboard isn't a dead end on iOS ([#54](https://github.com/monsagri/eon-next-v2/issues/54)) ([08e3fbb](https://github.com/monsagri/eon-next-v2/commit/08e3fbbf75898d7440a45df3338b31eb88ba1c3a))
* reload entry only on options change to stop refresh-token reload loop ([1dbf23c](https://github.com/monsagri/eon-next-v2/commit/1dbf23c3c7ec19fe5e4492bac20f60a19949e8ab))
* resolve remaining medium/low code-review findings ([c46ef9f](https://github.com/monsagri/eon-next-v2/commit/c46ef9f8328ca8c2fa69746aee847a41fbe856b8))
* **sensor:** correct invalid device-class/state-class combinations ([5497fe9](https://github.com/monsagri/eon-next-v2/commit/5497fe9ebd99008a1ffb8ba525cb0ccb65dc1e85))
* **setup:** map setup errors to re-auth/retry and never leak the session ([f30af97](https://github.com/monsagri/eon-next-v2/commit/f30af97b47ac9011df9522b98e96f71d3e0094ac))
* **statistics:** skip import when last-stat lookup fails ([a1195d4](https://github.com/monsagri/eon-next-v2/commit/a1195d4ebe40288e5410558f47bc1525fe104474))
* **tariff:** price time-of-use tariffs by current window, not the mean ([670a292](https://github.com/monsagri/eon-next-v2/commit/670a292827ba90423eee08dc2d4ee872f07ba34f))

## [1.9.0](https://github.com/monsagri/eon-next-v2/compare/v1.8.2...v1.9.0) (2026-03-02)


### Features

* **frontend:** add cost breakdown pie chart card with day/week/month views ([#50](https://github.com/monsagri/eon-next-v2/issues/50)) ([4e7ef94](https://github.com/monsagri/eon-next-v2/commit/4e7ef940115c5925b2a4edf929959a931a82bdbe))
* implement A1-A3 phase 2 architectural prerequisites ([#48](https://github.com/monsagri/eon-next-v2/issues/48)) ([6209496](https://github.com/monsagri/eon-next-v2/commit/6209496e349ab99e82746481ecae2b78ce58fd18))
* implement phase 2A tariff-aware sensors ([#51](https://github.com/monsagri/eon-next-v2/issues/51)) ([499c429](https://github.com/monsagri/eon-next-v2/commit/499c4298b73035f08cca507662e4ad9141a451e1))
* implement phase 2b cost trackers, services, and dashboard breakdown ([1140db9](https://github.com/monsagri/eon-next-v2/commit/1140db9c84bc9be12225b74625c25826a8a4cc5d))


### Bug Fixes

* address automated review findings for phase 2b ([5439105](https://github.com/monsagri/eon-next-v2/commit/54391053445bf93168b0c3dd960847e8d46b8b69))
* correct entity registry test config_entry argument ([5e6f43d](https://github.com/monsagri/eon-next-v2/commit/5e6f43dd25709a1c2cde844638f3aef2c3c00260))

## [Unreleased]

### Features

* **sensor:** add previous and next unit rate sensors for tariff-aware automations (Phase 2A)
* **binary_sensor:** add off-peak binary sensor for time-of-use tariff automation triggers
* **event:** add current day rates event entity with today's full rate schedule
* **sensor:** add export unit rate and export daily consumption sensors for solar/export meters
* **sensor:** add previous day consumption and account balance sensors (Phase 2B)
* **sensor/services:** add cost tracker entities with persistent storage and management services (`add_cost_tracker`, `reset_cost_tracker`, `update_cost_tracker`)
* **frontend:** extend cost breakdown with default cost-tracker visualization (tracked vs untracked usage today + per-tracker list)
* add tariff rate calculation helpers with API schedule and pattern registry fallback
* **frontend:** add cost breakdown pie chart card with day/week/month views
* **frontend:** add time-range picker for consumption charts (7d / 30d / 90d / 1y) with adaptive date labels
* **frontend:** add month-to-date running cost total to the cost view
* **frontend:** add visual config editors for all Lovelace cards (meter, summary, EV)
* **frontend:** improve chart tooltips with styled backgrounds, formatted values, and dark-mode support
* **frontend:** add ARIA roles and labels across panel, charts, and range picker for accessibility
* **websocket:** extend `eon_next/consumption_history` max day range from 30 to 365

### Bug Fixes

* **coordinator:** derive unit rate, standing charge, and previous-day cost from tariff agreement data when the defunct daily-costs endpoint returns nothing
* **frontend:** remove build-time version stamp that drifted from release-please managed version - the backend version badge is now the single source of truth

## [1.8.2](https://github.com/monsagri/eon-next-v2/compare/v1.8.1...v1.8.2) (2026-02-28)


### Bug Fixes

* **coordinator:** address review feedback for daily consumption aggregation ([102b862](https://github.com/monsagri/eon-next-v2/commit/102b86268bc312f692e13f9c3b0b0bd604320bb2))
* **coordinator:** fix daily consumption and previous-day cost showing unknown ([bbba961](https://github.com/monsagri/eon-next-v2/commit/bbba961f030ae3cf2a256ea1a3d1c3c9652684b1))

## [1.8.1](https://github.com/monsagri/eon-next-v2/compare/v1.8.0...v1.8.1) (2026-02-28)


### Bug Fixes

* **coordinator:** address PR review feedback for tariff fallback ([d7238c3](https://github.com/monsagri/eon-next-v2/commit/d7238c326e5fb098525dfbdb2731ee975df27437))
* **coordinator:** derive unit rate, standing charge, and previous-day cost from tariff data ([c5047ef](https://github.com/monsagri/eon-next-v2/commit/c5047efa84f418ba6bbda2a2a9f5ff57896943f6))

## [1.8.0](https://github.com/monsagri/eon-next-v2/compare/v1.7.1...v1.8.0) (2026-02-28)


### Features

* **frontend:** add time-range picker, MTD cost, card editors, and accessibility (Phase 4) ([#41](https://github.com/monsagri/eon-next-v2/issues/41)) ([506e158](https://github.com/monsagri/eon-next-v2/commit/506e158d06d2ba101ded4c41977e23a5fdd197e8))

## [1.7.1](https://github.com/monsagri/eon-next-v2/compare/v1.7.0...v1.7.1) (2026-02-28)


### Bug Fixes

* **panel:** guard static path registration against duplicate aiohttp routes ([#39](https://github.com/monsagri/eon-next-v2/issues/39)) ([9e51ea2](https://github.com/monsagri/eon-next-v2/commit/9e51ea2ca2c26eb94a1b1eb7b2109c7e04f92c83))

## [1.7.0](https://github.com/monsagri/eon-next-v2/compare/v1.6.0...v1.7.0) (2026-02-28)


### Features

* **frontend:** add EV schedule, backfill diagnostics, and enhanced summary card (Phase 3) ([d0dddd9](https://github.com/monsagri/eon-next-v2/commit/d0dddd9a6c4b2690ef9d9901c0e3cdbca901591d))
* **frontend:** fill missing chart days and add cost overlay to consumption chart ([#35](https://github.com/monsagri/eon-next-v2/issues/35)) ([ccc8a94](https://github.com/monsagri/eon-next-v2/commit/ccc8a94928a6f93dfa532e486bd9348a415182f5))


### Bug Fixes

* **frontend:** improve diagnostics and version/schedule states ([954dc8a](https://github.com/monsagri/eon-next-v2/commit/954dc8af2476efec2737555318c5b1c6e73fad2e))
* **websocket:** cover ev/backfill commands and stabilize ordering ([0df57a2](https://github.com/monsagri/eon-next-v2/commit/0df57a27de895b2671cd15329ad398694e90422f))

## [1.6.0](https://github.com/monsagri/eon-next-v2/compare/v1.5.4...v1.6.0) (2026-02-27)


### Features

* **frontend:** add consumption charts and new Lovelace cards ([#31](https://github.com/monsagri/eon-next-v2/issues/31)) ([4d898f0](https://github.com/monsagri/eon-next-v2/commit/4d898f06622804d5e98f442aa442befe5e9ee7bf))


### Bug Fixes

* correct GraphQL query shapes for gas tariffs and remove defunct consumptionDataByMpxn ([#33](https://github.com/monsagri/eon-next-v2/issues/33)) ([4a6fc6a](https://github.com/monsagri/eon-next-v2/commit/4a6fc6affb74f494981f108308c73e3d8e91ac3c))

## [1.5.4](https://github.com/monsagri/eon-next-v2/compare/v1.5.3...v1.5.4) (2026-02-27)


### Bug Fixes

* enable dashboard panel and cards by default on fresh install ([#29](https://github.com/monsagri/eon-next-v2/issues/29)) ([d9c5a0e](https://github.com/monsagri/eon-next-v2/commit/d9c5a0ee4c4f4e9c32597da28c2571f8bc0ac902))
* resolve post-fork entities always showing unknown values ([b08301b](https://github.com/monsagri/eon-next-v2/commit/b08301bff001051f94228a11ae64a6892c832e8c))
* widen cost fallback gate and add test coverage ([7ac4563](https://github.com/monsagri/eon-next-v2/commit/7ac45635cbb9f1ac8aadee4d079190baa53e622d))

## [1.5.3](https://github.com/monsagri/eon-next-v2/compare/v1.5.2...v1.5.3) (2026-02-26)


### Bug Fixes

* drop invalid state_class from CurrentUnitRateSensor ([249e3c3](https://github.com/monsagri/eon-next-v2/commit/249e3c32e38ab26daf4f96ff931565a3c5ecf6ad))
* revert manual CHANGELOG entry - release-please generates it ([dd1ed3c](https://github.com/monsagri/eon-next-v2/commit/dd1ed3c4285c67c08309045bbaf0a0961492b163))

## [1.5.2](https://github.com/monsagri/eon-next-v2/compare/v1.5.1...v1.5.2) (2026-02-26)


### Bug Fixes

* add 30-second request timeout to API session ([b6d3a83](https://github.com/monsagri/eon-next-v2/commit/b6d3a83271873dd089c71f7fbaa9c5da55e0211e))
* revert auth retry and IPv4 fallback that caused connection failures ([b88cc1c](https://github.com/monsagri/eon-next-v2/commit/b88cc1c209e9f7cbe409b4e9989cc8bc88e7e9cc))
* revert auth retry and IPv4 fallback that caused connection failures ([ff28570](https://github.com/monsagri/eon-next-v2/commit/ff2857016aec8433408a5d8b3f92a5af501e2635))

## [1.5.1](https://github.com/monsagri/eon-next-v2/compare/v1.5.0...v1.5.1) (2026-02-25)


### Bug Fixes

* auth retry behaviour and networking issues ([#22](https://github.com/monsagri/eon-next-v2/issues/22)) ([8d9dd57](https://github.com/monsagri/eon-next-v2/commit/8d9dd57a863574797fb530eb6eb59267e0c3cb6c))

## [1.5.0](https://github.com/monsagri/eon-next-v2/compare/v1.4.0...v1.5.0) (2026-02-25)


### Features

* add sidebar dashboard panel and Lovelace card infrastructure ([#20](https://github.com/monsagri/eon-next-v2/issues/20)) ([84c7994](https://github.com/monsagri/eon-next-v2/commit/84c7994e878ced73356219d843e27910a28536c7))


### Bug Fixes

* preserve auth tokens on transient network errors ([#19](https://github.com/monsagri/eon-next-v2/issues/19)) ([97f0f9a](https://github.com/monsagri/eon-next-v2/commit/97f0f9ab96bacc14084f1002c823af3a208c319d))

## [1.4.0](https://github.com/monsagri/eon-next-v2/compare/v1.3.1...v1.4.0) (2026-02-25)


### Features

* add current unit rate sensor for Energy Dashboard cost tracking ([#15](https://github.com/monsagri/eon-next-v2/issues/15)) ([3ce81b8](https://github.com/monsagri/eon-next-v2/commit/3ce81b8f461fa69ea6821e6477b8f3dbfb49fcf8))
* add tariff agreement sensors with current tariff name and metadata ([#18](https://github.com/monsagri/eon-next-v2/issues/18)) ([add16e4](https://github.com/monsagri/eon-next-v2/commit/add16e4fdb4e26e3999f237e1cadbc6ba101c068))

## [1.3.1](https://github.com/monsagri/eon-next-v2/compare/v1.3.0...v1.3.1) (2026-02-25)


### Bug Fixes

* use state class `total` for monetary sensors ([8cadab5](https://github.com/monsagri/eon-next-v2/commit/8cadab5f3a0861aeb781797480b0efaf0b573562))

## [1.3.0](https://github.com/monsagri/eon-next-v2/compare/v1.2.0...v1.3.0) (2026-02-25)


### Features

* add cost tracking ([#9](https://github.com/monsagri/eon-next-v2/issues/9)) ([a6b7c2e](https://github.com/monsagri/eon-next-v2/commit/a6b7c2e8b7b2aa45a2736c04b1203dcfc524f370))
* add history backfill with diagnostic sensor ([94c498a](https://github.com/monsagri/eon-next-v2/commit/94c498ae9052af804c5eab5949a125e26ae798b1))


### Bug Fixes

* harden integration tests and add missing type annotations ([#12](https://github.com/monsagri/eon-next-v2/issues/12)) ([3a9ea7b](https://github.com/monsagri/eon-next-v2/commit/3a9ea7bd40880ca8963ea13f2d5a0ae3be16edd5))

## [1.2.0] - 2026-02-24

### Added

- External statistics import via `async_add_external_statistics` for the Energy Dashboard - consumption is now attributed to the correct time period even when data arrives late
- Half-hourly consumption data support from the REST API (falls back to daily, then GraphQL)

### Fixed

- Fixed `DailyConsumptionSensor` warnings in the Energy Dashboard by changing `state_class` from `MEASUREMENT` to `TOTAL` and adding a data-driven `last_reset`
- Daily consumption now filters to today's entries only instead of summing 7 days
- `last_reset` is derived from actual consumption timestamps rather than computing midnight
- Treated JWT `refreshExpiresIn` as a relative duration and now store it as an absolute expiry (`iat + refreshExpiresIn`) so refresh tokens remain valid for their intended lifetime
- Reused the refresh token obtained during config-flow validation in `async_setup_entry` to avoid an immediate second username/password login and reduce rate-limit risk
- Ensured token-refresh fallback re-login does not reinitialize account state by using `initialise=False` in auth-only refresh paths
- Added an auth refresh lock to prevent concurrent API calls from racing to refresh credentials at the same time
- Persisted newly issued refresh tokens to config-entry data so auth sessions survive Home Assistant restarts
- Tightened auth error detection by removing overly broad `"token"` message matching and keeping specific auth indicators (`jwt`, `unauthenticated`, etc.)
- Used explicit authentication success tracking during setup instead of `api.accounts` presence, preventing unnecessary second login attempts when account discovery returns no entities
- Hardened token validation to treat missing/non-numeric expiry values as invalid (instead of raising `TypeError` in auth refresh checks)
- Avoided no-op config-entry writes when refresh token value is unchanged and isolated token-update callback failures so successful auth is not downgraded by persistence callback errors
- Exposed a public token-update callback setter on the API client to avoid external assignment to private internals

## [1.1.1] - 2026-02-23

### Fixed

- Removed invalid `homeassistant` key from `manifest.json` that caused hassfest validation to fail
- Updated codeowners from `@madmachinations` to `@monsagri`
- Updated `actions/checkout` from v3 to v4 in hassfest workflow
- Added `permissions: {}` to GitHub workflows per HACS best practices
- Added `workflow_dispatch` trigger to hassfest workflow for manual runs

## [1.1.0] - 2026-02-23

### Changed

- Modernised integration architecture with cleaner model definitions
- Improved type annotations and robustness throughout
- Moved development documentation to `development.md`
- Added pyright configuration for static type checking
- Added `.gitignore` for `__pycache__`

## [1.0.0] - 2026-02-23

### Added

- REST API consumption endpoint for half-hourly and daily smart meter data
- `DataUpdateCoordinator` pattern with 30-minute polling interval
- `CoordinatorEntity` base for all sensors (eliminates duplicate API calls)
- MPAN/MPRN capture from meter points for REST API consumption queries
- Proper exception classes (`EonNextAuthError`, `EonNextApiError`)
- `async_unload_entry` for proper cleanup on integration removal/reload
- Constants extracted to `const.py`

### Fixed

- Replaced removed `async_forward_entry_setup` with `async_forward_entry_setups` for HA 2025.6+ compatibility
- Fixed auth token refresh bug where re-login failed due to missing credentials
- Reuse `aiohttp` session instead of creating a new one per request
- Fixed typo in `strings.json` ("addresss" -> "address")
- Added "unknown" error type for unexpected config flow errors

### Changed

- Bumped version from upstream to 1.0.0 to mark the fork's first stable release

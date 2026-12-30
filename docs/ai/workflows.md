# AI Workflows: Build, Validate, Release

## Local Environment

Recommended setup:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -U pip setuptools wheel
pip install homeassistant basedpyright
npm install
```

## Change Workflow

1. Read impacted modules before editing (`__init__.py`, `coordinator.py`, `sensor.py`, `eonnext.py`, `config_flow.py`).
2. Make the smallest coherent code change.
3. For user-visible behavior changes, update both `README.md` and `CHANGELOG.md` in the same change.
4. Run local validation commands.
5. Confirm CI assumptions remain valid.

## Local Validation Commands

Minimum required (Python):

```bash
python -m compileall custom_components/eon_next
basedpyright -p pyrightconfig.json
python3 .github/scripts/check_release_metadata.py
```

Frontend (run from `frontend/`):

```bash
npm run lint
npm run format:check
npm run typecheck
npm run build
```

Commit/PR convention sanity:

```bash
npm run commitlint:last
```

## Home Assistant Functional Checks (Manual)

When behavior changes, validate in a HA test instance:

- Initial config flow login.
- Re-auth flow after credential invalidation.
- Meter reading updates.
- Consumption fallback behavior.
- EV entities when SmartFlex-capable devices are present.

## Release Workflow (HACS-Compatible)

1. Merge Conventional Commit PRs into `main`.
2. `release-please.yml` updates/creates a draft release PR.
3. Review release PR contents (`CHANGELOG.md` + `manifest.json` version bump).
4. Mark the release PR ready, approve, and merge it to trigger release publication.
5. **Hand-write the GitHub release notes** (see "Human release notes" below). The
   release-please-generated body is a factual commit list only — rewrite/augment it
   with the human template before announcing the release.

Notes:

- SemVer bump level is computed from commit types (`feat` -> minor, `fix` -> patch, breaking change -> major).
- Release/tag publication is triggered by merging the release PR, not by every merge to `main`.
- HACS release discovery relies on tags/releases, not repository state alone.
- On a published **stable** release, `release-please.yml` builds and attaches the
  `eon_next.zip` HACS asset automatically. **Betas do not get this** — you must build
  and attach it by hand (see "Cutting a beta").

## Human Release Notes (required for every release and beta)

release-please only produces a factual list of commits (e.g. `v2.5.0`). It never
explains *what changed and why* in user terms, and it **never** tells users when they
must re-import historical data. Those are written by hand, in the GitHub release body,
for every stable release **and** every beta.

Template (matches the established beta notes, e.g. `v2.6.0-beta.3`):

1. **Lead line.** For a beta: `Beta build of **X.Y.Z** for testing ahead of the full
   release.` plus, for the Nth beta, a one-line nod to what is newest in this beta
   (e.g. `(Nth beta — adds the … fix on top of beta.(N-1).)`). The lead may point out
   the latest delta, but the Changes list below is **cumulative**, not a delta.
2. **Theme sentence.** One or two sentences on the point of the release; surface any
   required action up front.
3. **Changes**, grouped under `## Features` and/or `## Bug fixes`. **A beta's Changes
   list is cumulative: include every feature and fix since the last full release, not
   just what changed since the previous beta.** Each beta is therefore a complete
   preview of the eventual stable release notes — a tester landing on `beta.N` sees the
   whole 2.6.0 story, not a fragment. (Carry entries forward from earlier betas,
   refreshing wording as needed; the final stable notes are essentially the last beta's
   list.) Each bullet:
   - a **bold plain-English lead-in**, then what changed (before -> after for fixes),
   - user-facing language, not commit-speak,
   - issue link(s): `([#NN](https://github.com/monsagri/eon-next-v2/issues/NN))`.
4. **Action-needed block — ALWAYS present, one of two forms:**
   - Nothing required: `**Nothing to do after updating**` (note "display-only", and
     that flat-rate tariffs are unaffected, when true).
   - **Historical data affected (re-backfill): MANDATORY callout.** If a change
     corrects how past consumption or cost was fetched/priced, stored data will *not*
     self-heal. Add a dedicated `## ⚠️ Repair …` section with the exact steps
     (**Settings → Devices & Services → Eon Next → Configure**, enable
     **Clear and rebuild statistics**, toggle the relevant backfill off -> save -> on),
     scope it (which fuels are affected), and flag it as the main thing to test.
     Carry the warning forward in later betas for anyone upgrading straight from the
     last stable.
5. **Install section.** HACS -> Eon Next -> Redownload -> enable **Show beta versions**
   -> pick the version -> restart Home Assistant.
6. **Italic footer.** `Pre-release for testing. The official X.Y.Z ships through the
   normal release flow.`

Decide the re-backfill callout per change: does it alter **historical** consumption or
cost statistics (backfill, cost pricing, statistics import)? If yes, users must
re-backfill — say so explicitly. Live-display/timing changes do not need it; say
"Nothing to do" instead.

## Cutting a Beta / Pre-release

Betas are **ephemeral tagged commits that are not merged into `main`** (the manifest
version deliberately runs ahead of the last stable; `metadata-consistency.yml` only runs
on PRs and pushes to `main`, so the tag's version mismatch is fine). The change itself
still goes through a normal Conventional Commit PR for the eventual stable release; the
beta just tags a snapshot for testing.

From the commit that contains the change (e.g. the feature branch tip):

```bash
# 1. Detach so the version-bump chore never lands on the PR branch or main.
git checkout --detach <branch-or-commit-with-the-change>

# 2. Bump BOTH version markers (the two `# x-release-please-version` lines) to the
#    beta version. Leave CHANGELOG.md and .release-please-manifest.json at the last
#    stable — release-please owns those.
#    - custom_components/eon_next/manifest.json  -> "version": "X.Y.Z-beta.N"
#    - custom_components/eon_next/const.py        -> INTEGRATION_VERSION = "X.Y.Z-beta.N"

git commit -am "chore: X.Y.Z-beta.N prerelease for testing"
git tag vX.Y.Z-beta.N
git push origin vX.Y.Z-beta.N          # push the TAG only, not a branch

# 3. Build the HACS zip exactly as release-please.yml does: the *contents* of the
#    integration dir at the zip root (so HACS extracts into custom_components/eon_next/).
( cd custom_components/eon_next && zip -r /tmp/eon_next.zip . -x '*__pycache__*' -x '*.pyc' )

# 4. Create the pre-release with hand-written notes, then attach the zip (MANDATORY —
#    HACS reads hacs.json `zip_release`, so a missing asset breaks beta installs).
gh release create vX.Y.Z-beta.N --prerelease --target <beta-commit-sha> \
  --title "vX.Y.Z-beta.N" --notes "<human release notes, per the template above>"
gh release upload vX.Y.Z-beta.N /tmp/eon_next.zip --clobber

git checkout <your-branch>             # leave the detached chore commit dangling
```

Before building the zip, run the frontend build (`npm run build` in `frontend/`) so the
committed bundles in `custom_components/eon_next/frontend/` are current, and confirm the
zip contains `frontend/entrypoint.js`, `frontend/cards.js`, the bumped `manifest.json`
and `const.py`. Verify the published pre-release has the `eon_next.zip` asset attached.

## CI Expectations

- `validate.yml`: HACS integration validation action.
- `hassfest.yml`: Home Assistant hassfest checks.
- `commit-conventions.yml`: commit message and PR title conventional checks.
- `metadata-consistency.yml`: manifest/changelog/release-manifest version lockstep validation.
- `release-please.yml`: release PR orchestration and release publication.
- `frontend.yml`: frontend lint, format, typecheck, and build (triggers on `frontend/` changes).

Agents should not bypass these workflows; local success is necessary but not sufficient.

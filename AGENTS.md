# Agent Guidance

This repository uses `AGENTS.md` as the canonical instruction source for coding agents (Codex, Claude, Cursor, Copilot Chat, and similar tools).

## Scope and Precedence

1. Runtime system/developer/user instructions (from the tool you are running in).
2. This file.
3. Files under `docs/ai/`.
4. Other project docs.

If instructions conflict and precedence does not resolve it, ask the user before making risky changes.

## Project Snapshot

- Project type: Home Assistant custom integration (HACS-distributed).
- Integration domain: `eon_next`.
- Code location: `custom_components/eon_next/`.
- Frontend location: `frontend/` (Lit + TypeScript, Rollup build).
- Platforms: `sensor`, `binary_sensor`, `event` (`PLATFORMS` in `const.py`).
- Polling model: `DataUpdateCoordinator` (default 30 minutes).
- Supported Home Assistant version floor: see `hacs.json`.

## Source Documents

- `docs/ai/context.md`: Home Assistant + HACS + repository context.
- `docs/ai/conventions.md`: coding and architecture conventions.
- `docs/ai/workflows.md`: development, validation, and release workflows.
- `docs/ai/checklist.md`: pre-PR completion checklist.
- `frontend/AGENTS.md`: frontend-specific conventions and tooling.
- `planning/README.md`: index of planning references.
- `planning/current_state.md`: currently implemented capabilities snapshot.
- `planning/eon_next_capabilities.md`: API capability map and constraints.
- `planning/feature_ideas.md`: future capability ideas and backlog options.

## Non-Negotiable Guardrails

- Keep entity unique IDs stable unless there is an explicit migration plan and release note.
- Do not log credentials, JWT tokens, or refresh tokens.
- Keep authentication failures mapped to `ConfigEntryAuthFailed` so HA can trigger re-auth.
- Preserve consumption fallback behavior unless intentionally changing it:
  - REST half-hourly -> REST daily. (The historical GraphQL
    `consumptionDataByMpxn` fallback was removed from the Kraken API.)
- Preserve runtime data pattern (`entry.runtime_data`) for config entries.
- Keep release metadata in lockstep:
  - `custom_components/eon_next/manifest.json` `version` must match the latest version header in `CHANGELOG.md`.
  - `.release-please-manifest.json` `.` must match `manifest.json` `version` when present.
  - Do not merge changes that leave these versions drifted.
- For user-visible behavior changes, update both `README.md` and `CHANGELOG.md` in the same change before marking work complete.
- Release notes are hand-written, not auto-generated: release-please only emits a factual
  commit list, so every stable release and every beta needs human notes (what changed and
  why) and, when a change corrects historical consumption/cost data, an explicit
  re-backfill callout. A beta's notes are **cumulative since the last full release** (every
  feature/fix in the line so far, not just the delta on the previous beta), so each beta
  reads as a complete preview of the stable release. Betas are ephemeral tagged
  pre-releases that must carry the `eon_next.zip` asset or HACS install fails. See
  `docs/ai/workflows.md` ("Human Release Notes" and "Cutting a Beta / Pre-release").

## Pre-Push Code Review

**Before pushing any changes**, agents must run the `/review` command (defined in `.claude/commands/review.md`). This performs an automated code review covering HA integration conventions, HACS metadata, sensor semantics, security, and documentation completeness. Do not push if the review reports blocking issues.

For agents that cannot invoke `/review` directly, follow the review checklist in `docs/ai/checklist.md` and run the validation commands below manually.

## Validation Baseline

Run before claiming completion on code changes:

```bash
python -m compileall custom_components/eon_next
basedpyright -p pyrightconfig.json
python3 .github/scripts/check_release_metadata.py
```

For frontend changes, also run from the `frontend/` directory:

```bash
npm run lint
npm run format:check
npm run typecheck
npm run build
```

Also ensure CI-relevant constraints still hold:

- Conventional Commits for commits and PR titles.
- HACS metadata remains valid.
- Hassfest metadata checks remain valid.
- Metadata consistency check remains valid (`manifest.json`/`CHANGELOG.md`/release manifest versions).
- Frontend lint, format, typecheck, and build pass (`.github/workflows/frontend.yml`).

## Tool-Specific Adapters

The following files are adapters that should mirror this guidance instead of creating separate rule sets:

- `CLAUDE.md`
- `.cursor/rules/00-project.mdc`
- `.github/copilot-instructions.md`

## Slash Commands

- `/review` (`.claude/commands/review.md`): Full code review against HA/HACS conventions. **Must be run before pushing.**

## 1.9.4 — telemetry and power alerts

- Preserve valid zero battery SOC and avoid substituting a voltage estimate for missing or stale cloud SOC. Cloud telemetry does not establish direct BMS connectivity.
- Retain cumulative PV energy across reloads for the same inverter. Retry temporary cloud login failures during startup.
- Use the Home Assistant BLE connection helper for RWB1 discovery.
- Offer battery keepalive as an HEMS option. New installations start with it disabled; existing entries without this option retain their previous enabled behavior. A return to USB is scheduled before sending SBU and proceeds even if SOC disappears, with confirmation from readback or a matching fresh mode. Starting a cycle requires HEMS automatic mode, grid power and valid SOC above the reserve. A Home Assistant shutdown during a cycle can interrupt restoration.
- Add optional native Home Assistant automation blueprints for grid loss and restoration, and battery discharge. The blueprints do not switch the inverter.

## 1.9.3 — forecast evaluation and autonomy observation

- Show seven- and thirty-day solar forecast evaluation and retrospective load-model validation.
- Add an observation-only estimate of time to battery reserve and preserve grid-outage observations in a per-entry journal. Estimates assume constant net load and ideal conversion; grid restoration is not evidence of actual battery exhaustion.
- Keep cloud as the control source; this diagnostic does not change inverter control. Outage handling has not been validated against an actual exhaustion event.

## 1.9.2 — station location and validated demand forecasts

- Do not prefill a city into station options; use entry coordinates or HA location. Without either, do not request a fictitious weather forecast.
- Explicitly reload setup-bound options so a saved coordinate change actually updates forecast and learning services. Preserve mismatched-location journals in backups.
- Compare recency/day-type demand predictions chronologically with the existing weekday mean and yesterday, and use the candidate only after enough measured test days and demonstrated improvement.
- Expose demand comparison and historical load/PV error ranges on the AI dashboard. Confidence and battery power-limit gates remain independent.

# Changelog

All notable changes to **Smart Solar Inverter** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- Calibrate day-ahead solar forecasts only from verifiable day-ahead evidence;
  preserve historical observations and show separate horizon statistics.
- Preserve the last confirmed charging-current readbacks separately, with
  their own freshness timestamps, without making stale values planner inputs.
- Correct HACS packaging, dashboard YAML and Home Assistant translations.

### Changed
- Internal: reorganized to git workflow with branches and hooks
- Added `.gitignore` to exclude `*.bak`, `__pycache__`, secrets
- Added Git hooks: `pre-commit` (syntax/secret check), `pre-push` (tests/force-push protection), `post-commit` (HA reload)

### Added
- `bump_version.sh` helper script
- `WORKFLOW.md` developer guide

## [1.9.0] - 2026-10-09

### Changed
- Config flow split into 3 phases: credentials → device list (cached) → entry
- `add_extra_js_url` now skips URLs already present in the operator's
  `lovelace_resources` (custom cache-bust hash wins; integration no
  longer double-registers the same path)
- All 5 bundled frontend cards guard `customElements.define` with
  `if (!customElements.get(...))` to make double-load safe
- Root `__version__` aligned to `manifest.json` (1.9.0)
- Card escape fixes; total-energy Infinity handling; line chart shared axis;
  R08 EWMA docstring corrections

### Fixed
- Config flow no longer fails with `auth_failed` when the account has
  multiple devices — the picker is reached on the new `select_device` step
- Reauth preserves `selected_device_sn`; missing device aborts without
  mutating `entry.data`
- `_is_finite()` rejects `+Inf` / `-Inf` (was `True` for both — NaN-only
  check via `f == f`)

### Verified
- 82/82 Python suites + 4/4 JS suites PASS
- R07 follow-up #3+#4+#5 closed; R09 entry added (this release)

## [1.8.13-perf-fixes] - 2026-09-28



### Changed
- Performance fixes (local, not yet pushed to GitHub)

## [1.8.11] - 2026-06-26

### Changed
- Combined generation + forecast on single chart

[Unreleased]: https://github.com/yuraantonov11/ha-smart-inverter/compare/v1.8.11...HEAD
[1.9.0]: https://github.com/yuraantonov11/ha-smart-inverter/releases/tag/v1.9.0
[1.8.13-perf-fixes]: https://github.com/yuraantonov11/ha-smart-inverter/releases/tag/v1.8.11
[1.8.11]: https://github.com/yuraantonov11/ha-smart-inverter/releases/tag/v1.8.11

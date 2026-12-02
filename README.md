# Smart Solar Inverter — Home Assistant Integration

[![HACS Default](https://img.shields.io/badge/HACS-Default-orange.svg)](https://hacs.xyz)
[![Version](https://img.shields.io/github/v/release/yuraantonov11/ha-smart-inverter)](https://github.com/yuraantonov11/ha-smart-inverter/releases)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-custom%20integration-41BDF5)
[![Add Integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=powmr_inverter)

Custom integration for **solar inverters** with battery storage and HEMS control.
Currently supports the `solar.siseli.com` cloud platform (POW-HUB, SmartESS, Easun, and other brands using ECO/MAX-730 Wi-Fi modules).
Architecture is designed to support additional data sources in the future (direct inverter connection, other cloud platforms).

The current integration version is **1.9.4**, matching `manifest.json` and the
root `__init__.py`. Release tags and GitHub Releases are created manually by the
maintainer after review; the `develop` branch does not receive an automatic
`-dev` suffix or release tag.

### Station learning and measured forecast accuracy

The coordinator reads up to 120 days of recorder statistics once per hour and
passes the latest 30 valid load days to the planner. With at least seven complete
PV days, it learns the station's generation coefficient from actual energy and
independent Open-Meteo archive radiation, without waiting for new forecast pairs.
With at least 21 days, archive model validation uses a chronological holdout.
Archive validation is separate from measured day-ahead forecast accuracy.

Future forecasts are saved before their day begins and matched by local date
to complete energy measurements. Missing PV hours are not filled for training;
23/25-hour days and cumulative energy statistics are handled explicitly.
Real forecast confidence starts at zero and grows with accurate daily evidence.
The existing learned-PV-ratio sensor exposes the trained station coefficient.

Learning state is stored atomically in `hems/pv_fact_pairs_<entry_id>.json`.
Legacy undated pairs are backed up to `pv_fact_pairs.json.legacy` and excluded
from measured accuracy. Keep these runtime files when copying integration code.
Recorder or weather failures retain the previous station model; missing new
forecasts remain unknown instead of reusing a previous day's forecast.

Options `night_charge_start_hour` and `night_charge_end_hour` default to 23 and 7.
Recommendations are stored in `night_charge_window_recommended` as
`{ "start_hour": 23, "end_hour": 7 }`; `-1/-1` means skip charging.
`powmr_inverter.auto_check_assist` logs readiness for all loaded inverters or an
optional `entry_id`. It never enables Assist. Shadow and existing safety controls
remain under the user's control.

## ✨ Features

### Monitoring

- ⚡ 22 sensors: PV, grid, battery, load power, voltages, current, temperature
- 🔋 SOC correction (LiFePO4 16S, voltage-based with IR-drop compensation)
- 📊 Energy Dashboard ready (daily/total PV, grid import, feed-in)
- 🔍 15+ binary fault flags (overload, overheat, battery errors, BMS status)

### Control

- 🎛️ 3 dropdowns: output priority, charger priority, HEMS mode
- 🔢 5 sliders: charging currents, battery limits, grid charge power
- 🔘 6 switches: HEMS auto, grid charging, feed-in, backup, buzzer, ECO

### HEMS

Daily and monthly savings sensors are gross estimates of the value of battery
discharge at the applicable tariff. They do not subtract charging costs or
losses and do not establish whether the discharged energy came from solar.

- 🧠 Adaptive mode: weather-aware, tariff-smart, battery-health optimized
- 🌙 Night Arbitrage: strict time-based cost optimization
- ⛈️ Storm/Reserve: maximum backup readiness
- ☀️ Self-learning solar forecast (no panel specs needed)

### Services

`powmr_inverter.set_output_priority`, `powmr_inverter.set_charger_priority`,
`powmr_inverter.set_smart_mode`, `powmr_inverter.force_grid_charge`,
`powmr_inverter.set_grid_charging`, `powmr_inverter.set_grid_feed_in`,
`powmr_inverter.set_backup_mode`,
`powmr_inverter.set_battery_charge_limit`,
`powmr_inverter.set_grid_charge_power`

The full service set is registered when the integration is set up. Run
`Developer Tools → Actions` in Home Assistant to inspect the latest list.

## 📦 Installation

### HACS

1. HACS → Integrations → ⋮ → Custom repositories → `yuraantonov11/ha-smart-inverter`
2. Install "Smart Solar Inverter"
3. Restart HA → Settings → Devices → Add → Smart Solar
4. Enter `solar.siseli.com` email + password

### Manual

```bash
cd /config/custom_components
git clone --branch v1.9.4 --depth 1 https://github.com/yuraantonov11/ha-smart-inverter.git powmr_inverter
```

Restart HA, then add the integration from the UI.

### Optional power notifications

Copy the two YAML files from `blueprints/automation/smart_solar/` into the matching directory under your Home Assistant configuration. Open **Settings → Automations & scenes → Blueprints**, then create an automation from each blueprint. Choose your inverter’s AC availability binary sensor and signed battery power sensor (negative watts during discharge), respectively. For push, enter the `notify.mobile_app_...` action for your own phone from **Developer Tools → Actions**. You can leave it blank for Home Assistant inbox notifications only.

Grid loss and restoration require 10 seconds in the new state. Discharge alerts require more than 50 W of discharge for 20 seconds. Home Assistant and the push connection need to be available to deliver a notification.

## 🔧 Requirements

- Home Assistant 2026.10.2 or later. This is the baseline for release validation.
- Active account at [solar.siseli.com](https://solar.siseli.com)
- Wi-Fi module ECO/MAX-730 connected to inverter
- Uses the HTTP and cryptography libraries already provided by Home Assistant. Optional RWB1 BLE diagnostics use Home Assistant Bluetooth.
- `requirements-dev.txt` includes `homeassistant>=2024.1.0` for tests; this is
  not a supported-minimum claim for the integration.

The integration uses the Siseli cloud service; it is not dependency-free. It
does not require a separate third-party API key beyond the Siseli account.

## 📄 License

MIT

| `powmr_inverter.set_smart_mode` | Set HEMS mode (adaptive/arbitrage/storm) |
| `powmr_inverter.force_grid_charge` | Force battery charge from grid (duration in minutes) |

## HEMS Automations

Copy the YAML files from `automations/` to your Home Assistant automations:

1. `hems_adaptive.yaml` — Adaptive mode (PV surplus + forecast)
2. `hems_arbitrage.yaml` — Night arbitrage (cheap night charging)
3. `hems_storm.yaml` — Storm/reserve mode
4. `grid_outage_alert.yaml` — Grid outage notifications + auto-storm
5. `battery_keepalive.yaml` — Periodic battery activity
6. `low_battery_alert.yaml` — Low battery notification

Also copy `configuration_template.yaml` sections to your `configuration.yaml` for input helpers, template sensors, and utility meters.

## SOC Correction (LiFePO4 16S)

The integration includes a voltage-based SOC correction algorithm for 16S LiFePO4 batteries (48V nominal) that:

- Compensates for IR-drop under load (0.0128 V/A)
- Overrides the inverter-reported SOC when it's stuck at 100% (common BMS bug without BMS cable)
- Uses a 14-point OCV lookup table calibrated for LFP chemistry

This is the same algorithm used in the Flutter app (`InverterData.getRealSoc()`).

## Development

This repository root is the integration package root (`__init__.py`,
`manifest.json`, `api.py`). For Home Assistant, install/copy that package into
`custom_components/powmr_inverter/`. Tests are under `tests/`; bundled Lovelace
sources are under `frontend/`.

```bash
# From the repository root, install development/test dependencies
python3 -m pip install -r requirements-dev.txt

# Provision Chromium for the real-browser suites
python3 -m playwright install chromium

# Run the canonical Python + JavaScript suite runner
python3 tests/run_all.py --json
```

## License

MIT License — see [LICENSE](LICENSE)

## Credits

Ported from the [Smart Inverter App](https://github.com/yuraantonov11/siseli-app) (Flutter/Dart) by Yura Antonov.


### Forecast location and demand validation

Station coordinates belong to each integration entry. If neither is specified, the forecast uses Home Assistant location. An untouched options form does not create an override for a predefined city. Without a complete valid station or HA location, weather requests abstain. Changing the station location reloads its services and preserves old-location journals in identity-mismatch backups; old forecasts are not reused for calibration at the new location. Existing overrides are preserved, so check them if they were saved by an older options form.

The dated demand candidate uses recency weighting with weekday/weekend fallback. Rolling validation predicts each completed test day using only earlier complete measured days. At least seven training days and seven common test days are required. The candidate is selected only when hourly MAE is at least 5% lower than the existing weekday profile and no worse than yesterday's profile on the same dates. Otherwise the existing predictor remains active. This comparison does not raise AI confidence or bypass battery power-limit checks.

The AI card displays model comparison and historical residual ranges. Daily load ranges come from daily residual totals, not the sum of hourly range endpoints. These ranges describe past errors and are not guaranteed future coverage. Pending solar forecasts receive ranges only from comparable day-ahead facts predating issuance; a new location needs new completed forecast/actual pairs.

# Smart Solar dashboard redesign

The daily dashboard has four native Home Assistant views: Огляд, Аналітика,
Автоматика, Система. The existing animated energy-flow card stays first, with
`compact: true` hiding its duplicated readings and daily totals. The interface
inherits the active HA theme; it has no separate theme selector.

The overview identifies diagnostic Bluetooth readings separately from cloud
control data and shows reported/control SOC disagreement. Forecast quality has
a curated detail view. Manual controls keep local drafts and call services only
after Apply; sent commands and telemetry confirmation have different statuses.
Options use six native category forms, preserving all existing keys and the BLE
configuration-file fallback. Charts and outage forms adapt to their containers.

## Existing installations

Updates do not replace customized dashboards automatically. To request one
migration, create `/config/powmr_dashboard_redesign.request` containing:

```json
{"entry_id":"YOUR_CONFIG_ENTRY_ID","dashboard_path":"YOUR_DASHBOARD_URL"}
```

The request must name the entry exactly. Normally its dashboard matches the
stored binding. An explicitly requested legacy custom dashboard may differ from
the stored sidecar binding only when every configured energy-flow card has
registry-proven entity bindings exclusively owned by that entry. Foreign,
mixed-owner, unregistered and unrelated flow bindings are refused, as is a
dashboard claimed by another entry. This compatibility path does not change the
entry's stored binding. On the next integration setup, the migration reads and
saves through HA's live Lovelace API, backs up the
current configuration and resource URLs under `/config/backups/smart_solar/`,
verifies read-back, and removes the request only after success. A failed save or
verification attempts to restore the original panel and resource URLs. See
`powmr_dashboard_redesign.result.json` for the successful migration result,
including the actual dashboard, preserved binding and whether legacy ownership
was verified. A pending request by itself does not prove the setup hook ran.

Every original integration view remains reachable as a detail subview; unrelated
user views remain unchanged. An idempotent version marker preserves later user
edits. First installation uses the same pure builder. The manual-install YAML
template can be regenerated with `scripts/build_dashboard_template.py`.

This is a presentation change: HEMS algorithms, control SOC, source policies,
battery limits, command dispatcher and stored energy statistics are unchanged.

### Compact analytics

The analytics page uses two full-width card columns with Recorder history for power and SOC. Optional inverter monthly/yearly arrays remain on the preserved history detail page. Missing arrays no longer occupy the main page as empty charts. Cached daily totals show their source date when marked stale. Existing dashboards can replace only the analytics view with build_analytics_view, preserving unrelated edits.


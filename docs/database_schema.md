# FIOS Database Schema Reference

## Event Sourcing Table

### `event_store`
The immutable append-only event log. Every intelligence event flows through here first.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| event_type | String(128) | e.g., `MarketRegimeEvent`, `DepartmentDecisionEvent` |
| aggregate_id | UUID | The ID of the domain object this event belongs to |
| aggregate_type | String | The model class name |
| payload | JSON | Full event payload |
| correlation_id | UUID | Links events in a chain |
| source_engine | String | Which engine produced this event |
| created_at | DateTime | UTC timestamp (immutable) |

---

## Domain Write Models

| Table | Description |
|---|---|
| `raw_market_data` | Unprocessed data from provider adapters |
| `canonical_market_data` | Normalized data ready for engines |
| `economic_releases` | Economic calendar releases with surprise data |
| `historical_revisions` | Every data revision tracked immutably |
| `department_decisions` | Output from Economic Intelligence Departments |
| `historical_patterns` | Pattern matches from the Historical Pattern Engine |
| `market_expectations` | Consensus estimates and market positioning |
| `market_regimes` | Regime classifications (Goldilocks, Stagflation, etc.) |
| `institutional_decisions` | Top-level actionable decisions |
| `cross_asset_intelligence` | Cross-asset transmission analysis |
| `calendar_intelligence` | Forward-looking calendar intelligence |
| `validation_records` | Accuracy, bias, drift, PnL validation outputs |
| `shadow_trades` | Shadow portfolio paper trades |
| `portfolio_snapshots` | Point-in-time portfolio states |
| `research_reports` | Generated institutional research |
| `mission_control_snapshots` | Dashboard state snapshots |
| `alerts` | System and intelligence alerts |
| `runtime_metrics` | Engine performance metrics |
| `provider_health_records` | Historical adapter health checks |
| `audit_logs` | Immutable audit trail |
| `system_events` | Startup, shutdown, error events |
| `version_history` | Immutable version snapshots (time travel) |

---

## CQRS Read Models

| Table | Description |
|---|---|
| `read_latest_regime` | Current regime for dashboard |
| `read_active_alerts` | Pre-filtered active alerts |
| `read_portfolio_summary` | Latest portfolio performance |
| `read_intelligence_summary` | Dashboard header digest |

---

## Universal Record Fields (All Write Models)

Every record includes these fields via mixins:

| Field | Description |
|---|---|
| `id` | UUID primary key |
| `created_at` | UTC creation timestamp |
| `updated_at` | UTC last-updated timestamp |
| `version` | Optimistic lock counter |
| `checksum` | Optional SHA-256 integrity hash |
| `parent_id` | Intelligence graph lineage |
| `source_id` | Origin raw data source |
| `derived_from` | Transformation chain |
| `depends_on` | JSON list of sibling dependencies |

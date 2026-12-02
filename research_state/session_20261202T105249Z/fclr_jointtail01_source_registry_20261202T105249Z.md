# FCLR-JOINT-TAIL-DEPENDENCE-01 — Source Registry

**Campaign:** `FCLR-JOINT-TAIL-DEPENDENCE-01-20261202T101103Z`
**Session:** `session_20261202T105249Z`
**Experiment ID:** `FCLR-JOINT-TAIL-DEPENDENCE-01`
**Phase:** Source registry (inventory before outcomes)

## On-disk source: ironflow_bulk development panel

All four datasets were inventoried from `research_state/data_cache/ironflow_bulk/` before any outcome computation. sha256 sidecars are present for every parquet object.

| Dataset | Path | Format | Months | Columns | Rows | sha256 Sidecar |
|---------|------|--------|--------|---------|------|----------------|
| `candles_1h` | `research_state/data_cache/ironflow_bulk/candles_1h/` | parquet | 2025-05 .. 2026-04 | market, timestamp, close | 3,617,472 | present |
| `funding` | `research_state/data_cache/ironflow_bulk/funding/` | parquet | 2025-05 .. 2026-04 | market, timestamp, funding_rate, premium | 4,089,120 | present |
| `open_interest` | `research_state/data_cache/ironflow_bulk/open_interest/` | parquet | 2025-05 .. 2026-04 | market, timestamp, open_interest_usd | 4,045,200 | present |
| `liquidations` | `research_state/data_cache/ironflow_bulk/liquidations/` | parquet | 2025-05 .. 2026-04 | market, timestamp, notional_usd | 2,789,760 | present |

- **Coverage:** 2025-05-01 .. 2026-04-30 (18 months, aligned hourly)
- **Universe:** 342 coins
- **Hash objects:** 48 parquet files × 4 datasets
- **Panel hash:** `15ce68d224f26eb9f90b6e3da57386f61446f2302b491ddea18e028ac3002c5a`
- **Input integrity:** sha256_all_match = true, sha256_verified_bad = 0, sidecars_present = 48, sidecars_missing = 0
- **File inventory:** 48 entries with sha256 + sha_match assertions
- **Sealed holdout:** `2026-05 .. 2026-10` — NOT OPENED
- **No network, no downloads; read-only access**

## Inventory timing

The source registry was computed before any outcome computation (`inventory_computed_before_outcomes = true`). The panel hash and all sha256 assertions are bound to this registry and cross-referenced by the pre-registration and evaluation artifacts.

# FCLR-GAP-TRACKA-03 Source Registry — fclr_gapt03_source_registry_20261205T094534Z

Campaign: **FCLR-GAP-TRACKA-03-20261203T150907Z** (rank-0, liquidation-risk half of repo name)
Session: `research_state/session_20261205T094534Z/`
Registry ID: `fclr_gapt03_source_registry_20261205T094534Z`
Generated: 2026-12-05T09:45:34Z

## Data domain

Frozen **ironflow_bulk** development panel, Hyperliquid perpetuals, unauthenticated, no network.
Dev scoring window: **2025-06..2026-04** (11 months). Warm-up month 2025-05 is lookback only, never scored.
Sealed holdout **2026-05..2026-10** is physically present on disk but MUST NOT be loaded, filtered, or summarized.

## Source families (dev months only, sha256 sidecars)

| Source | Subtype | Months | Schema highlights |
|--------|---------|--------|-------------------|
| ironflow_bulk_candles_1h | candles_1h | 11 (2025-06..2026-04) | timestamp, market, coin, open/high/low/close, volume, trades |
| ironflow_bulk_funding | funding | 11 (2025-06..2026-04) | timestamp, market, coin, funding_rate, premium |
| ironflow_bulk_liquidations | liquidations | 11 (2025-06..2026-04) | timestamp, market, position_side, notional_usd, tx_hash — OBSERVED labels, not modeled |
| ironflow_bulk_open_interest | open_interest | 11 (2025-06..2026-04) | timestamp, market, mark_price, oracle_price, open_interest, open_interest_usd |

See `fclr_gapt03_source_registry_20261205T094534Z.json` for per-month sha256 and byte counts.

## Constraints

- NO NETWORK — data is frozen on disk.
- max_loaded_month <= "2026-04" asserted in eval and recompute before any target computation.
- Loading any 2026-05..2026-10 row is a SEALED-HOLDOUT BREACH and fails the evidence audit.
- No root-level research_state/*.md|*.json (cap 500).
- No threshold-shopping after outcomes inspected. No relabeling exploratory as confirmatory.

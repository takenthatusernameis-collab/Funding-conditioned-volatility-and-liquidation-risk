# FCLR-VOL-OI-01 Source Registry — ironflow_bulk on-disk panel

**Experiment:** FCLR-VOL-OI-01
**Campaign:** FCLR-VOL-OI-01-20261130T131500Z
**Session:** session_20261201T020000Z (UTC 20261201T020000Z)
**Phase:** SOURCE_REGISTRY_ON_DISK (outcome-blind inventory, frozen before outcomes)

## Scope
Read-only enumeration of `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}` for the development panel 2025-05..2026-04 (12 monthly parquet per dataset). Every parquet's sha256 sidecar is asserted before read; caches are read-only and not mutated; no network access.

## Integrity
- sha256 sidecars total: 48 (4 datasets x 12 months)
- sha256 verified OK: 48
- sha256 verified bad: 0
- sha256_all_match: true
- Source registry file: `fclr_voloi01_source_registry_20261201T020000Z.json`

## Datasets
| Dataset | Files | Rows | Role |
|---------|-------|------|------|
| candles_1h | 12 | ~2.11M | frozen ironflow_bulk input (read-only, sha256-asserted) |
| funding | 12 | ~2.21M | frozen ironflow_bulk input (read-only, sha256-asserted) |
| open_interest | 12 | ~1.89M | frozen ironflow_bulk input (read-only, sha256-asserted) |
| liquidations | 12 | ~1.58M | frozen ironflow_bulk input (read-only, sha256-asserted) |

Coverage month span: 2025-05 .. 2026-04 (12 monthly parquet per dataset; DEVELOPMENT panel).
candles_1h defines the 342-coin broad universe; funding/open_interest cover 198 coins; liquidations cover 164 markets; paired panel = intersection = 164 coins (bounded by liquidation markets, comfortably >= 5 instruments).

## Schemas
- candles_1h: timestamp, market, coin, dex, market_class, open, high, low, close, volume, trades
- funding: timestamp, market, coin, dex, funding_rate, premium
- open_interest: timestamp, market, coin, dex, mark_price, oracle_price, open_interest, open_interest_usd
- liquidations: timestamp, market, issuer, wallet, position_side, size, notional_usd, avg_price, fills, block, tx_hash

## Join keys
- candles key on `coin` (e.g. `AAVE`); funding/open_interest/liquidations key on `market` (e.g. `AAVE-PERP`).
- `coin = market.removesuffix('-PERP')`; `market = coin + '-PERP'`.
- `liquidations.position_side` in {long, short}; aggregate to per-coin-per-hour intensity (count, notional_usd sum, long/short imbalance); 0-filled when no event (observed zero).

## Binding (prereg)
The prereg `fclr_voloi01_prereg_20261201T020000Z.json` carries `source_registry_sha256` == sha256 of this registry file, binding the outcome-blind design to the inventoried inputs.

**No outcome summaries inspected before this freeze.** All file hashes are asserted against on-disk sidecars; no fabrication; no zero-fill of funding/OI/price features (liquidation intensity only, observed zero).

**Generated:** 2026-12-01T02:00:00Z

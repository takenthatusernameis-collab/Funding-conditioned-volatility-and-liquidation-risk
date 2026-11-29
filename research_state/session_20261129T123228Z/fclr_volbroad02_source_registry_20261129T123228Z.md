# FCLR-VOL-BROAD-02 Source Registry — ironflow_bulk on-disk panel

**Experiment:** FCLR-VOL-BROAD-02
**Campaign:** FCLR-VOL-BROAD-02-20261129T123228Z
**Session:** session_20261129T123228Z (UTC 20261129T123228Z)
**Phase:** SOURCE_REGISTRY_ON_DISK (outcome-blind inventory, frozen before outcomes)

## Scope
Read-only enumeration of `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest}`.
Every parquet's sha256 sidecar is asserted before read; caches are read-only and not mutated; no network access.

## Integrity
- sha256 sidecars total: 54 (3 datasets x 18 months)
- sha256 verified OK: 54
- sha256 verified bad: 0
- sha256_all_match: true
- Panel sha256 (dataset|month|sha256|rows concatenation): recorded in registry JSON
- Source registry file: `fclr_volbroad02_source_registry_20261129T123228Z.json`
- Source registry sha256: `7c350333e242e5263da8a6573bcc3d5c5a5db538f65116043769ff9f18aeec7a`

## Datasets
| Dataset | Files | Rows | Role |
|---------|-------|------|------|
| candles_1h | 18 | ~3.64M | frozen ironflow_bulk input (read-only, sha256-asserted) |
| funding | 18 | ~4.10M | frozen ironflow_bulk input (read-only, sha256-asserted) |
| open_interest | 18 | ~3.98M | frozen ironflow_bulk input (read-only, sha256-asserted) |

Coverage month span: 2025-05 .. 2026-10 (18 monthly parquet per dataset).
candles_1h defines the 342-coin broad universe; funding and open_interest cover the coins with funding/OI data; the volatility panel uses the intersection.

## Schemas
- candles_1h: timestamp, market, coin, dex, market_class, open, high, low, close, volume, trades
- funding: timestamp, market, coin, dex, funding_rate, premium
- open_interest: timestamp, market, coin, dex, mark_price, oracle_price, open_interest, open_interest_usd

## Binding (prereg)
The prereg `fclr_volbroad02_prereg_20261129T123228Z.json` carries `source_registry_sha256` == sha256 of this registry file, binding the outcome-blind design to the inventoried inputs.

**No outcome summaries inspected before this freeze.** All file hashes are asserted against on-disk sidecars; no fabrication; no zero-fill.

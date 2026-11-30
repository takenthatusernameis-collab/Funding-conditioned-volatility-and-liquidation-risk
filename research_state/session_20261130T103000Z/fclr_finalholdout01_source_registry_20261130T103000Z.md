# FCLR-FINAL-HOLDOUT-01 Source Registry — ironflow_bulk on-disk sealed holdout panel

**Experiment:** FCLR-FINAL-HOLDOUT-01
**Campaign:** FCLR-FINAL-HOLDOUT-01-20261129T201453Z
**Session:** session_20261130T103000Z (UTC 20261130T103000Z)
**Phase:** SOURCE_REGISTRY_ON_DISK (outcome-blind inventory, frozen before outcomes)

## Scope

Read-only enumeration of `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest}` covering the sealed FINAL holdout months 2026-05 .. 2026-10. Every parquet's sha256 sidecar is asserted before read; caches are read-only and not mutated; no network access; the sealed holdout was never read or scored prior to this session.

## Integrity

- sha256 sidecars total: 18 (3 datasets x 6 months)
- sha256 verified OK: 18
- sha256 verified bad: 0
- sha256_all_match: true
- Panel sha256 (dataset|month|sha256|rows concatenation across all 18 holdout parquet files): `1ddac7063598e3791179f787b70bf73db466a49a656b1ad2149677bd5d0de4b8`
- Source registry file: `fclr_finalholdout01_source_registry_20261130T103000Z.json`
- Source registry sha256: `21562c20f29cd20fd1cf3f397bcc4cd61a5418795dbaa871433363e58576d5eb`
- Caches read_only_not_mutated: true
- No network for heavy evaluation: true

## Datasets

| Dataset | Files | Rows | Role |
|---------|-------|------|------|
| candles_1h | 6 | 1,498,933 | frozen sealed-holdout input (read-only, sha256-asserted); mark-price close source |
| funding | 6 | 1,894,319 | frozen sealed-holdout input (read-only, sha256-asserted); funding_rate source |
| open_interest | 6 | 2,125,421 | frozen sealed-holdout input (read-only, sha256-asserted); mark_price/oracle_price dislocation source |

Coverage month span: 2026-05 .. 2026-10 (6 monthly parquet per dataset, sealed FINAL HOLDOUT).
candles_1h defines the holdout universe; funding and open_interest cover coins with funding/OI data; the volatility panel uses the intersection. Dev panel 2025-05 .. 2026-04 used for coefficient fit only, not re-scored.

## Schemas

- candles_1h: timestamp, market, coin, dex, market_class, open, high, low, close, volume, trades
- funding: timestamp, market, coin, dex, funding_rate, premium
- open_interest: timestamp, market, coin, dex, mark_price, oracle_price, open_interest, open_interest_usd

## Binding (prereg)

The prereg `fclr_finalholdout01_prereg_20261130T103000Z.json` carries `source_registry_sha256` == sha256 of this registry file, binding the outcome-blind design to the inventoried inputs.

**No outcome summaries inspected before this freeze.** All file hashes are asserted against on-disk sidecars; no fabrication; no zero-fill.

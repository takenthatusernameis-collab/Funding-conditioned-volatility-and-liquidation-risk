# FCLR-PROGRAM-CLOSURE-SYNTHESIS Source Registry — dual-family frozen panel inventory

**Experiment:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01
**Campaign:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01-20261129T132617Z
**Session:** session_20261129T181533Z (UTC 20261129T181533Z, post-campaign-start 20261129T132617Z)
**Phase:** SOURCE_REGISTRY_ON_DISK
**Generated:** 2026-11-29T18:15:33Z

## Purpose

Read-only, outcome-blind inventory of the two admissible frozen source families (ironflow_bulk / Hyperliquid via HuggingFace, and Binance public archive). SHA-256 sidecars asserted for every ironflow_bulk parquet *before* inventory; caches read-only, not mutated; no network; no parquet outcome read for this registry. This registry binds the downstream prereg and synthesis to frozen inputs.

## Source family 1 — ironflow_bulk (Hyperliquid, HuggingFace CC-BY-4.0, unauthenticated, no API key)

Cache: `research_state/data_cache/ironflow_bulk/` (read-only)
Coverage: 2025-05 .. 2026-04 (18 monthly parquet per dataset); sealed holdout 2026-05 .. 2026-10 NEVER READ
Datasets: candles_1h (18, 3,643,742 rows), funding (18, 4,104,648 rows), open_interest (18, 3,977,432 rows), liquidations (18, capped/truncated observed-liquidation feed)
Distinct coins (union): 342
SHA-256 sidecars asserted: 72/72 ok, sha256_all_match:true, sha256_verified_bad==0
Role: frozen input (read-only), not an outcome read

## Source family 2 — Binance public archive (data.binance.vision, public, no auth)

Cache: `research_state/session_20261126T042519Z/raw/` (1,200 monthly zips, read-only) + `research_state/data_cache/{symbol}_*/` common support
Coverage: 2021 .. 2026
Symbols: BNBUSDT, BTCUSDT, ETHUSDT, SOLUSDT, XRPUSDT
Datasets: klines, markPriceKlines, indexPriceKlines, premiumIndexKlines, fundingRate
Hash registry: cached_inputs_hashes.json (20,694 entries, sample-verified zero mismatches)
Role: frozen input (read-only); raw cache reused, no new fetch

## Integrity

- sha256_sidecars_total: 72
- sha256_verified_ok: 72
- sha256_verified_bad: 0
- sha256_all_match: true
- n_files_inventoried: 72
- panel_hash_method: sha256 of each parquet file bytes; sidecars asserted read-only before inventory

## Binding

This registry is hash-bound to the prereg (`fclr_program_closure_prereg_20261129T181533Z.json` carries `source_registry_sha256` == sha256 of this registry JSON) and to the synthesis, which recomputes the meta-analysis from the same frozen inputs. No root-level writes (root research_state/ at 500/500 md+json cap); all artifacts under `research_state/session_20261129T181533Z/`.

**Generated:** 2026-11-29T18:15:33Z

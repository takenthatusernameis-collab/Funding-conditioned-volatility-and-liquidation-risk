# Source Registry — FCLR-JOINT-STRESS-REGIME-01

**Campaign:** FCLR-JOINT-STRESS-REGIME-01-20261201T160000Z
**Session UTC:** 20261202T085000Z
**Session ID:** session_20261202T085000Z
**Generated UTC:** 2026-12-02T08:50:07Z
**Frozen before outcomes:** true

## Source

- Family: ironflow_bulk
- URL: https://huggingface.co/datasets/ironflow/
- License: CC-BY-4.0
- Access: unauthenticated, requester_pays=false, no API key, no registration
- Data domain: development panel (reusable per RESEARCH_PROMPT.md section 14)
- Coverage UTC: 2025-05-01 .. 2026-04-30
- Sealed holdout: 2026-05 .. 2026-10 (EXCLUDED — DO NOT READ/SCORE)

## Datasets (4, aligned hourly, ~342 coins)

| Dataset | Contents |
|---|---|
| candles_1h | hourly mark-price candles: open/high/low/close/volume/trades |
| funding | hourly funding_rate + premium (mark/index) |
| open_interest | hourly mark_price, oracle_price, open_interest, open_interest_usd |
| liquidations | observed forced-liquidation events: size, notional_usd, side, wallet, tx_hash |

## Cache root

research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/

## Months (12)

2025-05, 2025-06, 2025-07, 2025-08, 2025-09, 2025-10, 2025-11, 2025-12, 2026-01, 2026-02, 2026-03, 2026-04

## Integrity

- n_hash_objects: 48 (4 datasets x 12 months)
- combined_panel_sha256: d1f948e7f30d833e0ca84b095fda7adf5b88cf92f7f68af23a4c033724200580
- sha256 asserted before every read: true
- Caches read-only, not mutated: true
- No network for heavy evaluation: true

## Notes

The combined panel hash binds the frozen development panel. Per-object sha256 sidecars are present alongside each parquet. The sealed holdout (2026-05..2026-10) is excluded from this registry and must not be opened or scored in this campaign.

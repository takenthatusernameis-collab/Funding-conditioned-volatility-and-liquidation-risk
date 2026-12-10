# Frontier Exhaustion Audit — FCLR-LIQ-RISK-PROGRAM-CLOSURE-01

**Campaign:** FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z
**Session:** session_20261210T110507Z (UTC 20261210T110507Z)
**Generated:** 2026-12-10T11:05:07Z
**Status:** COMPLETE

## Purpose

Frontier exhaustion audit. Cites `scripts/next_campaign_status.py` output confirming **no feasible 3-block design in ANY domain**. Establishes that the frozen-data frontier is exhausted for new confirmatory 3-block designs, so program closure (not further frontier search) is the correct terminal action.

## Source of truth

Command: `python3 scripts/next_campaign_status.py`
Status line: **no feasible 3-block design in ANY domain**

## Domains audited

### 1. Binance 5-symbol contiguous kline frontier (mark + premium + index + funding)
Result: exhausted. No contiguous run spans >= 127 days (minimum for a 3-block pre-registered design: 30 train + 7 embargo + 3 x 30 test). Ready months are TOO SHORT.

### 2. Binance 5-symbol disjoint 30-day block frontier
Result: no feasible disjoint block. Every candidate test month is infeasible because its 30-day train history months are missing_or_unfunded.

### 3. Binance 5-symbol mark+funding-only block frontier (B0/B1/C1 estimands; no premium/index C2 terms)
Result: 1 individually feasible test month (2025-01); maximum mutually non-overlapping selection = 1 block (need >= 3). Campaign BLOCKED_ON_DESIGN: fewer than 3 mutually non-overlapping blocks.

### 4. Hyperliquid bulk (ironflow_bulk): candles_1h + funding + open_interest + liquidations, 18 months (2025-05..2026-04)
Result: no untouched Hyperliquid region long enough for a 3-block design. The only untouched run (2025-05-01..2025-05-24) spans 24 days (TOO SHORT vs 127-day minimum); the remainder is consumed by sealed/terminal cells (FCLR-011 sealed PASS window 2026-05-01..2026-08-06; FCLR-FWD-VOL forward walks; etc.).

### 5. Hyperliquid extended frontier (candles + funding + observed-liquidation events, not in bulk scan)
Result: no untouched contiguous region; extended Hyperliquid frontier exhausted.

## Tested windows (not re-proposed as fresh test blocks)

2024-07-23..2024-09-30; 2024-10-02..2024-12-31; 2025-02-01..2025-05-31; 2026-05-01..2026-08-31; 2026-08-03..2026-10-31; 2025-07-23..2025-10-15; 2026-01-01..2026-04-01; disjoint singletons 2024-06, 2025-06, 2025-11, 2025-12. Re-listing these as "never tested" would invite re-scoring sealed data, a RESEARCH_PROMPT.md section 17 violation.

## Sealed holdout

ironflow_bulk sealed holdout 2026-05..2026-10 never opened; months >2026-04 never loaded from ironflow_bulk.

## Minimum design spans

- Full 3-block pre-registered design: 127 days (30 train + 7 embargo + 3 x 30 test).
- Forward-reduced design: 97 days (60 train + 7 embargo + 3 x 10 test).

## Conclusion

The frozen-data frontier is exhausted for new confirmatory 3-block designs in every admissible domain. **No feasible 3-block design exists in ANY domain.** Program closure — with complete negative-results synthesis — is the correct terminal action rather than further frontier search or a trigger-only / verify-and-stop session.

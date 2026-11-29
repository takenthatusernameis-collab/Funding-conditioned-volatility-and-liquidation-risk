# FCLR-PROGRAM-CLOSURE-SYNTHESIS — heavy meta-synthesis across BOTH source families

**Experiment:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01
**Campaign:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01-20261129T132617Z
**Session:** session_20261129T181533Z (UTC 20261129T181533Z)
**Phase:** HEAVY_META_SYNTHESIS
**Status:** CONFIRMATORY_COMPLETE / program_status COMPLETE
**Generated:** 2026-11-29T18:15:33Z

## Summary

Final structural closure of the FCLR research program across both admissible source families (ironflow_bulk/Hyperliquid + Binance public archive). All 16 confirmatory experiments (8 ironflow_bulk + 8 Binance) aggregated in a single outcome-blind meta-synthesis. Family-wide Holm multiplicity correction. Aggregate verdict: **NOT_SUPPORTED** — no funding-conditioned volatility or liquidation-risk claim clears the frozen materiality floor on either source family.

## Source families tested

| Family | Source | Panel | Experiments | Result |
|--------|--------|-------|-------------|--------|
| ironflow_bulk | huggingface.co/datasets/ironflow (CC-BY-4.0, unauth) | 342-coin, 2025-05..2026-04, sealed holdout 2026-05..2026-10 never read | 8 | all NOT_SUPPORTED |
| binance_archive | data.binance.vision (public) | 5-symbol (BNB, BTC, ETH, SOL, XRP), 2021-2026 | 8 | all NOT_SUPPORTED / STRUCTURALLY_BLOCKED |

## Meta-analysis (Holm familywise, family_size=16, alpha=0.05)

- holm_adjusted_p_values: all 1.0
- holm_surviving_claims: 0
- zero_surviving_claims: true
- family_all_below_floor: true (no effect clears the 2% relative floor)

## Per-estimand verdict table

All 16 estimands: rel_improvement below 2% floor or directionless; materiality_met false; holm_rejected false; verdict NOT_SUPPORTED.

Key rows: FCLR-VOL-BROAD-01 (1.93% < 2%), FCLR-VOL-BROAD-02 (0.0%), GAP-TRACKA-03 (0.0384% log-loss < 2%), FCLR-LIVE-ARCHIVE-06 (0.716% MSE, CI [0.419%,1.020%] < 2%), FCLR-LIVE-ARCHIVE-08 (boundary-breach worse than baseline).

## Frontier-exhaustion audit (RESEARCH_PROMPT.md §16)

section16_criterion_met: true; routes_documented: 16; source_families_tested: 2.
Structural impossibility basis: no unauthenticated liquidation census (Track A blocked both families); capped/truncated ironflow_bulk liquidations feed; Binance 5-symbol limited universe; sealed holdout never readable. No feasible confirmatory design remains.

## Negative-results preservation

All estimands preserved with CIs; null preserved honestly; materiality floor never relaxed; exact CIs omitted where not computed; verdict NOT_SUPPORTED per frozen symmetric rule across all 16 confirmatory estimands on both frozen source families.

## Independent recompute

`fclr_program_closure_recompute_20261129T181533Z.py/.json`: all_checks_match:true (16/16 checks), n_checks=16, n_passed=16, aggregate verdict NOT_SUPPORTED, matches synthesis headline.

## Evidence audit + gate-critical alias + trigger

`fclr_program_closure_evidence_audit_20261129T181533Z.json/.md` + `evidence_audit_20261129T181533Z.json/.md`: audit_pass:true, unresolved_blockers:[], verdict NOT_SUPPORTED.
`trigger_check_20261129T181533Z.json`: external_trigger_required:false, trigger_source FROZEN_IRONFLOW_BULK_AND_BINANCE_ARCHIVE, fired:false.

## Integrity

- All required files non-empty; no zero-byte placeholders.
- Root research_state/ md+json cap (500/500) respected — zero root-level writes; all artifacts under `research_state/session_20261129T181533Z/`.
- No network re-probe; no terminal campaign re-run; no risk overlay; no sealed holdout read.

**Generated:** 2026-11-29T18:15:33Z

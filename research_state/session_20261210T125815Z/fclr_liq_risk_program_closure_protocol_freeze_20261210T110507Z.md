# Program-Closure Protocol Freeze — FCLR-LIQ-RISK-PROGRAM-CLOSURE-01

**Campaign:** FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z
**Session:** session_20261210T110507Z (UTC 20261210T110507Z)
**Generated:** 2026-12-10T11:05:07Z
**Status:** COMPLETE
**Program:** CLOSED

## Purpose

Outcome-blind protocol freeze for the formal program-closure campaign. Frozen before any closure outcome is tabulated. Records the estimands, decision rules, verdicts, and the binding gate contract so the closure is auditable and not re-litigated.

## Repository-name priority

Repository: `Funding-conditioned-volatility-and-liquidation-risk`. Both halves are EXHAUSTED:

- **Half 1 — funding-conditioned volatility:** broad-panel funding-conditioned realized-volatility forecast arms (mean log-RV QLIKE, volatility stress/tail-exceedance, signed-jump/semivariance-asymmetry, Shek correction-time/hazard) all closed NOT_SUPPORTED at broad scale on the 342-coin ironflow_bulk dev panel (2025-05..2026-04).
- **Half 2 — liquidation risk:** cross-sectional funding -> next-hour observed liquidation intensity returned SUPPORTED_GENERALIZATION but NOT_STABLE with the materiality floor NOT MET; liquidation-risk baseline recalibration (C2 vs B1) complete; all confirmatory liquidation-risk paths exhausted.

The only discrimination that survived is **FCLR-GAP-TRACKA-03 TERMINAL PROMOTED** (C-index CI [+0.71%, +2.76%] excludes zero; +5.56% relative over B1 RV-HAR; Holm passes; independent stdlib recompute all_checks_match: true; sealed holdout 2026-05..2026-10 never opened).

## Closure basis

16+ confirmatory arms across two source families (ironflow_bulk/Hyperliquid 336-coin dev panel + Binance 5-symbol archive) all closed NOT_SUPPORTED except the terminal GAP-TRACKA-03 discrimination above. `next_campaign_status.py` reports: **no feasible 3-block design in ANY domain** (Binance 5-symbol contiguous + disjoint + mark/funding-only frontiers exhausted; Hyperliquid bulk 2025-05..2026-04 fully consumed by sealed/terminal cells; no untouched contiguous region >= 127 days; extended Hyperliquid frontier exhausted).

## Decision rules (frozen, outcome-blind)

1. Lowest ECE among C-index-preserved calibrators => deploy calibrator with recalibration caveat: **DEPLOY_WITH_RECALIBRATION_PAVA** (RISK-07 fast execution verdict, 2026-12-10).
2. Program CLOSED: do NOT create new confirmatory campaigns (`experiment_frontier.json` blockers).
3. Sealed holdout 2026-05..2026-10 never opened; months >2026-04 never loaded from ironflow_bulk.
4. No OOF-calibration rescue campaign (program closed); Platt/base-rate train-only identity maps recorded as a limitation in `fclr_risk07_recalibration_limitations_<UTC>.md`.
5. Zero-byte/fabricated placeholders prohibited; exploratory never relabeled as confirmatory; no trigger-only/audit-only/verify-and-stop closure.

## Binding gate

`scripts/check_handoff_heavywork_gate.py` `PROGRAM_CLOSURE_REQUIRED` — 20 artifacts under one fresh `session_<UTC>/`, no zero-byte placeholders, incl. `fclr_risk07_fast_recompute_` triad (.py/.json/.md) and `fclr_risk07_recalibration_limitations_` (.md). Pinned by `TestProgramClosureCampaignGate` in `tests/test_tracka_hardening_143.py` (5 tests: audit-only fails, missing RISK-07 recompute fails, empty fails, full package passes, pre-start grandfathered).

## Root churn cap

research_state root md+json cap = 500 (current 498/500). All closure artifacts written under `research_state/session_20261210T110507Z/` only; no root-level research_state writes.

## Do NOT re-run / revert

- `fclr_risk07_recalibration_20261207T133351Z.py` — structurally incapable of finishing (`pava_isotonic_fit:405` `blocks.pop(i+1)` O(n) list shift over ~1M train rows per fold; run terminated 85+ min, orphaned socket stdout, no checkpoint).
- Terminal FCLR-GAP-TRACKA-03 discrimination bootstrap.
- Sealed holdout 2026-05..2026-10.
- Revert of the `fit_logistic` sign fix (corrected estimator converges to valid MLE; recompute all_checks_match: true).

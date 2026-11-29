# FCLR-PROGRAM-CLOSURE-SYNTHESIS Preregistration — outcome-blind, frozen before synthesis

**Experiment:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01
**Campaign:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01-20261129T132617Z
**Session:** session_20261129T181533Z (UTC 20261129T181533Z)
**Phase:** PREREG_FREEZE
**Generated:** 2026-11-29T18:15:33Z

## Design (frozen before any synthesis computation)

Outcome-blind program-closure meta-synthesis across two independent admissible source families:
- ironflow_bulk (Hyperliquid, 342-coin broad panel, 2025-05..2026-04): 8 confirmatory experiments (5 volatility: BROAD-01, CORR-01, STRESS-01, JUMP-01, BROAD-02; 3 liquidation: GAP-TRACKA-01/02/03) — all CLOSED NOT_SUPPORTED
- Binance public archive (5-symbol, 2021-2026): 8 confirmatory experiments (LIVE-ARCHIVE-01, -03, -04, -05, -06, -07, -08 plus closure) — all CLOSED NOT_SUPPORTED / STRUCTURALLY_BLOCKED

Total confirmatory experiments: 16 across 2 source families.
Multiplicity method: Holm familywise-error across the full 16-estimand family.
Materiality floor: per-estimand 2% relative reduction (QLIKE/Brier/log-loss/MSE/pinball), frozen, never relaxed after outcomes.
Train/frac 0.60, purge_embargo_h 168, sealed holdout 2026-05..2026-10 never read; Binance test partition never re-scored post-freeze.
No network re-probe; no risk overlay; no re-run of closed arms; no root-level artifacts.

**frozen_before_outcomes: true.** **outcome_data_inspected_before_freeze: false.**

## Estimand family (16)

Ironflow_bulk volatility: FCLR-VOL-BROAD-01, FCLR-VOL-CORR-01, FCLR-VOL-STRESS-01, FCLR-VOL-JUMP-01, FCLR-VOL-BROAD-02
Ironflow_bulk liquidation: GAP-TRACKA-01, GAP-TRACKA-02, GAP-TRACKA-03
Binance archive volatility: FCLR-LIVE-ARCHIVE-01, -03, -04, -05, -06, -07
Binance archive liquidation: FCLR-LIVE-ARCHIVE-08

## Section 16 criterion

8+ distinct confirmatory routes × 2 independent source families = structural exhaustion. No feasible confirmatory design remains on admissible free data (access terms: no unauthenticated liquidation census; schema: capped/truncated feeds; sample counts: Binance 5-symbol limited universe).

## Verdict rule (symmetric, frozen)

NOT_SUPPORTED / NOT_STABLE / STRUCTURALLY_BLOCKED; null is a valid publishable negative result. No threshold shopping; no floor relaxation; no relabeling exploratory as confirmatory.

## Binding

source_registry_sha256 == sha256 of `fclr_program_closure_source_registry_20261129T181533Z.json`; 72/72 sha256 sidecars asserted, 0 bad.

**Generated:** 2026-11-29T18:15:33Z

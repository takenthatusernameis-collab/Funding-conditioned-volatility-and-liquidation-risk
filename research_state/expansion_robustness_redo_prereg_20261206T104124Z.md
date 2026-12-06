# Expansion Robustness Redo — Preregistration Skeleton (FROZEN, PENDING DATA)

- **Experiment ID**: `FCLR-EXP-ROBUST-REDO-20261206T104124Z`
- **Trigger**: `EXPANSION_ROBUSTNESS_REDO` (reopen condition, priority 4)
- **Frozen (UTC)**: 2026-12-06T10:41:24Z
- **Status**: `FROZEN_PREREG_SKELETON_PENDING_DATA`
- **Outcome-blind**: `pre_registered_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`

## Why this is a skeleton and not an evaluation

The `EXPANSION_ROBUSTNESS_REDO` trigger is the ONLY agent-actionable reopen path, and
only its **preregistration skeleton** step is executable now. The coverage probe
`fclr_tracks_exprobust_coverage_20261206T080359Z.json` proves
`feasible_new_confirmatory_block=false` (`NO_UNTOUCHED_ADMISSIBLE_REGION`; 24 untouched
forward days available vs 97 required). Confirmatory execution is therefore blocked
pending an external trigger that supplies fresh data. This skeleton is frozen BEFORE any
outcome is computed and auto-executes the moment the `data_availability_gate` flips.

## Machine predicate (from `fclr_final_structural_closure_20261203T093003.json`)

- **type**: `newly_preregistered_design`
- **conditions**: LOIO >= 6 of 8 subsets pass; placebo/permutation true effect > 95th
  percentile of the null.
- **forbidden**: re-scoring the sealed 19.04% result.

## §17 promotion conditions this design will test (all 7 must hold to promote)

1. The relevant data and label gates pass.
2. The frozen out-of-sample comparison beats the declared volatility baseline on the primary target.
3. The practical materiality floor and multiplicity/uncertainty conditions pass.
4. Skill is not dominated by one coin, one venue, one brief crisis or one time block.
5. Calibration and subgroup diagnostics are acceptable for any probability forecast.
6. Independent recomputation from the stored input hashes and configuration reproduces the headline result within a declared numerical tolerance.
7. Red-team and leakage audits show no unresolved issue capable of reversing the conclusion.

## Alpha-spending

For repeated looks at the same primary hypothesis: `alpha_k = 0.05 / (k * (k + 1))`,
where `k` is the sequential look number; `k` and the allocated alpha are persisted in the
registry before each look. Any different policy must be justified and frozen before the
next look.

## Sealed reference (NOT re-scored)

- Prior verdict: **FRAGILE** (LOIO 4/8, placebo null p95 21.1022% >= true 19.04%).
- Panel: `tracka_hl_expansion_panel_20261111T202344Z.parquet`
  (sha256 `39916a72dfc37d15b6cc886d4e43ed878e0b8e1c2f22936fc4ebf8edd366f699`).
- `rescore_forbidden: true`.

## Execution artifacts (to be produced only when the data gate flips)

- `research_state/evaluation_summary_FCLR-EXP-ROBUST-REDO-<UTC>.json` + `.md`
- `scripts/fclr_exp_robust_redo_gate.py`
- Power/MDE justification: `research_state/recompute_exp_robust_redo_power_20261206T104124Z.json`

## Constraints

No network; no mutation of the sealed panel or prior verdict; no threshold shopping; do
not re-score the prior FRAGILE PASS as a PASS; do not run a confirmatory evaluation on
exhausted data — the skeleton is the deliverable until the `data_availability_gate` flips.
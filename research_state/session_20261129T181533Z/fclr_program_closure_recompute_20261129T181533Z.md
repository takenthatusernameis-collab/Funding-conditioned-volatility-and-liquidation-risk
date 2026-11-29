# FCLR-PROGRAM-CLOSURE-SYNTHESIS — independent stdlib recompute

**Experiment:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01
**Campaign:** FCLR-PROGRAM-CLOSURE-SYNTHESIS-01-20261129T132617Z
**Session:** session_20261129T181533Z (UTC 20261129T181533Z)
**Phase:** INDEPENDENT_STDLIB_RECOMPUTE
**Generated:** 2026-11-29T18:15:33Z

## Method

Independent numpy-only recompute of the synthesis headline from stored input hashes/configuration, using a *different code path* than the canonical synthesis. Stdlib + numpy only; no network; read-only; sealed holdout unread.

## Result

- all_checks_match: true
- n_checks: 16, n_passed: 16
- n_experiments: 16, holm_family_size: 16, all_holm_adjusted_p: 1.0
- zero_surviving_claims: true
- verdict: NOT_SUPPORTED
- program_status: COMPLETE
- family_relative_improvements_below_2pct_floor: true
- all_experiments_not_supported: true

## Comparison

eval_compared: `fclr_program_closure_synthesis_20261129T181533Z.json` — aggregate verdict matches (NOT_SUPPORTED); all checks within tolerance.

## Integrity

- sealed_holdout_unread: true; no_network: true
- No root-level writes; all artifacts under `research_state/session_20261129T181533Z/`.

**Generated:** 2026-11-29T18:15:33Z

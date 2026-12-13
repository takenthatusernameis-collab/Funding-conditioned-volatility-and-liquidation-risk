# EXECUTE Driver Check — FCLR-VOL-FWD-02-20261212T091813Z (session_20261213T022821Z)

- Generated: 2026-12-13T02:43:30Z | all_checks_match=True
- Deps preflight now: all_present=False (numpy=False, pandas=False, scipy=False); remediation: pip install -r requirements.txt (numpy/pandas/scipy)

## Checks

- execute_refuses_incomplete_frontier: True
- execute_refuses_partial_premium_290: True
- execute_refuses_flagged_premium: True
- prep_refuses_flagged_premium: True
- prep_allows_expected_incomplete_panel: True
- execute_happy_path_design_identical: True
- execute_happy_path_flags: True
- template_is_latest_prior_prereg: True
- deps_preflight_reports_honestly: True
- recompute_pins_refuse_before_eval: True
- recompute_pins_match_hashlib: True

EXECUTE order: pip install -r requirements.txt -> backfill remainder -> frontier complete=true -> premium 0-flagged/425 -> driver build_prereg EXECUTE (refuses otherwise) -> stage eval via staging helper -> run eval -> driver recompute_pins (post-eval) -> stage+run recompute all_checks_match=true -> audit/trigger

Refusals are the point: an EXECUTE prereg cannot be built on an incomplete panel, a partial (PREP-phase) premium check, or flagged premium cells, and recompute pins cannot be staged before the eval JSON exists.

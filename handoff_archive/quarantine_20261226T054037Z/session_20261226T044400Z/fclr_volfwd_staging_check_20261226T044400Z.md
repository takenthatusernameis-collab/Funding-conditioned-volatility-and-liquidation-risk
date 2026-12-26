# Staging Check — FCLR-VOL-FWD-02-20261212T091813Z (session_20261226T044400Z)

- Generated: 2026-12-26T04:51:19Z | all_checks_match=False

## Checks

- staged_eval_compiles_and_pins_replaced: True
- staged_recompute_compiles: True
- unstaged_eval_fails_closed: True
- unstaged_eval_wrote_no_json: True
- prereg_sha_assert_precedes_panel_load: True
- prep_eval_placeholders_intact: True
- prep_recompute_placeholders_intact: True
- cli_stage_eval_refuses_wrong_prereg_sha: True
- cli_stage_eval_inplace_matches_pins: True
- cli_stage_recompute_inplace_matches_pins: True
- look3_staging_placeholders_fail_closed: True
- look3_staging_refuses_before_20270208_boundary: True
- look3_execute_staging_boundary_all_checks_match: False
- look3_execute_staging_pipeline_e2e_all_checks_match: False
- look3_execute_preflight_repair_required_at_gate: False
- look3_execute_preflight_incomplete_frontier_refuses_at_gate: False
- look3_execute_preflight_missing_premium_cells_flags_at_gate: False
- look3_execute_preflight_funding_readiness_refuses_at_gate: False
- look3_execute_preflight_budget_exhaustion_refuses_at_gate: False
- look3_execute_preflight_premium_sha_drift_refuses_at_gate: False
- look3_execute_preflight_frontier_sha_drift_refuses_at_gate: False

Execute order: freeze EXECUTE prereg -> stage eval (helper) -> run eval -> stage recompute with INVALID_EVAL_SHA=eval-json sha256 and EVAL_PY_SHA=staged-eval-py sha256 -> run recompute (all_checks_match=true)

# EXECUTE Driver Check — FCLR-VOL-FWD-02-20261212T091813Z (session_20261223T014528Z)

- Generated: 2026-12-23T01:56:51Z | all_checks_match=True
- Deps preflight now: all_present=True (numpy=True, pandas=True, scipy=True); remediation: pip install -r requirements.txt (numpy/pandas/scipy)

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
- funding_readiness_daily_complete_funding_missing: True
- funding_readiness_funding_complete_daily_missing: True
- funding_readiness_both_complete_passes: True
- premium_repair_plan_binds_sha_and_url: True
- premium_repair_refuses_still_corrupt_replacement: True
- premium_repair_quarantines_and_replaces_clean: True
- premium_repair_refuses_sha_drift: True
- look3_scaffold_validates: True
- look3_scaffold_not_frozen: True
- look3_scaffold_alpha3_and_windows: True
- look3_scaffold_core_design_identical: True
- look3_scaffold_template_bound: True
- look3_scaffold_rejects_frozen_flag: True
- look3_scaffold_rejects_wrong_alpha: True
- look3_scaffold_rejects_overlap_or_design_drift: True
- look3_scaffold_prereg_frozen_pre_outcomes: True
- cli_preflight_complete_exit0: True
- cli_preflight_refuses_before_execute_gate_date: True
- cli_build_prereg_execute_chain: True
- cli_stage_eval_wrong_prereg_sha_refuses_unchanged: True
- cli_stage_eval_pins_match_prereg_bindings: True
- cli_staged_eval_passes_prereg_and_binding_asserts: True
- cli_stage_recompute_pins_match_recompute_pins: True
- cli_staged_recompute_runs_all_checks_match_complete_panel: True
- cli_frontier_funding_monthly_landing_flips_readiness: True
- execute_adapted_audit_rehearsal_all_checks_match: True
- execute_look2_end_to_end_rehearsal_all_checks_match: True
- look3_execute_end_to_end_rehearsal_all_checks_match: True
- cli_repair_flagged_restores_execute_ready: True
- cli_build_prereg_execute_refuses_incomplete_clean: True
- backfill_corrupt_zip_quarantines_and_resume_idempotent: True
- arm_a_panel_report_sha_match: True
- liq_xsec_panel_report_sha_match: True
- campaign_gate_remaining_bindings_live_verified: True
- vol_forward_panel_report_sha_match: True
- fwd_row_perturbation_does_not_change_past_forecasts: True
- target_windows_never_overlap_across_splits: True
- embargo_exact_7d_enforced: True
- train_only_standardization_smearing_reproduces: True
- fit_sealed_forbidden_for_headline: True
- duplicate_out_of_order_keys_detected: True
- funding_missing_not_zero_filled: True
- mark_index_alignment_tolerance_enforced: True
- delisted_symbol_identity_preserved: True
- interrupted_grid_resumes_exact_terminal_keys: True
- look3_execute_preflight_boundary_all_checks_match: True
- look3_execute_driver_premium_sha_binding_refuses_at_gate: True
- look3_execute_driver_frontier_sha_binding_refuses_at_gate: True
- look3_execute_driver_every_prior_prep_chain_link_bound: True
- prep_newest_chain_link_bound_in_driver_and_audit: True
- prep_prereg_phase_status_and_freeze_boundary_enforced: True
- prep_premium_binding_425_zero_flagged_and_pinned: True
- prep_premium_binding_425_also_pins_backfill_and_frontier: True
- prep_all_prior_advance_chain_links_bound: True
- prep_advance44_chain_link_and_gate_baseline_ratchet: True
- prep_advance45_chain_link_and_gate_baseline_ratchet: True
- prep_advance46_chain_link_and_gate_baseline_ratchet: True
- prep_advance47_chain_link_and_gate_baseline_ratchet: True
- prep_advance48_chain_link_and_gate_baseline_ratchet: True
- prep_advance49_chain_link_and_gate_baseline_ratchet: True
- prep_advance50_chain_link_and_gate_baseline_ratchet: True
- prep_advance51_chain_link_and_gate_baseline_ratchet: True
- prep_premium_425_330_present_95_missing_dec_tail_consistent: True
- prep_advance53_chain_link_and_gate_baseline_ratchet: True
- prep_advance54_chain_link_and_gate_baseline_ratchet: True
- prep_advance55_chain_link_and_gate_baseline_ratchet: True
- prep_advance56_chain_link_and_gate_baseline_ratchet: True
- prep_advance57_chain_link_and_gate_baseline_ratchet: True

EXECUTE order: pip install -r requirements.txt -> backfill remainder -> frontier complete=true (daily AND funding-monthly split-readiness) -> premium 0-flagged/425 (if flagged: driver --repair-flagged quarantine+re-download, then re-check) -> driver build_prereg EXECUTE (refuses otherwise) -> stage eval via staging helper -> run eval -> driver recompute_pins (post-eval) -> stage+run recompute all_checks_match=true -> audit/trigger

Refusals are the point: an EXECUTE prereg cannot be built on an incomplete panel, a partial (PREP-phase) premium check, or flagged premium cells, and recompute pins cannot be staged before the eval JSON exists.

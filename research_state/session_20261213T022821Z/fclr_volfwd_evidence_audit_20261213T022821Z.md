# Evidence Audit — FCLR-VOL-FWD-02-20261212T091813Z (session_20261213T022821Z, PREP-advance-3)

- Generated: 2026-12-13T02:46:17Z | all_checks_match=True

## Checks

- backfill_session_campaign: True
- backfill_counts_sum: True
- backfill_verified_vs_latest_prior: True
- frontier_session_campaign: True
- frontier_incomplete_only_unpublished: True
- premium_clear: True
- driver_check_matched: True
- staging_check_matched: True
- prereg_flags: True
- prereg_design_identical: True
- prereg_chain: True
- prereg_binds_current_files: True
- no_outcome_artifacts_in_prep: True

Prereg sha256: 38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa

First PREP-advance-3 backfill/prereg drafts bound the original PREP manifest/prereg (iterdir-order bug in the new dynamic derivation); caught by binding verification, fixed to max(session) derivation, artifacts re-run and prereg re-frozen before this audit. No outcome computed.

EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08 via fclr_volfwd_execute_driver (deps preflight -> backfill remainder -> frontier complete=true -> premium 0-flagged over 425 -> driver --build-prereg EXECUTE -> stage eval -> run eval -> driver recompute_pins -> stage+run recompute all_checks_match=true -> audit+trigger+frontier+handoff)

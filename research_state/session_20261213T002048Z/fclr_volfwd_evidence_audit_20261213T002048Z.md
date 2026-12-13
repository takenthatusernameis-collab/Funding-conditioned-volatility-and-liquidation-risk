# Evidence Audit — FCLR-VOL-FWD-02 PREP-advance (session_20261213T002048Z)

- Generated: 2026-12-13T00:28:26Z | all_checks_match=true | outcome_data_read=false | holdout_opened=false

## Backfill
PREP-advance re-verification: 900 skipped-present-verified (840 prior + 60 downloaded in session_20261212T110244Z), 0 downloaded this session (no new cells published upstream since 2026-12-12T11:02Z; Dec-12 daily cells still 404 at 2026-12-13T00:23Z), 410 FAILED = unpublished future cells (2026-12-12..2027-01-07 daily x15 = 405 + fundingRate 2026-12 x5); retried at EXECUTE. Idempotency proven: second full verify reproduced the Dec-12 state exactly with zero cache writes.

## Frontier
Incomplete from 2026-12-12 exactly; train+embargo+Dec01..11 complete. Identical to prior PREP (zero new upstream cells). Expected in PREP; EXECUTE requires complete=true before outcomes.

## Premium check
290 cells checked, 0 flagged, max median|close|=0.000603 (threshold 0.05).

## Staging helper
Pin-helper self-test: staged copies compile with all placeholder pins replaced in temp dir; unstaged eval fails closed with no eval JSON written; prereg-sha assert proven (source order) to precede any panel load. EXECUTE staging trap documented in helper docstring: INVALID_EVAL_SHA equals the eval-JSON sha256, known only after the eval run.

## Next required action
EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08: install requirements (numpy/pandas) -> backfill remainder (410 cells) -> frontier complete=true -> premium re-check 0 flagged over complete panel -> freeze EXECUTE prereg binding latest PREP prereg sha256 (see bindings) BEFORE outcomes -> stage eval/recompute with fclr_volfwd_staging_check helper (post-eval: INVALID_EVAL_SHA=eval-json sha256) -> heavy evaluation + independent recompute all_checks_match=true + evidence audit (+alias) + trigger under fclr_volfwd_ prefix, campaign FCLR-VOL-FWD-02-20261212T091813Z. Pre-January sessions: do NOT verify-and-stop; run a PREP-advance session only when new daily cells have actually published (check one HEAD first), otherwise fix EXECUTE-path bottlenecks with tested code.

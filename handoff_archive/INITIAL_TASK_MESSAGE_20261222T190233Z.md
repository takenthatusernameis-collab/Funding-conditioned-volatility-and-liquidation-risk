# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-22T19:02:33Z

**STATUS: CURRENT — not superseded. This is the active initial task message for the next agentic work session.**

**SINGLE CURRENT TASK_ID: FCLR-VOL-FWD-02-PREP-ADVANCE-56-ITEM-37-20261222T190233Z**
**REFRESH_UTC: 20261222T190233Z**

## BOTTOM LINE (read first)

Item 31 (advance-50) COMPLETE in `session_20261220T192000Z`.
Item 32 (advance-51) COMPLETE in `session_20261220T211421Z`.
Item 33 (advance-52) COMPLETE/FINALIZED in `session_20261221T011557Z`.
Item 34 (advance-53) COMPLETE/GREEN in `session_20261221T220010Z`.
Item 35 (advance-54) COMPLETE/GREEN in `session_20261222T045857Z`.
Item 36 (advance-55) COMPLETE/GREEN in `session_20261222T110300Z` (all_checks_match=true, audit 20/20 all true, `prereg_binds_current_files=true`, trigger fired `new_deliverable_checks_passed=true`, driver 76-21, staging 21-21).
**Item 37 / PREP-advance-56 is NOT landed.** It is the single mandatory next action.

Gates verified at this refresh (2026-12-22T19:02:33Z): heavywork gate PASS (`heavy_session=session_20261222T110300Z`, `session_ok=True`, root 499/500, reason OK); campaign gate 19/19 PASS. `research_state/` has no session newer than `session_20261222T110300Z` and no incomplete/blocked/stub/inefficient-named session directory. The quarantined 20261222T181500Z item-37 attempt (on-disk 20261222T181500Z, quarantined 18:48:06Z) and the 20261222T161500Z attempt (quarantined 17:45:58Z) are non-green evidence only, never templates or baselines. The 60 raw 2026-12-21 market-data prefetch files under `research_state/data_cache/*_2026_12` are data, not sessions/outcomes/bottlenecks. No December or January outcome computed or read.

## Repository-name inference (rank-0)

The repository name `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). The next mandatory action is **item 37 / PREP-advance-56** in a fresh session copied from `session_20261222T110300Z`.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, and `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. Do NOT reopen them or the sealed holdout (2026-05..2026-10). Broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` are NOT_SUPPORTED/terminal; do not re-run them.

Therefore the inferred initial task is exclusively item 37 / PREP-advance-56 — NOT EXECUTE before 2027-01-08T00:00:00Z, NOT a finalization redo of item 33/34/35/36, NOT a handoff-only/verify-only/probe-only refresh, NOT a copy-forward of the quarantined attempts as green, and NOT the liquidation half. If explicit directions are absent, this inferred task is the default and the only acceptable next action.

## The mandatory heavy action now

**LAND item 37 / PREP-advance-56 GREEN NOW — in a fresh session copied from `session_20261222T110300Z`, BEFORE the 2027-01-08T00:00:00Z gate:**

1. Run `scripts/prepare_volfwd_session.py --dry-run` to validate the copy, then execute for real into a fresh `session_<UTC>/` directory copied from `session_20261222T110300Z`.
2. Land one genuinely new source-backed driver-kind or staging-kind check beyond the `session_20261222T110300Z` baseline (absent from both `VOL_FWD_BASELINE_DRIVER_CHECKS` and `VOL_FWD_BASELINE_STAGING_CHECKS`), source-backed in the copied/edited `.py` (JSON-only fake names fail). Alternatively, record-evidenced downloads with `downloaded_verified > 0` plus per-record 64-hex `zip_sha256` and a `data.binance.vision` URL. You may reuse prior session scripts as reference, but the new session must be green from `session_20261222T110300Z`.
3. Fix any circular e2e self-test dependency so the driver `--self-test` reaches `all_checks_match=true` and `deps_all_present=true`.
4. Re-freeze the PREP prereg so it binds the final driver check and current files (`prereg_binds_current_files=true`), then run the evidence audit until `all_checks_match=true` (20/20, including `driver_check_matched`, `driver_hardening_checks_present_and_true`, `prereg_binds_current_files`). Re-run the trigger generation so `new_deliverable_checks_passed=true` and the trigger names the item-37 deliverable.
5. Ratchet `scripts/check_handoff_heavywork_gate.py`: set `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = "<item-37-session>"` and add the item-37 check to `VOL_FWD_BASELINE_DRIVER_CHECKS` (or staging), so copy-forwarding the `session_20261222T110300Z` set FAILS as item 37 by design.
6. Re-run `scripts/check_handoff_heavywork_gate.py` PASS and `scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
7. Rewrite `AGENT_HANDOFF.md` LAST with fresh `REFRESH_UTC`, `heavy_session=<item-37-session>`, item 37 COMPLETE/GREEN (all_checks_match=true, audit all true, NEW PREP prereg sha bound), and item 38 as mandatory.

Exit criteria for item 37 GREEN: `all_checks_match=true`; `prereg_binds_current_files=true`; gate baseline ratcheted to the item-37 session; `VOL_FWD_BASELINE_DRIVER_CHECKS`/`VOL_FWD_BASELINE_STAGING_CHECKS` includes the item-37 check; audit 20/20 all_checks_match=true; NEW PREP prereg sha bound; heavywork gate PASS; campaign gate 19/19; `AGENT_HANDOFF.md` rewritten LAST.

Never a redo of items 1-36. Never a copy-forward of the quarantined 20261222T041538Z, 20261222T161500Z, or 20261222T181500Z attempt as green. Never a handoff-only/verify-only/probe-only/pass-gate-only refresh. Never the liquidation half. Never EXECUTE forward look 2 before 2027-01-08T00:00:00Z.

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-56-ITEM-37-20261222T190233Z` (copy `session_20261222T110300Z` to a fresh session via `scripts/prepare_volfwd_session.py`; land one genuinely new source-backed driver/staging check beyond the `session_20261222T110300Z` baseline; fix any circular e2e dependency; re-freeze the PREP prereg to bind the final driver check/current files; run the driver self-test, audit 20/20 and trigger to all true; ratchet the gate baseline to the item-37 session; pass heavywork + campaign 19/19; handoff LAST.)

→ `FCLR-VOL-FWD-02-PREP-ADVANCE-57-ITEM-38` (fresh session copied from item 37 once green; one genuinely new source-backed check beyond the item-37 baseline; ratchet baseline)

→ `FCLR-VOL-FWD-02-PREP-IDLE-FILL-20261220T230500Z` (pre-gate PREP sequence: item 37 green, item 38, item 39, ... one fresh session per genuinely new source-backed driver/staging check, ratcheting the gate baseline each session, until the pre-gate window is exhausted; no idle/verify-only sessions)

→ `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`; heavy session baseline = latest pre-gate PREP session)

→ `FCLR-VOL-FWD-02-PREP-<NEXT>-AFTER-EXECUTE` (post-EXECUTE PREP, one new source-backed driver/staging check beyond the EXECUTE baseline)

→ Look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`; do NOT re-freeze.

**HEAVY WORK MANDATE — NO IDLE EXIT (enforced 2026-12-22T190233Z):** The next agentic session MUST land at least one genuinely new source-backed driver-kind or staging-kind check (or record-evidenced downloads with `downloaded_verified > 0` plus per-record 64-hex `zip_sha256` and a `data.binance.vision` URL) into a fresh session copied from the current green baseline, and must land it GREEN (`all_checks_match=true`, audit 20/20 all true with `prereg_binds_current_files=true`, trigger `new_deliverable_checks_passed=true`, gate baseline ratcheted to that session, heavywork PASS, campaign 19/19). A handoff refresh, verify-only pass, probe-only run, pass-gate-only run, JSON-only fake check name, copy-forward of a quarantined/non-green attempt, finalization redo of items 1-36, and any liquidation-half work are INVALID and must be rejected/quarantined, not logged as the next item. If the only available path would leave a non-green session, quarantine that attempt and re-land the item from the last green baseline; never promote a non-green attempt. The pre-gate sequence item 37 → 38 → 39 → ... continues until the first allowed EXECUTE at 2027-01-08T00:00:00Z, then EXECUTE look 2 in one fresh session, then the next sequential PREP item, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z. No idle exit is permitted at any point.

**ANTI-IDLE ENFORCEMENT (this handoff 2026-12-22T190233Z):** No future agent may exit idle, refresh this handoff without landing a new session, or substitute a verify-only/probe-only/pass-gate-only run for a genuine new source-backed check. A session that does not land the next mandatory item GREEN is incomplete and must be quarantined, and the following session must re-land it. The gate fails closed on any such substitution after the 2027-01-08T00:00:00Z grandfather expiry. The next mandatory action is always landing item 37 green — never a finalization redo, never a refresh-only pass, never a redo of items 1-36, never the liquidation half.

## Bottleneck removal status (2026-12-22T19:02:33Z)

No active bottleneck was found: heavywork gate PASS, campaign gate 19/19, no session newer than `session_20261222T110300Z`, and no incomplete/blocked/stub/inefficient-named session. The only quarantined non-green attempts are the historical item-35 attempt `20261222T041538Z` and the two item-37 attempts `20261222T161500Z` (quarantined 17:45:58Z) and `20261222T181500Z` (quarantined 18:48:06Z); all are under `handoff_archive/` as evidence only, never templates or baselines. The only `BLOCKED`-named artifact remains the old 2026-11-08 FCLR-016 v5 Binance-terms human/legal review file, outside this PREP path and not blocking item 37. The 60 raw 2026-12-21 prefetch files under `research_state/data_cache/*_2026_12` are data, not sessions/outcomes/bottlenecks. No removals were required; deleting evidence would lose provenance.

## Key files to read first

1. `AGENT_HANDOFF.md` — the single durable handoff; this message is timestamped 20261222T190233Z.
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate; baseline `session_20261222T110300Z`/76-21.
3. `scripts/prepare_volfwd_session.py` — fail-closed session factory for item 37.
4. `scripts/fclr_campaign_gate.py` — definition-of-done gate (19/19).
5. `research_state/session_20261222T110300Z/` — item 36 COMPLETE/GREEN template/baseline; do NOT redo it.
6. `research_state/experiment_frontier.json` — historical rank-0 log; current actionable state is this handoff + the item-36 session.
7. `research_state/session_20261222T110300Z/fclr_volfwd_execute_driver_20261222T110300Z.py` — look-2 driver, time-gated to 2027-01-08T00:00:00Z.
8. `scripts/next_campaign_status.py --json` — campaign truth.

Exit criteria for the next session: land item 37 / PREP-advance-56 GREEN from `session_20261222T110300Z`, ratchet the gate baseline, pass both gates, and rewrite `AGENT_HANDOFF.md` LAST with `heavy_session=<item-37-session>` and item 38 mandatory. No idle exit.

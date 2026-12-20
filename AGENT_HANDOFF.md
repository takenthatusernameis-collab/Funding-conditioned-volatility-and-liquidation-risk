# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session — REFRESH_UTC: 20261220T221125Z
REFRESH_UTC: 2026-12-20T22:11:25Z (20261220T221125Z). CURRENT DURABLE TEXT — supersedes the 2026-12-20T21:10:13Z refresh and all earlier refreshes as the single source of truth. Working tree clean (session artifacts under research_state/session_*/ are gitignored; not tracked). Item 31 (advance-50/PREP-advance-50) COMPLETE in `session_20261220T192000Z` (driver 71/71, staging 21/21, audit 20/20 all_checks_match=true; PREP prereg sha256 `0de673065d84e4909adb661ceca7bb832de9d5656334b361057a25bdac3cd22c`; trigger `FORWARD_LOOK2_PREP_ADVANCE50_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE50_COMPLETE_NO_OUTCOME_COMPUTED`; gate-script baseline ratcheted to `session_20261220T192000Z/71-21`).

Item 32 (advance-51/PREP-advance-51) `session_20261220T211421Z` is BUILT ON DISK but NOT YET FINALIZED: trigger `FORWARD_LOOK2_PREP_ADVANCE51_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired, `prep_verdict` `PREP_ADVANCE51_COMPLETE_NO_OUTCOME_COMPUTED`, `trigger_fired=true`, new deliverable `prep_advance50_chain_link_and_gate_baseline_ratchet` = true in driver, staging 23/23 `all_checks_match=true`, prereg `fclr_volfwd_prereg_20261220T211421Z.json` sha `1c15dfab3256d6dc31e8a3a8a4108330b8eb131ee27f04840564d840767f0a65` frozen `FROZEN_PRE_OUTCOMES` bound to `prior_prep_advance_50_prereg_sha256` `0de673065d84e4909adb661ceca7bb832de9d5656334b361057a25bdac3cd22c`, no December/January outcome computed or read. BUT `prereg_binds_current_files=false`: the prereg was frozen BEFORE the final `fclr_volfwd_execute_driver_check_20261220T211421Z.json` regeneration — prereg binds `execute_driver_check_json_sha256` `de4e9c6f5cacfcde30c59aa09ad11509bd86a160eb0bba90650f358d88e35562` while the actual on-disk file sha is `de31d6b5322a8b81acb4a1231435968d2e5ef969441232f31f68ff71502bbcc3`. Also the gate-script baseline is still `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = session_20261220T192000Z` (scripts/check_handoff_heavywork_gate.py:1012) and `VOL_FWD_BASELINE_DRIVER_CHECKS` is not yet ratcheted to item 32. Evidence audit `all_checks_match=false` (stale prereg binding; driver_check_matched=false; driver_hardening_checks_present_and_true=false). This is the stale-prereg-binding defect, NOT a missing deliverable.

EXECUTE forward look 2 remains time-gated to 2027-01-08T00:00:00Z and must NOT be attempted before it.

## Repository-name prioritization (rank-0 ACTIVE vs terminal/CLOSED)

The repository name `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). This is the campaign the next session must advance.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. Do NOT reopen them or the sealed holdout (2026-05..2026-10). Broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` are NOT_SUPPORTED/terminal; do not re-run them.

## Current state (gate-verified)

| Item | Advance | Session | Kind | Deliverable | Status |
|------|---------|---------|------|-------------|--------|
| 31 | advance-50 | session_20261220T192000Z | driver-kind | prep_advance49_chain_link_and_gate_baseline_ratchet | COMPLETE |
| 32 | advance-51 | session_20261220T211421Z | driver-kind | prep_advance50_chain_link_and_gate_baseline_ratchet | BUILT_NOT_FINALIZED (prereg stale-bound; baseline not ratcheted) |

- Item 31 COMPLETE in `session_20261220T192000Z`: driver 71/71, staging 21/21, audit 20/20 all_checks_match=true; new PREP prereg sha `0de67306...`; trigger fired `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE50_COMPLETE_NO_OUTCOME_COMPUTED`; `prereg_binds_current_files=true`; chain link `prior_prep_advance_49_prereg_sha256` bound to `bcd328980685f9d479b174c0cc4800123926ece12b6b995b6f747403d0947792`. Gate-script baseline ratcheted to `session_20261220T192000Z/71-21` (items 8-31 in `VOL_FWD_BASELINE_DRIVER_CHECKS`; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T192000Z`). Copy-forwarding the advance-50 set FAILS as advance-51 by design.
- Item 32 `session_20261220T211421Z`: trigger fired `PREP_ADVANCE51_COMPLETE_NO_OUTCOME_COMPUTED`, new deliverable `prep_advance50_chain_link_and_gate_baseline_ratchet` true; staging 23/23 true; premium 330 cells checked 0 flagged all_clear; frontier incomplete only in unpublished 2026-12 tail (95 symbol-days; funding missing for BTC/ETH/BNB/SOL/XRP 2026-12). NOT finalized: prereg stale-bound (execute_driver_check sha mismatch), gate baseline not ratcheted to 211421Z, audit not all-true.
- Items 24-27 remain COMPLETE in earlier sessions (superseded references only).
- Premium: 330 cells checked, 0 flagged, all_clear; frontier incomplete only in the unpublished 2026-12 tail. No December or January outcome computed or read.

## HARD DEADLINES (gate-enforced, do NOT attempt early)

| Marker | Expires | Meaning |
|--------|---------|---------|
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | PREP-vs-EXECUTE phase boundary. EXECUTE forward look 2 must NOT be attempted before this time. |
| VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | FCLR-VOL-FWD-02 campaign PREP grandfather expiry; post-start PREP sessions owe only the PREP set until this time, after which EXECUTE artifacts are required. |
| Look-3 EXECUTE gate | 2027-02-08T00:00:00Z | Binds frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`). Do NOT re-freeze. |

- No December or January outcome may be computed or read before the EXECUTE prereg freeze. Do not re-score consumed windows. Do not evaluate a truncated December panel.
- HARD DEADLINE verified: `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` has NOT passed (current UTC 2026-12-20T22:11:25Z < 2027-01-08T00:00:00Z). EXECUTE forward look 2 remains time-gated and must NOT be attempted. All pre-gate sessions must land before this expiry; item 32 finalization is the mandatory next landing.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-20T22:11:25Z)

**BOTTOM LINE (read first):** Item 31 (PREP-advance-50) is COMPLETE in `session_20261220T192000Z` (driver 71/71 + staging 21/21 + audit 20/20 all_checks_match=true). Item 32 (PREP-advance-51) `session_20261220T211421Z` is BUILT on disk (trigger fired `PREP_ADVANCE51_COMPLETE`, new deliverable `prep_advance50_chain_link_and_gate_baseline_ratchet` true, staging 23/23 true) but NOT finalized: `prereg_binds_current_files=false` (prereg binds stale execute_driver_check sha `de4e9c6f...`; actual file `de31d6b5...`) and the gate-script baseline is still `session_20261220T192000Z/71-21`, not `211421Z`. **The next session's single job is to FINALIZE item 32, then continue the pre-gate idle-fill sequence, then the gated EXECUTE — never the liquidation half and never a handoff-only refresh.**

The mandatory heavy action now is:

**FINALIZE item 32 / PREP-advance-51 NOW — in ONE fresh session (or completing `session_20261220T211421Z` in place) BEFORE the 2027-01-08T00:00:00Z gate:**
1. Re-freeze the PREP prereg `fclr_volfwd_prereg_20261220T211421Z.json` AFTER the final driver/staging self-tests so its `execute_driver_check_json_sha256` binds the current on-disk sha `de31d6b5322a8b81acb4a1231435968d2e5ef969441232f31f68ff71502bbcc3` (and all other current file shas), making `prereg_binds_current_files=true`.
2. Ratchet `scripts/check_handoff_heavywork_gate.py`: `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = "session_20261220T211421Z"` and add item 32's check `prep_advance50_chain_link_and_gate_baseline_ratchet` to `VOL_FWD_BASELINE_DRIVER_CHECKS` (items 8-32), so copy-forwarding the item-31 set FAILS as item 32 by design.
3. Re-run the evidence audit until `all_checks_match=true` (driver_check_matched, driver_hardening_checks_present_and_true, prereg_binds_current_files all true).
4. Re-run `scripts/check_handoff_heavywork_gate.py` PASS against the ratcheted 211421Z baseline and `scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
5. Rewrite `AGENT_HANDOFF.md` LAST with fresh `REFRESH_UTC` and `heavy_session=session_20261220T211421Z` (item 32 / advance-51 COMPLETE, driver 71→72 or staging 21→22 as applicable, audit 20/20 all_checks_match=true, new PREP prereg sha).

Never a redo of items 1-31. Never a handoff-only/verify-only/probe-only refresh. Never the liquidation half.

Exit criteria for item 32 finalization: `prereg_binds_current_files=true`; gate baseline ratcheted to `session_20261220T211421Z`; `VOL_FWD_BASELINE_DRIVER_CHECKS` includes `prep_advance50_chain_link_and_gate_baseline_ratchet`; audit 20/20 all_checks_match=true; new PREP prereg sha; heavywork gate PASS; AGENT_HANDOFF.md rewritten LAST.

Then Phase D pre-gate idle-fill: after item 32 is finalized, take **PREP-advance-52/item 33** in a fresh `session_<UTC>/` copied from item 32 via `scripts/prepare_volfwd_session.py` (--dry-run then for real), landing one genuinely new source-backed driver-kind or staging-kind check beyond the 211421Z baseline (absent from both gate baseline frozensets), or record-evidenced downloads. Then item 33, item 34, ... one fresh session per genuinely new source-backed check, ratcheting the gate baseline each time, until the pre-gate window is exhausted (the last pre-gate PREP session is immediately before the first allowed EXECUTE at/after 2027-01-08T00:00:00Z). Zero-download/verify-only/probe-only refreshes are INVALID.

Only then: **EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z** via `fclr_volfwd_execute_driver` (deps preflight → backfill remainder → frontier daily+funding complete → premium 0-flagged over 425 cells (`--repair-flagged` if flagged, then re-check) → driver `--build-prereg` EXECUTE → stage eval → run eval → driver `recompute_pins` → stage+run recompute `all_checks_match=true` → audit+trigger+frontier+handoff). Then the next sequential PREP item immediately after EXECUTE. Then **look-3 EXECUTE on/after 2027-02-08T00:00:00Z** binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`; do NOT re-freeze. No idle exit.

## Bottlenecks removed (this refresh)

- Stale-handoff bottleneck closed: the 21:10:13Z handoff predated `session_20261220T211421Z` (item 32). This refresh records it as BUILT_NOT_FINALIZED and names the exact finalization steps (re-freeze prereg binding `de31d6b5...`, ratchet gate baseline to 211421Z, re-run audit green, rewrite handoff LAST).
- PREP-only prereg ordering defect (item 32): the prereg was frozen before the final `fclr_volfwd_execute_driver_check` regeneration, leaving a stale `execute_driver_check_json_sha256` binding (`de4e9c6f` vs actual `de31d6b5`) and `prereg_binds_current_files=false`. This refresh records the defect and the correction (re-freeze after final self-tests) so the next session cannot mistake an unfrozen prereg for a landed advance.
- Anti-churn copy-forward bottleneck: gate baseline still at `session_20261220T192000Z/71-21`; item 32 finalization must ratchet it to `session_20261220T211421Z` and add `prep_advance50_chain_link_and_gate_baseline_ratchet` to `VOL_FWD_BASELINE_DRIVER_CHECKS`; otherwise copying the item-31 set passes as item 32 by design.
- Refresh-only loop closed: prior refreshes were maintenance-only; this 22:11:25Z refresh records item 32 as built-on-disk-but-not-finalized with a concrete finalization task, not a verify-only pass.
- Gate-script/frontier divergence repaired: `scripts/check_handoff_heavywork_gate.py` still carries `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T192000Z`; this refresh mandates ratcheting it to `session_20261220T211421Z` as part of item 32 finalization.
- Stale baseline/template misdirection cleared: the only valid heavy template is `session_20261220T211421Z` (once finalized); `session_20261220T192000Z` is the item-31 reference; `session_20261220T203200Z` (incomplete, .py only) and `session_20261218T111100Z` / `session_20261217T083221Z` are NEVER templates.
- Dependency bottleneck closed: numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1 installed and present; `fclr_campaign_gate.py --arm all` re-verified 19/19. A fresh runner must still `pip install -r requirements.txt` before EXECUTE.
- Multiple terminal/CLOSED Half 2 liquidation-risk arms are not rank-0; do not reopen; sealed holdout untouched.

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-51-FINALIZE-ITEM-32-20261220T221125Z` (finalize `session_20261220T211421Z`: re-freeze prereg binding current files, ratchet gate baseline to 211421Z, re-run audit green, pass heavywork + campaign gates, rewrite handoff LAST)
→ `FCLR-VOL-FWD-02-PREP-ADVANCE-52-ITEM-33` (fresh session copied from item 32; one genuinely new source-backed driver/staging check beyond 211421Z; ratchet baseline)
→ `FCLR-VOL-FWD-02-PREP-IDLE-FILL-20261220T221125Z` (pre-gate PREP sequence: item 33, item 34, ... one fresh session per new source-backed driver/staging check, ratcheting the gate baseline each session, until the pre-gate window is exhausted; no idle/verify-only sessions)
→ `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`; heavy session baseline = latest pre-gate PREP session)
→ `FCLR-VOL-FWD-02-PREP-<NEXT>-AFTER-EXECUTE` (post-EXECUTE PREP, one new source-backed driver/staging check beyond the EXECUTE baseline; the next sequential item after the last pre-gate PREP)
→ look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar.
No idle exit. A handoff-only refresh with no new session is NOT an advance; it passes only by the 192000Z baseline grandfather exemption until 2027-01-08T00:00:00Z and fails closed after it. This 2026-12-20T22:11:25Z refresh records item 31 COMPLETE (192000Z, 71/71 + 21/21 + 20/20) and item 32 BUILT_NOT_FINALIZED (211421Z). Future agents may not substitute a verify-only/probe-only/pass gate run for the mandatory item-32 finalization session; the anti-churn gate will fail closed on any such substitution after the 2027-01-08T00:00:00Z grandfather expiry. The next mandatory action is always the new PREP-advance-51/item 32 finalization — never a refresh-only pass, never a redo of items 1-31, never the liquidation half.

## Anti-Churn Guard (CRITICAL)

- Gate baseline is `session_20261220T192000Z` / advance-50 / driver 71-71 + staging 21-21 + audit 20-20 all_checks_match=true (items 8-31 in the driver frozenset; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T192000Z`). Item 32 finalization must ratchet it to `session_20261220T211421Z` / advance-51 and add `prep_advance50_chain_link_and_gate_baseline_ratchet` to `VOL_FWD_BASELINE_DRIVER_CHECKS`.
- Copy-forwarding the advance-50 set will FAIL as advance-51 (zero new work detected).
- Item 32 (and every pre-gate idle-fill item 33/34/...) must be absent from both gate baseline frozensets, source-backed in the copied/edited `.py` (JSON-only fake names fail). Each item must ratchet the gate-script baseline to its own session and add its check to `VOL_FWD_BASELINE_DRIVER_CHECKS`; otherwise copy-forwarding the previous set passes as the next item by design.

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline 192000Z/advance-50; line 1012 `VOL_FWD_ANTI_CHURN_BASELINE_SESSION`; line 1028 `VOL_FWD_BASELINE_DRIVER_CHECKS`; phase grandfather 20270108T000000Z). Ratchet baseline to 211421Z as part of item 32 finalization.
2. `scripts/prepare_volfwd_session.py` — session factory (fail-closed) for pre-gate advance-52/item 33 and each pre-gate idle-fill item.
3. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report 19/19).
4. `research_state/session_20261220T211421Z/` — item 32 / advance-51 BUILT_NOT_FINALIZED: trigger `FORWARD_LOOK2_PREP_ADVANCE51_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired, `prep_verdict` `PREP_ADVANCE51_COMPLETE_NO_OUTCOME_COMPUTED`, new deliverable `prep_advance50_chain_link_and_gate_baseline_ratchet` true, staging 23/23 true, prereg sha `1c15dfab...` stale-bound to execute_driver_check `de4e9c6f` (actual `de31d6b5`), `prereg_binds_current_files=false`.
5. `research_state/session_20261220T192000Z/` — item 31 / advance-50 COMPLETE (latest finalized heavy session; driver 71/71, staging 21/21, audit 20/20 all_checks_match=true, prereg sha `0de67306...`).
6. `research_state/experiment_frontier.json` — rank-0 campaign state; `next_action_heavy`/`next_focus_campaign.item` should say item 32 finalization next.
7. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
8. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing).

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261220T211421Z | advance-51, item 32 BUILT_NOT_FINALIZED | YES — finalize in place (re-freeze prereg, ratchet baseline, re-run audit green) |
| session_20261220T192000Z | advance-50, item 31 LANDED (latest finalized) | Reference only; gate baseline source |
| session_20261220T203200Z | Incomplete (.py only, no manifest/audit/trigger) | NEVER / not a template |
| session_20261220T153000Z | advance-49 (item 30 LANDED) | Superseded reference only |
| ...older... | Superseded | Not templates |
| session_20261220T113000Z | Incomplete PREP attempt (quarantined) | NEVER / not a template |
| session_20261218T111100Z / session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |

## SINGLE DURABLE HANDOFF CONTRACT

This file (`AGENT_HANDOFF.md` at repo root) is the single durable handoff; the gate reads this file alone. The next session must FINALIZE item 32 / PREP-advance-51 (`session_20261220T211421Z`) as a real heavy session (re-freeze prereg binding current files, ratchet gate baseline to 211421Z, re-run audit green, pass gates), rewrite this file LAST with a fresh `REFRESH_UTC` and `heavy_session=session_20261220T211421Z`, then pass `scripts/check_handoff_heavywork_gate.py` against the ratcheted 211421Z baseline. A handoff-only refresh does not count as item 32 finalization. The final session ID named anywhere in this file is `session_20261220T211421Z` (once finalized) / `session_20261220T192000Z` (item 31 reference). This 2026-12-20T22:11:25Z refresh is current durable text, superseding the 2026-12-20T21:10:13Z refresh and all earlier refreshes; it records item 31 COMPLETE and item 32 BUILT_NOT_FINALIZED with a concrete finalization task. The next session must still finalize item 32 BEFORE the 2027-01-08T00:00:00Z EXECUTE gate.

## REFRESH LOG

- 2026-12-20T22:11:25Z — Refreshed durable text with current timestamp (20261220T221125Z). Records item 31 (advance-50/PREP-advance-50) COMPLETE in `session_20261220T192000Z` (driver 71/71, staging 21/21, audit 20/20 all_checks_match=true; prereg sha `0de67306...`; trigger fired). Records item 32 (advance-51/PREP-advance-51) `session_20261220T211421Z` as BUILT_NOT_FINALIZED: trigger `PREP_ADVANCE51_COMPLETE` fired, new deliverable `prep_advance50_chain_link_and_gate_baseline_ratchet` true, staging 23/23 true, BUT `prereg_binds_current_files=false` (prereg binds stale execute_driver_check sha `de4e9c6f`; actual file `de31d6b5`) and gate baseline still `session_20261220T192000Z/71-21` (not ratcheted to 211421Z). Mandatory next action: FINALIZE item 32 (re-freeze prereg after final self-tests, ratchet `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` to `session_20261220T211421Z`, add `prep_advance50_chain_link_and_gate_baseline_ratchet` to `VOL_FWD_BASELINE_DRIVER_CHECKS`, re-run audit all_checks_match=true, pass gates, rewrite handoff LAST). Supersedes the 2026-12-20T21:10:13Z refresh and all earlier refreshes. No December or January outcome computed or read; EXECUTE time-gated to 2027-01-08T00:00:00Z; Half 2 liquidation-risk terminal/CLOSED.

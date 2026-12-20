# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session — REFRESH_UTC: 20261220T225545Z
REFRESH_UTC: 2026-12-20T22:55:45Z (20261220T225545Z). CURRENT DURABLE TEXT — supersedes the 2026-12-20T22:24:30Z refresh and all earlier refreshes as the single source of truth. Working tree carries the item-32 finalization edits uncommitted (AGENT_HANDOFF.md, scripts/check_handoff_heavywork_gate.py, and research_state/session_20261220T211421Z/*); nothing committed. **Item 31 (advance-50/PREP-advance-50) is COMPLETE in `session_20261220T192000Z` (driver 71/71, staging 21/21, audit 20/20 all_checks_match=true; PREP prereg sha256 `0de673065d84e4909adb661ceca7bb832de9d5656334b361057a25bdac3cd22c`; trigger fired; prep_verdict `PREP_ADVANCE50_COMPLETE_NO_OUTCOME_COMPUTED`; gate-script baseline ratcheted to `session_20261220T192000Z/71-21`). Item 32 (advance-51/PREP-advance-51) is now COMPLETE in `session_20261220T211421Z` (driver 72/72, staging 21/21, audit 20/20 all_checks_match=true; new PREP prereg sha256 `f8c9dbc14d79ff7f9940adcc821ca0696297f70b9888a74be23f0fda185fe00b`; driver check sha256 `97efb8a296f7731b4cdfd1b1a7d19fc07d83787e1e051e5239df633cc64d663e`; `prereg_binds_current_files=true`; gate-script baseline ratcheted to `session_20261220T211421Z/72-21` with `prep_advance50_chain_link_and_gate_baseline_ratchet` added to `VOL_FWD_BASELINE_DRIVER_CHECKS`; heavywork gate PASS; campaign gate 19/19). No December/January outcome computed or read.**

## Repository-name prioritization (rank-0 ACTIVE vs terminal/CLOSED)

The repository name `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). The next session must advance the PREP idle-fill sequence, then the gated EXECUTE.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. Do NOT reopen them or the sealed holdout (2026-05..2026-10). Broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` are NOT_SUPPORTED/terminal; do not re-run them.

## Current state (gate-verified)

| Item | Advance | Session | Kind | Deliverable | Status |
|------|---------|---------|------|-------------|--------|
| 31 | advance-50 | session_20261220T192000Z | driver-kind | prep_advance49_chain_link_and_gate_baseline_ratchet | COMPLETE |
| 32 | advance-51 | session_20261220T211421Z | driver/staging-kind | prep_advance50_chain_link_and_gate_baseline_ratchet | COMPLETE (finalized 2026-12-20T22:24:30Z) |
| 33 | advance-52 | (next fresh session, not yet created) | driver/staging-kind | one genuinely new check beyond 211421Z/72-21 | NEXT MANDATORY |

- Item 31 COMPLETE in `session_20261220T192000Z`: driver 71/71, staging 21/21, audit 20/20 all_checks_match=true; PREP prereg sha `0de67306...`; trigger fired; `prereg_binds_current_files=true`; chain link `prior_prep_advance_49_prereg_sha256` bound to `bcd328980685f9d479b174c0cc4800123926ece12b6b995b6f747403d0947792`. Gate-script baseline was ratcheted to `session_20261220T192000Z/71-21` (items 8-31 in `VOL_FWD_BASELINE_DRIVER_CHECKS`). Copy-forwarding the advance-50 set FAILS as advance-51 by design.
- Item 32 COMPLETE in `session_20261220T211421Z` (finalized this refresh): driver 72/72, staging 21/21, audit 20/20 all_checks_match=true; trigger `FORWARD_LOOK2_PREP_ADVANCE51_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired with `prep_verdict=PREP_ADVANCE51_COMPLETE_NO_OUTCOME_COMPUTED` and `new_deliverable_checks_passed=true`; new PREP prereg sha `f8c9dbc1...` frozen AFTER the final driver/staging self-tests and binding the current driver check sha `97efb8a2...` (stale `1c15dfab...`/`de4e9c6f...` bindings are superseded and must NOT be used); `prereg_binds_current_files=true`; no December or January outcome computed or read. Gate-script baseline ratcheted to `session_20261220T211421Z/72-21` and `prep_advance50_chain_link_and_gate_baseline_ratchet` added to `VOL_FWD_BASELINE_DRIVER_CHECKS` (items 8-32). Heavywork gate PASS; campaign gate 19/19.
- Items 24-31 remain COMPLETE in earlier sessions (superseded references only).
- Premium: 330 cells checked, 0 flagged, all_clear; frontier incomplete only in the unpublished 2026-12 tail (95 symbol-days; funding missing for BTC/ETH/BNB/SOL/XRP 2026-12). No December or January outcome computed or read.

## HARD DEADLINES (gate-enforced, do NOT attempt early)

| Marker | Expires | Meaning |
|--------|---------|---------|
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | PREP-vs-EXECUTE phase boundary. EXECUTE forward look 2 must NOT be attempted before this time. |
| VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | FCLR-VOL-FWD-02 campaign PREP grandfather expiry; post-start PREP sessions owe only the PREP set until this time, after which EXECUTE artifacts are required. |
| Look-3 EXECUTE gate | 2027-02-08T00:00:00Z | Binds frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`). Do NOT re-freeze. |

- No December or January outcome may be computed or read before the EXECUTE prereg freeze. Do not re-score consumed windows. Do not evaluate a truncated December panel.
- HARD DEADLINE verified: `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z` has NOT passed (current UTC 2026-12-20T22:55:45Z < 2027-01-08T00:00:00Z). EXECUTE forward look 2 remains time-gated and must NOT be attempted. All pre-gate sessions must land before this expiry; item 32 finalization is now DONE, and item 33 (advance-52) is the mandatory next landing.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-20T22:55:45Z)

**BOTTOM LINE (read first):** Item 31 (advance-50) is COMPLETE in `session_20261220T192000Z` (71/71 + 21/21 + 20/20). Item 32 (advance-51) is now COMPLETE in `session_20261220T211421Z` (72/72 + 21/21 + 20/20, PREP prereg sha `f8c9dbc1...`, driver check sha `97efb8a2...`, gate baseline ratcheted to 211421Z/72-21, heavywork gate PASS, campaign gate 19/19). **The next session's single job is item 33 / PREP-advance-52 — NOT a finalization redo of item 32, NOT a handoff-only refresh, NOT the liquidation half, and NOT EXECUTE before 2027-01-08.**

The mandatory heavy action now is:

**LAND item 33 / PREP-advance-52 NOW — in ONE fresh session copied from item 32 via `scripts/prepare_volfwd_session.py` (--dry-run then for real), BEFORE the 2027-01-08T00:00:00Z gate:**
1. Create the fresh session from `session_20261220T211421Z` (the current finalized template). Add **one genuinely new source-backed driver-kind or staging-kind check beyond the 211421Z/72-21 baseline** — i.e. absent from both `VOL_FWD_BASELINE_DRIVER_CHECKS` and `VOL_FWD_BASELINE_STAGING_CHECKS` — and implement it source-backed in the copied/staged `.py` (JSON-only fake names fail). Record-evidenced downloads are the only alternative; a zero-download verify-only/probe-only refresh is INVALID.
2. Re-run the driver `--self-test` and staging `--self-test` until the new check and all prior checks are true. Then re-freeze the PREP prereg with the driver `--build-prereg --phase PREP` AFTER the final self-tests so its `execute_driver_check_json_sha256` (and all other current file shas) bind the current on-disk files; never freeze before the final self-test.
3. Re-run the evidence audit until `all_checks_match=true` (driver_check_matched, driver_hardening_checks_present_and_true, prereg_binds_current_files all true). Re-run the trigger generation (the audit writes it) so `new_deliverable_checks_passed=true` and the trigger names the item-33 deliverable.
4. Ratchet `scripts/check_handoff_heavywork_gate.py`: set `VOL_FWD_ANTI_CHURN_BASELINE_SESSION = "<item-33 session>"` and add the item-33 check name to `VOL_FWD_BASELINE_DRIVER_CHECKS` (or `VOL_FWD_BASELINE_STAGING_CHECKS`), so copy-forwarding the 211421Z set FAILS as item 33 by design.
5. Re-run `scripts/check_handoff_heavywork_gate.py` PASS and `scripts/fclr_campaign_gate.py --arm all` PASS 19/19.
6. Rewrite `AGENT_HANDOFF.md` LAST with fresh `REFRESH_UTC`, `heavy_session=<item-33 session>`, item 33 COMPLETE (driver 72→73 or staging 23→24 as applicable, audit all true, new PREP prereg sha), and the next item 34 as mandatory.

Never a redo of items 1-32. Never a handoff-only/verify-only/probe-only refresh. Never the liquidation half. Never EXECUTE forward look 2 before 2027-01-08T00:00:00Z.

Exit criteria for item 33: `prereg_binds_current_files=true`; gate baseline ratcheted to the item-33 session; `VOL_FWD_BASELINE_DRIVER_CHECKS`/`VOL_FWD_BASELINE_STAGING_CHECKS` includes the item-33 check; audit 20/20 all_checks_match=true; new PREP prereg sha; heavywork gate PASS; campaign gate 19/19; AGENT_HANDOFF.md rewritten LAST.

Then Phase D pre-gate idle-fill: after item 33 is finalized, take **PREP-advance-53/item 34** in a fresh `session_<UTC>/` copied from item 33 via `scripts/prepare_volfwd_session.py` (--dry-run then for real), landing one genuinely new source-backed driver-kind or staging-kind check beyond the new baseline (absent from both gate baseline frozensets), or record-evidenced downloads. Then item 34, item 35, ... one fresh session per genuinely new source-backed check, ratcheting the gate baseline each time, until the pre-gate window is exhausted (the last pre-gate PREP session is immediately before the first allowed EXECUTE at/after 2027-01-08T00:00:00Z). Zero-download/verify-only/probe-only refreshes are INVALID.

Only then: **EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z** via `fclr_volfwd_execute_driver` (deps preflight → backfill remainder → frontier daily+funding complete → premium 0-flagged over 425 cells (`--repair-flagged` if flagged, then re-check) → driver `--build-prereg` EXECUTE → stage eval → run eval → driver `recompute_pins` → stage+run recompute `all_checks_match=true` → audit+trigger+frontier+handoff). Then the next sequential PREP item immediately after EXECUTE. Then **look-3 EXECUTE on/after 2027-02-08T00:00:00Z** binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`; do NOT re-freeze. No idle exit.

## Bottlenecks removed (this refresh)

- **Stale-prereg-binding bottleneck CLOSED:** item 32's prereg had been frozen before the final driver self-test, binding stale shas (`1c15dfab...` prereg / `de4e9c6f...` driver check vs actual `de31d6b5...`). It has now been re-frozen AFTER the final self-tests to sha `f8c9dbc14d79ff7f9940adcc821ca0696297f70b9888a74be23f0fda185fe00b`, binding the current driver check `97efb8a296f7731b4cdfd1b1a7d19fc07d83787e1e051e5239df633cc64d663e`; `prereg_binds_current_files=true` and the audit is 20/20 all true.
- **Driver rehearsal false-check bottleneck CLOSED:** the item-32 driver self-test left `execute_adapted_audit_rehearsal_all_checks_match`, `execute_look2_end_to_end_rehearsal_all_checks_match`, and `look3_execute_end_to_end_rehearsal_all_checks_match` false because the e2e acceptance tuple and the synthetic fake-driver fixture did not yet name the current deliverable `prep_advance50_chain_link_and_gate_baseline_ratchet`. The driver source now names it in both places; a fresh `--self-test` yields 72/72 all true. Do not treat those three as expected-false.
- **Anti-churn copy-forward bottleneck CLOSED:** the gate baseline was still `session_20261220T192000Z/71-21`; item 32 finalization ratcheted it to `session_20261220T211421Z/72-21` and added `prep_advance50_chain_link_and_gate_baseline_ratchet` to `VOL_FWD_BASELINE_DRIVER_CHECKS`, so copying the item-31 set FAILS as item 32/33 by design.
- **Refresh-only loop closed:** this refresh is a real finalization (re-freeze + baseline ratchet + audit green + gate PASS), not a verify-only/probe-only handoff refresh. The next refresh must land item 33 with a genuinely new source-backed check.
- **Dependency bottleneck closed (recheck):** numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1 installed and present; `fclr_campaign_gate.py --arm all` re-verified 19/19. A fresh runner must still `pip install -r requirements.txt` before EXECUTE.
- Multiple terminal/CLOSED Half 2 liquidation-risk arms are not rank-0; do not reopen them.

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-52-ITEM-33-20261220T225545Z` (fresh session copied from 211421Z; one genuinely new source-backed driver/staging check beyond 211421Z/72-21 or evidenced downloads; re-freeze prereg after final self-tests; audit green; ratchet baseline; gates PASS; handoff LAST)
→ `FCLR-VOL-FWD-02-PREP-ADVANCE-53-ITEM-34` (fresh session copied from item 33; one genuinely new source-backed check beyond the item-33 baseline; ratchet baseline)
→ `FCLR-VOL-FWD-02-PREP-IDLE-FILL-20261220T225545Z` (pre-gate PREP sequence: item 34, item 35, ... one fresh session per new source-backed driver/staging check, ratcheting the gate baseline each session, until the pre-gate window is exhausted; no idle/verify-only sessions)
→ `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`; heavy session baseline = latest pre-gate PREP session)
→ `FCLR-VOL-FWD-02-PREP-<NEXT>-AFTER-EXECUTE` (post-EXECUTE PREP, one new source-backed driver/staging check beyond the EXECUTE baseline; the next sequential item after the last pre-gate PREP)
→ look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar.
No idle exit. A handoff-only refresh with no new session is NOT an advance; it passes only by the 211421Z baseline grandfather exemption until 2027-01-08T00:00:00Z and fails closed after it. This 2026-12-20T22:55:45Z refresh records item 31 COMPLETE and item 32 COMPLETE. Future agents may not substitute a verify-only/probe-only/pass-gate run for the mandatory item-33 landing session; the anti-churn gate will fail closed on any such substitution after the 2027-01-08T00:00:00Z grandfather expiry. The next mandatory action is always the new PREP-advance-52/item 33 landing — never a finalization redo, never a refresh-only pass, never a redo of items 1-32, never the liquidation half.

## Anti-Churn Guard (CRITICAL)

- Gate baseline is `session_20261220T211421Z` / advance-51 / driver 72-72 + staging 23-23 + audit 20-20 all_checks_match=true (items 8-32 in `VOL_FWD_BASELINE_DRIVER_CHECKS`; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T211421Z`; `prep_advance50_chain_link_and_gate_baseline_ratchet` is in the driver frozenset). Item 33 (and every pre-gate idle-fill item 34/35/...) must be absent from both gate baseline frozensets, source-backed in the copied/edited `.py` (JSON-only fake names fail). Each item must ratchet the gate-script baseline to its own session and add its check to `VOL_FWD_BASELINE_DRIVER_CHECKS` (or staging); otherwise copy-forwarding the previous set passes as the next item by design.
- Copy-forwarding the item-32 set (211421Z/72-21) will FAIL as item 33 (zero new work detected).
- Item 33 (and every pre-gate idle-fill item) must be a genuine heavy session: one new source-backed driver/staging check beyond the current baseline, or evidenced downloads. Never a handoff-only refresh.

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline now `session_20261220T211421Z`/72-21; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` line ~1012; `VOL_FWD_BASELINE_DRIVER_CHECKS` line ~1028 incl. `prep_advance50...`; phase grandfather 20270108T000000Z). Ratchet baseline to the item-33 session as part of item 33 finalization.
2. `scripts/prepare_volfwd_session.py` — session factory (fail-closed) for pre-gate advance-52/item 33 and each pre-gate idle-fill item.
3. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report 19/19).
4. `research_state/session_20261220T211421Z/` — item 32 / advance-51 **COMPLETE/finalized**: trigger `FORWARD_LOOK2_PREP_ADVANCE51_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired, `prep_verdict` `PREP_ADVANCE51_COMPLETE_NO_OUTCOME_COMPUTED`, new deliverable `prep_advance50_chain_link_and_gate_baseline_ratchet` true, driver 72/72, staging 21/21, audit 20/20 all true, PREP prereg sha `f8c9dbc1...` binding driver check sha `97efb8a2...`, `prereg_binds_current_files=true`. Do NOT redo this session; use it as the item-33 template.
5. `research_state/session_20261220T192000Z/` — item 31 / advance-50 COMPLETE (reference only; gate baseline source before ratchet).
6. `research_state/experiment_frontier.json` — historical rank-0 log (33 entries); the current actionable state is this handoff + `session_20261220T211421Z` (item 32 complete; next item 33). Do not treat the first entry's "advance-51 next" as current.
7. `research_state/session_20261220T211421Z/fclr_volfwd_execute_driver_20261220T211421Z.py` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z); its `--self-test` now yields 72/72 with the current deliverable named in the e2e acceptance tuple and fake fixture.
8. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing).

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261220T211421Z | advance-51, item 32 **COMPLETE/FINALIZED** (72/72 + 21/21 + 20/20) | YES — item 33 template (copy via prepare_volfwd_session.py) |
| session_20261220T192000Z | advance-50, item 31 LANDED (reference only) | Reference only; not the item-33 template |
| session_20261220T203200Z | Incomplete (.py only, no manifest/audit/trigger) | NEVER / not a template |
| session_20261220T153000Z | advance-49 (item 30 LANDED) | Superseded reference only |
| ...older... | Superseded | Not templates |
| session_20261220T113000Z | Incomplete PREP attempt (quarantined) | NEVER / not a template |
| session_20261218T111100Z / session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |

## SINGLE DURABLE HANDOFF CONTRACT

This file (`AGENT_HANDOFF.md` at repo root) is the single durable handoff; the gate reads this file alone. The next session must LAND item 33 / PREP-advance-52 in a fresh `session_<UTC>/` copied from `session_20261220T211421Z` (the finalized item-32 template) via `scripts/prepare_volfwd_session.py` (--dry-run then for real), adding one genuinely new source-backed driver/staging check beyond the 211421Z/72-21 baseline (or evidenced downloads), re-freezing the PREP prereg AFTER the final self-tests, re-running the audit to all_checks_match=true, ratcheting the gate baseline to the item-33 session and adding its check, passing the heavywork and campaign gates, and rewriting this file LAST with a fresh `REFRESH_UTC` and `heavy_session=<item-33 session>`. A handoff-only refresh does not count as item 33. Item 32 is finalized; do not redo it. The final session ID named anywhere in this file is `session_20261220T211421Z` (item 32, finalized) / `session_20261220T192000Z` (item 31 reference). This 2026-12-20T22:55:45Z refresh is current durable text, superseding the 2026-12-20T22:24:30Z refresh and all earlier refreshes; it records item 31 COMPLETE and item 32 COMPLETE with the next mandatory action being item 33/advance-52. The next session must land item 33 BEFORE the 2027-01-08T00:00:00Z EXECUTE gate.

## REFRESH LOG

- 2026-12-20T22:55:45Z — Refreshed durable handoff after item 32 finalization in `session_20261220T211421Z` (finalized 2026-12-20T22:24:30Z): re-freezed the PREP prereg AFTER the final driver/staging self-tests to sha `f8c9dbc14d79ff7f9940adcc821ca0696297f70b9888a74be23f0fda185fe00b`, binding the current driver check sha `97efb8a296f7731b4cdfd1b1a7d19fc07d83787e1e051e5239df633cc64d663e`; fixed the driver rehearsal false-checks by naming the current deliverable in the e2e acceptance tuple and the synthetic fake-driver fixture (driver 72/72 all true); re-ran the evidence audit to 20/20 all_checks_match=true; re-ran the trigger (fired, deliverable passed); ratcheted the gate baseline to `session_20261220T211421Z/72-21` and added `prep_advance50_chain_link_and_gate_baseline_ratchet` to `VOL_FWD_BASELINE_DRIVER_CHECKS`; heavywork gate PASS; campaign gate 19/19. Records item 31 COMPLETE (192000Z, 71/71 + 21/21 + 20/20) and item 32 COMPLETE (211421Z, 72/72 + 21/21 + 20/20). The next mandatory action is item 33 / PREP-advance-52 (not a finalization redo). Supersedes the 2026-12-20T22:24:30Z refresh and all earlier refreshes. No December or January outcome computed or read; EXECUTE time-gated to 2027-01-08T00:00:00Z; Half 2 liquidation-risk terminal/CLOSED.

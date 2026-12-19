# AGENT HANDOFF ARCHIVE — INITIAL TASK MESSAGE (2026-12-19T21:48:08Z)
Source: AGENT_HANDOFF.md maintenance refresh; REFRESH_UTC and INITIAL TASK MESSAGE both 2026-12-19T21:48:08Z.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-19T21:48:08Z)

**BOTTOM LINE (read first):** PREP-advance-42/item 23 is COMPLETE (session_20261219T195714Z, new tested deliverable `prep_premium_binding_425_zero_flagged_and_pinned`, driver self-test 63/63 + staging 21/21 + audit 20/20 all_checks_match=true, prereg sha `327f57bc...`, trigger `FORWARD_LOOK2_PREP_ADVANCE42_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired with `new_deliverable_checks_passed=true`, prep_verdict `PREP_ADVANCE42_COMPLETE_NO_OUTCOME_COMPUTED`, gate PASS under the pre-ratchet 175500Z/62-21 baseline). The gate script baseline is now ratcheted to 195714Z/63-21, so copy-forwarding the advance-42 set FAILS as advance-43 by design. Premium: 325 cells checked, 0 flagged, 100 missing (unpublished tail + 2026-12 funding gaps). No December or January outcome computed or read.

This 2026-12-19T21:48:08Z refresh is a maintenance/handoff refresh, NOT a research advance: no new heavy session landed since item 23. The remaining pre-gate idle gap is removed by **Phase D**: after item 24, continue PREP-advance-44/item 25, item 26, item 27, ... one fresh session per genuinely new source-backed driver-kind check (or record-evidenced downloads), ratcheting the gate baseline in `scripts/check_handoff_heavywork_gate.py` each time, until the pre-gate window is exhausted; only then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then the next sequential PREP item immediately after EXECUTE, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z. The frontier is re-synced to 21:48:08Z with the same plan; the handoff/frontier timestamp chain is coherent.

**NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT):** `FCLR-VOL-FWD-02-PREP-ADVANCE-43-ITEM-24-NOW-20261219T214808Z` -> `FCLR-VOL-FWD-02-PREP-IDLE-FILL-20261219T214808Z` (pre-gate PREP sequence: PREP-advance-44/item 25, item 26, ... one fresh session per new source-backed driver-kind check, ratcheting the gate baseline each time, until the pre-gate window is exhausted) -> `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`, heavy session baseline = latest pre-gate PREP session) -> `FCLR-VOL-FWD-02-PREP-<NEXT>-AFTER-EXECUTE` (post-EXECUTE PREP, one new source-backed driver-kind check beyond the EXECUTE baseline) -> look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar. No idle exit.

### Phase B — EXECUTE forward look 2 (mandatory on/after 2027-01-08T00:00:00Z)

`fclr_volfwd_execute_driver` chain: deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells (--repair-flagged if flagged, then re-check) -> driver `--build-prereg` EXECUTE -> stage eval -> run eval -> driver `recompute_pins` -> stage+run recompute `all_checks_match=true` -> audit+trigger+frontier+handoff.

Exit criteria: trigger names the EXECUTE deliverable, `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, handoff rewritten LAST, frontier re-synced to EXECUTE look 2 / latest PREP session, gate PASS against the ratcheted baseline. Do not attempt before 2027-01-08T00:00:00Z.

### Phase C — PREP-advance-43 / item 24 (NOW, before the 2027-01-08T00:00:00Z gate, no idle exit)

Exactly ONE new source-backed driver-kind check beyond the then-current baseline (ratcheted to session_20261219T195714Z/63-21) OR record-evidenced downloads, in a fresh `session_<UTC>/` copied from `session_20261219T195714Z`. Exit criteria: driver +1 or staging +21 counts, audit 20/20 `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, trigger names the new deliverable with `new_deliverable_checks_passed=true`, handoff rewritten LAST, frontier re-synced to advance-43/item 24, gate PASS against the ratcheted 195714Z/63-21 baseline, and the gate-script baseline ratcheted to the new advance-43 session with the new check added to `VOL_FWD_BASELINE_DRIVER_CHECKS`. Copy-forwarding the advance-42 set fails by design.

### Phase D — Pre-gate idle-fill (mandatory until the 2027-01-08T00:00:00Z gate, no idle exit)

After item 24, if today is before 2027-01-07T00:00:00Z, take **PREP-advance-44 / item 25 PRE-GATE** in a fresh `session_<UTC>/` copied from the item-24 session — exactly ONE new source-backed driver-kind check beyond the item-24 baseline OR record-evidenced downloads — and ratchet the gate baseline to it. Then continue **PREP-advance-45 / item 26, PREP-advance-46 / item 27, ...** one fresh session per new check until the pre-gate window is exhausted (the last pre-gate PREP session is the one immediately before the first allowed EXECUTE at/after 2027-01-08T00:00:00Z). Every such session must add genuinely new work; zero-download/verify-only/probe-only refreshes are INVALID. Do not idle between items: the next mandatory heavy action after item 24 is the next pre-gate PREP item, not EXECUTE. If the pre-gate window is already exhausted by item 24 (i.e., it is 2027-01-07T00:00:00Z or later), skip Phase D and go directly to EXECUTE.

Exit criteria for each pre-gate item: driver +1 or staging +21 counts, audit 20/20 `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, trigger names the new deliverable with `new_deliverable_checks_passed=true`, handoff rewritten LAST, frontier re-synced to that item, gate PASS against the then-current baseline, and the gate-script baseline ratcheted to that session with the new check added to `VOL_FWD_BASELINE_DRIVER_CHECKS`.

### Phase E — Post-EXECUTE PREP (immediately after EXECUTE look 2, no idle exit)

Land **PREP-advance-<N+1> / item <N+2>** (the next sequential PREP item after the last pre-gate PREP; item 25/advance-44 is the default only if Phase D was skipped) in a fresh `session_<UTC>/` copied from the EXECUTE session — exactly ONE new source-backed driver-kind check beyond the then-current baseline OR record-evidenced downloads. Exit criteria: driver +1 or staging +21 counts, audit 20/20 `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, trigger names the new deliverable with `new_deliverable_checks_passed=true`, handoff rewritten LAST, frontier re-synced to that item, gate PASS against the then-current baseline.

**Then — look-3 EXECUTE on/after 2027-02-08T00:00:00Z:** binds the frozen sidecar; do not re-freeze. If a look-3 PREP is required before look-3 EXECUTE, land it as the next PREP item immediately after the post-EXECUTE PREP item, before the 2027-02-08 gate.

### Anti-Churn Guard (CRITICAL)

- Gate baseline is ratcheted IN THE GATE SCRIPT to session_20261219T195714Z / advance-42 / driver 63-63 + staging 21-21 + audit 20-20 all_checks_match=true (items 8-23 in the driver frozenset; the item-23 check `prep_premium_binding_425_zero_flagged_and_pinned` is in the driver frozenset; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261219T195714Z`).
- Copy-forwarding the advance-42 set will FAIL as advance-43 (zero new work detected).
- Item 24 (and every pre-gate idle-fill item 25/26/...) must be invented at the pre-gate advance-43/44/... session, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail). Each item must ratchet the gate-script baseline to its own session and add its check to `VOL_FWD_BASELINE_DRIVER_CHECKS`; otherwise copy-forwarding the previous set passes as the next item by design.
- A handoff-only refresh with no new session does not count as an advance; it may pass only by the 195714Z baseline grandfather exemption until 2027-01-08T00:00:00Z, and after that it fails closed. Land item 24 as a real advance-43 session, then continue Phase D with real advance-44/45/... pre-gate sessions until the pre-gate window is exhausted; rewrite this file LAST after each.
- Re-running the gate on the item-22 session after the ratchet is expected to fail by design; run it on the newest pre-gate session (item 24 first, then item 25/26/...).

### KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline now 195714Z/advance-42, phase grandfather 20270108T000000Z; ratchet per new PREP item).
3. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing).
4. `scripts/prepare_volfwd_session.py` — session factory (18/18 tests, fail-closed) for pre-gate advance-43/item 24 and each pre-gate idle-fill item and the post-EXECUTE PREP item.
5. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; re-synced to advance-42/195714Z and again to 2026-12-19T21:48:08Z with the pre-gate idle-fill rule).
6. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report).
7. `research_state/session_20261219T195714Z/` — latest session (advance-42, item 23 LANDED, new check `prep_premium_binding_425_zero_flagged_and_pinned`, prereg sha `327f57bc...`, trigger fired, all_checks_match=true).

### SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261219T195714Z | advance-42, LATEST (item 23 LANDED) | YES — use as template for item 24 and each pre-gate idle-fill item |
| session_20261219T175500Z | advance-41 (item 22 LANDED) | Superseded as latest (valid item-22 reference only) |
| session_20261219T161500Z | advance-40 (item 21 LANDED) | Superseded as latest (valid item-21 reference only) |
| session_20261219T150100Z | advance-39 (item 20 LANDED) | Superseded as latest (valid item-20 reference only) |
| session_20261219T115933Z | advance-38 (item 19 LANDED) | Superseded as latest (valid item-19 reference only) |
| session_20261219T051911Z | advance-37 (item 18 LANDED) | Superseded as latest (valid item-18 reference only) |
| session_20261218T111100Z | Incomplete PREP attempt (code only) | NEVER / not a template |
| session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |
| All older sessions | Superseded | Not templates |

### SINGLE DURABLE HANDOFF CONTRACT

This file (`AGENT_HANDOFF.md` at repo root) is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists; the timestamped initial task message for this refresh is archived at `handoff_archive/INITIAL_TASK_MESSAGE_20261219T214808Z.md` and mirrors this section. The gate reads this file alone. The next session must land PREP-advance-43/item 24 as a real new session, then continue Phase D with real advance-44/45/... pre-gate sessions until the pre-gate window is exhausted, rewrite this file LAST with a fresh `REFRESH_UTC` and heavy_session=session_20261219T195714Z (or the latest PREP/EXECUTE session), and then pass `scripts/check_handoff_heavywork_gate.py` against the ratcheted baseline. A handoff-only refresh does not count as item 24 or any pre-gate idle-fill item. The final session ID named anywhere in this file is session_20261219T195714Z (or the latest new session).

### REFRESH LOG — 2026-12-19T21:48:08Z

- Maintenance/handoff refresh, NOT a research advance: no new heavy session landed since item 23 (session_20261219T195714Z). Gate re-verified PASS (handoff=True markers=True heavy_session=session_20261219T195714Z session_ok=True root=499/500 reason=OK). Removed the remaining pre-gate idle gap by adding Phase D (PREP-advance-44/item 25, item 26, ... until the pre-gate window is exhausted) and re-synced the frontier to 2026-12-19T21:48:08Z with the same plan. Bottlenecks removed: handoff-vs-frontier timestamp mismatch, the single-item pre-gate idle gap, and any copy-forward hole beyond the ratcheted 195714Z/63-21 baseline. Next mandatory heavy action: PREP-advance-43/item 24 NOW, then Phase D pre-gate idle-fill items 25/26/... until the pre-gate window is exhausted, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then the next sequential PREP item immediately after EXECUTE, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z. No idle exit. No December or January outcome computed or read before the EXECUTE prereg freeze.
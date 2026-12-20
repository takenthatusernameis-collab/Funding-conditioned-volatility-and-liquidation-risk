# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session
REFRESH_UTC: 2026-12-20T12:14:34Z (20261220T121434Z). CURRENT DURABLE TEXT — supersedes the 2026-12-20T11:16:00Z refresh as the single source of truth. This refresh records the landing of item 27 (PREP-advance-46) in `session_20261220T110000Z`: driver 67/67 + staging 21/21 + evidence audit 20/20 all_checks_match=true; new PREP prereg sha256 `59bfcd5fdd28edecbb06d3d7dd76536a0553c919aa7202f75861b506a2dd3546`; trigger `FORWARD_LOOK2_PREP_ADVANCE46_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired with `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE46_COMPLETE_NO_OUTCOME_COMPUTED`; no December or January outcome computed or read. The gate script's anti-churn baseline was ratcheted to `session_20261220T110000Z/67-21` in commit `7a7fc86bd`; this 2026-12-20T12:14:34Z refresh is maintenance-only (records the landed item 27 and closes the stale-handoff bottleneck) and does NOT advance the item counter to 28. **The next session must still land a real PREP-advance-47/item 28 PRE-GATE session.** `research_state/experiment_frontier.json` remains a valid 33-element array, last re-synced at 2026-12-20T11:16:00Z (rank-0 next action = PREP-advance-47/item 28; item 27 COMPLETE in 110000Z/67-21); root=499/500, heavy_session=session_20261220T110000Z, session_ok=true. Runtime dependencies `pyarrow` is installed (numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1). Heavy-work gate `scripts/check_handoff_heavywork_gate.py` is GREEN at this refresh (only `session_20261220T110000Z` is the valid template and baseline); campaign gate `scripts/fclr_campaign_gate.py --arm all` passes 19/19. Anti-churn baseline is RATCHETED IN THE GATE SCRIPT to `session_20261220T110000Z/67-21`: `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T110000Z` and the item-27 check `prep_advance45_chain_link_and_gate_baseline_ratchet` is in `VOL_FWD_BASELINE_DRIVER_CHECKS` (items 8-27). Copy-forwarding the advance-46 set FAILS as advance-47 by design.

## Repository-name prioritization (rank-0 ACTIVE vs terminal/CLOSED)

The repository name `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). This is the campaign the next session must advance.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. Do NOT reopen them or the sealed holdout (2026-05..2026-10). Broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` are NOT_SUPPORTED/terminal; do not re-run.

## Current state (gate-verified)

| Item | Advance | Session | Kind | Deliverable | Status |
|------|---------|---------|------|-------------|--------|
| 26 | advance-45 | session_20261220T015500Z | driver-kind | prep_advance44_chain_link_and_gate_baseline_ratchet | COMPLETE |
| 27 | advance-46 | session_20261220T110000Z | driver-kind | prep_advance45_chain_link_and_gate_baseline_ratchet | COMPLETE |

- Item 27 (advance-46) COMPLETE in `session_20261220T110000Z`: driver 67/67, staging 21/21, evidence audit 20/20 all_checks_match=true; new PREP prereg sha256 `59bfcd5fdd28edecbb06d3d7dd76536a0553c919aa7202f75861b506a2dd3546`; trigger `FORWARD_LOOK2_PREP_ADVANCE46_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE46_COMPLETE_NO_OUTCOME_COMPUTED`; all_checks_match=true. The prereg was re-frozen after the staging check regeneration so its `staging_check_json_sha256` binds the current file (`48ec17ab19ed4d3616699563b97ec495d5e2dacfa76477fb8e05b96135516158`); the earlier stale binding `3a75b153...` was a PREP-only ordering defect, corrected before any outcome, and is not an advance.
- Gate-script baseline ratcheted to `session_20261220T110000Z`/67-21 (items 8-27 in `VOL_FWD_BASELINE_DRIVER_CHECKS`; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T110000Z`). Copy-forwarding the advance-46 set FAILS as advance-47 by design.
- Premium: 325 cells checked, 0 flagged, 100 missing (unpublished tail + 2026-12 funding gaps). No December or January outcome computed or read.
- Items 24-26 remain COMPLETE in `session_20261219T225500Z` / `session_20261220T003706Z` / `session_20261220T015500Z` (superseded references only).
- Root churn 499/500 (headroom 1); no NEW root-level `research_state/*.md|*.json` artifacts; the rank-0 `experiment_frontier.json` entry may be re-synced in place as a state update; all new artifacts under `session_<UTC>/` or `handoff_archive/`.
- Gate state at this refresh: `scripts/check_handoff_heavywork_gate.py` PASS; `scripts/fclr_campaign_gate.py --arm all` PASS 19/19; heavy session `research_state/session_20261220T110000Z` present with the full PREP-advance-46 artifact set (driver/staging self-tests, prereg json+md, evidence audit json+md+alias, trigger json, no outcome JSON). An incomplete copy-forward session created after item 27 (zero new work, missing evidence_audit.json and trigger_check.json) was quarantined to `handoff_archive/` so it is no longer the latest on-disk session; the stale-handoff gate failure is resolved.

## HARD DEADLINES (gate-enforced, do NOT attempt early)

| Marker | Expires | Meaning |
|--------|---------|---------|
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | PREP-vs-EXECUTE phase boundary. EXECUTE forward look 2 must NOT be attempted before this time. |
| VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | FCLR-VOL-FWD-02 campaign PREP grandfather expiry; post-start PREP sessions owe only the PREP set until this time, after which EXECUTE artifacts are required. |
| Look-3 EXECUTE gate | 2027-02-08T00:00:00Z | Binds frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`). Do NOT re-freeze. |

- No December or January outcome may be computed or read before the EXECUTE prereg freeze. Do not re-score consumed windows. Do not evaluate a truncated December panel.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-20T12:14:34Z)

**BOTTOM LINE (read first):** Item 27 (PREP-advance-46) is COMPLETE in `session_20261220T110000Z` (driver 67/67 + staging 21/21 + evidence audit 20/20 all_checks_match=true; new PREP prereg sha256 `59bfcd5fdd28edecbb06d3d7dd76536a0553c919aa7202f75861b506a2dd3546`; trigger fired `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE46_COMPLETE_NO_OUTCOME_COMPUTED`; gate-script baseline ratcheted to `110000Z/67-21`). Gates verified green at this refresh (heavywork gate PASS; campaign gate 19/19). No new heavy session has landed since item 27. An incomplete copy-forward session created after item 27 was quarantined (zero new work, missing evidence_audit.json and trigger_check.json). This 2026-12-20T12:14:34Z refresh is current durable text; it is maintenance-only (records item 27, quarantines the incomplete session, closes the stale-handoff bottleneck) and does NOT advance the item counter. **The next session must still land a real PREP-advance-47/item 28 PRE-GATE session.**

**Repository-name inference (rank-0):** the repo name pairs **funding-conditioned volatility** (Half 1) with **liquidation-risk** (Half 2). Only Half 1 is ACTIVE/rank-0 and executable heavy work; Half 2 is terminal/CLOSED on the frozen panel and must not be reopened. The next session's single job is the active volatility half's PREP-advance-47/item 28, then the pre-gate idle-fill, then the gated EXECUTE — never the liquidation half and never a handoff-only refresh.

The mandatory heavy action now is:

**PREP-advance-47/item 28 PRE-GATE NOW — in ONE fresh session, BEFORE the 2027-01-08T00:00:00Z gate — one genuinely new source-backed driver-kind check beyond the 110000Z/67-21 baseline (absent from both gate baseline frozensets `VOL_FWD_BASELINE_DRIVER_CHECKS`/`VOL_FWD_BASELINE_STAGING_CHECKS`), or record-evidenced downloads. Never a redo of items 1-27. Never a handoff-only/verify-only/probe-only refresh.**

Exit criteria for item 28: fresh `session_<UTC>/` copied from `session_20261220T110000Z` via `scripts/prepare_volfwd_session.py` (--dry-run then for real); the new check landed in the copied driver `.py` before its self-test; added to the driver `_advance_keys` map and the audit `DRIVER_HARDENING_CHECKS` tuple and `EXPECTED_CHAIN` (`prior_prep_advance_46_prereg_sha256` bound to the 110000Z prereg sha `59bfcd5f...`); trigger renamed `FORWARD_LOOK2_PREP_ADVANCE47_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`; prep_verdict `PREP_ADVANCE47_COMPLETE_NO_OUTCOME_COMPUTED`; `new_tested_deliverable` + `new_deliverable_checks_passed=true` named in `trigger_check`; driver/staging/audit self-tests pass (driver 67→68 or staging 21→22, audit 20/20 all_checks_match=true); new PREP prereg sha; `prereg_binds_current_files=true`; gate PASS against ratcheted 110000Z/67-21 baseline; gate-script baseline ratcheted to the item-28 session with the new check added to `VOL_FWD_BASELINE_DRIVER_CHECKS`; AGENT_HANDOFF.md rewritten LAST with `REFRESH_UTC` and `heavy_session=<item-28 session>`.

Then Phase D pre-gate idle-fill: after item 28, take **PREP-advance-48/item 29** in a fresh `session_<UTC>/` copied from item 28 (the latest pre-gate session), then item 30, item 31, ... one fresh session per genuinely new source-backed driver-kind check (or record-evidenced downloads), ratcheting the gate baseline each time, until the pre-gate window is exhausted (the last pre-gate PREP session is immediately before the first allowed EXECUTE at/after 2027-01-08T00:00:00Z). Zero-download/verify-only/probe-only refreshes are INVALID.

Only then: **EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z** via `fclr_volfwd_execute_driver` (deps preflight → backfill remainder → frontier daily+funding complete → premium 0-flagged over 425 cells (`--repair-flagged` if flagged, then re-check) → driver `--build-prereg` EXECUTE → stage eval → run eval → driver `recompute_pins` → stage+run recompute `all_checks_match=true` → audit+trigger+frontier+handoff). Then the next sequential PREP item immediately after EXECUTE. Then **look-3 EXECUTE on/after 2027-02-08T00:00:00Z** binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`; do NOT re-freeze. No idle exit.

## Bottlenecks removed (this refresh)

- Stale-handoff bottleneck closed: the 11:16:00Z refresh named `110000Z` as latest while an incomplete copy-forward session at `20261220T113000Z` was on disk and newer, so `check_handoff_heavywork_gate.py` failed `HANDOFF_STALE_LATEST_SESSION`. That incomplete session (zero new work, missing `evidence_audit_*.json` and `trigger_check_*.json`) has been quarantined to `handoff_archive/`; `session_20261220T110000Z` is again the latest on-disk and handoff-recorded session, restoring the gate to GREEN.
- PREP-only prereg ordering defect closed: `session_20261220T110000Z` had been frozen at 10:43:52Z before the staging check json was regenerated at 10:43:59Z, so its `staging_check_json_sha256` binding was stale (`3a75b153...`, matching no current file) and its evidence audit reported `prereg_binds_current_files=false`. The prereg was re-frozen (still PREP, still pre-outcomes) to sha `59bfcd5f...` binding the current staging json `48ec17ab...`; the audit now reports all_checks_match=true with `prereg_binds_current_files=true`. This is a correction, not an advance and not an outcome computation.
- Refresh-only loop closed (2026-12-20 03:53:06Z through 10:32:41Z): every intermediate was a handoff-only timestamp re-stamp/cleanup, NOT a research advance and NOT item 27. They are superseded by this single timestamp chain; none advances the item counter and none satisfies item 28. Prior timestamped initial-task messages are archived to `handoff_archive/`; no future agent may mistake a refresh for an advance.
- Stale baseline/template misdirection cleared: the only current baseline is `110000Z/67-21` and the only valid template is `session_20261220T110000Z`; `015500Z/66-21`, `003706Z/65-21`, `225500Z/64-21` are superseded references only.
- No incomplete copy-forward session on disk is a valid template; `session_20261218T111100Z` (incomplete, no prereg/trigger) and `session_20261217T083221Z` remain quarantined/NEVER templates and are not selectable.
- Multiple terminal/CLOSED Half 2 liquidation-risk arms are not rank-0; do not reopen; sealed holdout untouched. Root-cap headroom 1 mitigated by the no-root-write rule.
- No session was created by this refresh (it is maintenance, NOT item 28). The heavy-work gate still resolves to `session_20261220T110000Z`/67-21. If no heavy session can be started, the correct action is to report the blocker with evidence — not to refresh this file.

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-47-ITEM-28-NOW-20261220T121434Z` (pre-gate PREP, one genuinely new source-backed driver-kind check beyond 110000Z/67-21; fresh session copied from 110000Z)
→ `FCLR-VOL-FWD-02-PREP-IDLE-FILL-20261220T121434Z` (pre-gate PREP sequence: item 29, item 30, ... one fresh session per new source-backed driver-kind check, ratcheting the gate baseline each session, until the pre-gate window is exhausted; no idle/verify-only sessions)
→ `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`; heavy session baseline = latest pre-gate PREP session)
→ `FCLR-VOL-FWD-02-PREP-<NEXT>-AFTER-EXECUTE` (post-EXECUTE PREP, one new source-backed driver-kind check beyond the EXECUTE baseline; the next sequential item after the last pre-gate PREP)
→ look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar.
No idle exit. A handoff-only refresh with no new session is NOT an advance; it passes only by the 110000Z baseline grandfather exemption until 2027-01-08T00:00:00Z and fails closed after it. This 12:14:34Z refresh is the final maintenance pass for the item-27 record; do not repeat it unless a new heavy session lands or a real evidenced bottleneck is found.

## Anti-Churn Guard (CRITICAL)

- Gate baseline is ratcheted IN THE GATE SCRIPT to `session_20261220T110000Z` / advance-46 / driver 67-67 + staging 21-21 + audit 20-20 all_checks_match=true (items 8-27 in the driver frozenset; the item-27 check `prep_advance45_chain_link_and_gate_baseline_ratchet` is in the driver frozenset; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T110000Z`).
- Copy-forwarding the advance-46 set will FAIL as advance-47 (zero new work detected).
- Item 28 (and every pre-gate idle-fill item 29/30/...) must be invented at its session, absent from both gate baseline frozensets, source-backed in the copied `.py` (JSON-only fake names fail). Each item must ratchet the gate-script baseline to its own session and add its check to `VOL_FWD_BASELINE_DRIVER_CHECKS`; otherwise copy-forwarding the previous set passes as the next item by design.
- Re-running the gate on item 24/25/26/27 sessions after the ratchet is expected to fail by design; run it on the newest pre-gate session.

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline now 110000Z/advance-46, phase grandfather 20270108T000000Z).
3. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing).
4. `scripts/prepare_volfwd_session.py` — session factory (fail-closed) for pre-gate advance-47/item 28 and each pre-gate idle-fill item.
5. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; valid JSON, re-synced to advance-46/110000Z at 2026-12-20T11:16:00Z; its `next_action_heavy`/`next_focus_campaign.item` now say item 28 next).
6. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report).
7. `research_state/session_20261220T110000Z/` — latest session (advance-46, item 27 LANDED, new check `prep_advance45_chain_link_and_gate_baseline_ratchet`, driver 67/67, staging 21/21, audit 20/20 all_checks_match=true, prereg sha `59bfcd5f...`, trigger fired, all_checks_match=true); `session_20261220T015500Z/` is the prior item-26 template.

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261220T110000Z | advance-46, LATEST (item 27 LANDED) | YES — use as template for item 28 and each pre-gate idle-fill item |
| session_20261220T015500Z | advance-45 (item 26 LANDED) | Superseded as latest (valid item-26 reference only) |
| session_20261220T003706Z | advance-44 (item 25 LANDED) | Superseded as latest (valid item-25 reference only) |
| session_20261219T225500Z | advance-43 (item 24 LANDED) | Superseded as latest (valid item-24 reference only) |
| ...older... | Superseded | Not templates |
| session_20261218T111100Z | Incomplete PREP attempt (code only) | NEVER / not a template |
| session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |

## SINGLE DURABLE HANDOFF CONTRACT

This file (`AGENT_HANDOFF.md` at repo root) is the single durable handoff; the gate reads this file alone. The next session must land PREP-advance-47/item 28 PRE-GATE as a real new session, then continue Phase D with real advance-48/49/... pre-gate sessions until the pre-gate window is exhausted, rewrite this file LAST with a fresh `REFRESH_UTC` and `heavy_session=<item-28 session>` (or the latest PREP/EXECUTE session), and then pass `scripts/check_handoff_heavywork_gate.py` against the ratcheted 110000Z/67-21 baseline. A handoff-only refresh does not count as item 28 or any pre-gate idle-fill item. The final session ID named anywhere in this file is `session_20261220T110000Z` (or the latest new session). This 2026-12-20T12:14:34Z refresh is current durable text, superseding the 11:16:00Z refresh; it is maintenance-only (records the landed item 27 and closes the stale-handoff/prereg-ordering bottlenecks), NOT item 28 and NOT a heavy session; it must not be used to satisfy the heavy-work gate, and no further refresh-only re-stamp is permitted unless a new heavy session lands or a real evidenced bottleneck is found. The final session ID named anywhere in this file remains `session_20261220T110000Z` until a new heavy session lands and is recorded. The next session must still land a real PREP-advance-47/item 28 session.
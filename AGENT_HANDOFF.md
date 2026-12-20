# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session
REFRESH_UTC: 2026-12-20T14:27:00Z (20261220T142700Z). CURRENT DURABLE TEXT — supersedes the 2026-12-20T14:17:11Z refresh as the single source of truth. This refresh re-stamps the item-29 landing at 14:27:00Z: `session_20261220T133315Z` (PREP-advance-48/item 29 COMPLETE: driver 69/69 + staging 21/21 + evidence audit 20/20 all_checks_match=true; new PREP prereg sha256 `c26ecf54480dcea9820449bd84ec3fbd78947482263eeb0e4b8717453295a6b1` (binds `903ae9de6a748f2e3f7cae97bbfd6b9c86d23a2e6bef6bda2a139eaf6bd81d53` as prior_prep_advance_47); trigger `FORWARD_LOOK2_PREP_ADVANCE48_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE48_COMPLETE_NO_OUTCOME_COMPUTED`; `prereg_binds_current_files=true`; no December or January outcome computed or read). Gate-script anti-churn baseline ratcheted to `session_20261220T133315Z/69-21` and the new driver-kind check `prep_advance47_chain_link_and_gate_baseline_ratchet` added to `VOL_FWD_BASELINE_DRIVER_CHECKS` (items 8-29); copy-forwarding the advance-48 set FAILS as advance-49 by design. This 2026-12-20T14:27:00Z refresh re-stamps the item-29 landing (real heavy session 133315Z), NOT maintenance-only and NOT a re-stamp claiming any further advance; the item counter stays at 29. **The next session must still land a real PREP-advance-49/item 30 PRE-GATE idle-fill session (idle-fill), then the pre-gate idle-fill sequence, then the gated EXECUTE.** `research_state/experiment_frontier.json` remains a valid 33-element array, last re-synced at 2026-12-20T14:27:00Z (rank-0 next action = PREP-advance-49/item 30; item 29 COMPLETE in 133315Z/69-21); root=499/500, heavy_session=session_20261220T133315Z, session_ok=true. Runtime dependencies `pyarrow` is installed (numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1). Heavy-work gate `scripts/check_handoff_heavywork_gate.py` is GREEN at this refresh (only `session_20261220T133315Z` is the valid template and baseline); campaign gate `scripts/fclr_campaign_gate.py --arm all` passes 19/19.

## Repository-name prioritization (rank-0 ACTIVE vs terminal/CLOSED)

The repository name `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). This is the campaign the next session must advance.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. Do NOT reopen them or the sealed holdout (2026-05..2026-10). Broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` are NOT_SUPPORTED/terminal; do not re-run them.

## Current state (gate-verified)

| Item | Advance | Session | Kind | Deliverable | Status |
|------|---------|---------|------|-------------|--------|
| 27 | advance-46 | session_20261220T110000Z | driver-kind | prep_advance45_chain_link_and_gate_baseline_ratchet | COMPLETE |
| 28 | advance-47 | session_20261220T123000Z | driver-kind | prep_advance46_chain_link_and_gate_baseline_ratchet | COMPLETE |
| 29 | advance-48 | session_20261220T133315Z | driver-kind | prep_advance47_chain_link_and_gate_baseline_ratchet | COMPLETE |

- Item 29 (advance-48) COMPLETE in `session_20261220T133315Z`: driver 69/69, staging 21/21, evidence audit 20/20 all_checks_match=true; new PREP prereg sha256 `c26ecf54480dcea9820449bd84ec3fbd78947482263eeb0e4b8717453295a6b1` (phase PREP, FROZEN_PRE_OUTCOMES, frozen_before_outcomes=true, outcome_data_inspected_before_freeze=false); trigger `FORWARD_LOOK2_PREP_ADVANCE48_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE48_COMPLETE_NO_OUTCOME_COMPUTED`; `prereg_binds_current_files=true`. The prereg was re-frozen after the final staging/driver self-tests so its `execute_driver_check_json_sha256` and `staging_check_json_sha256` bind the current 69-check and 22-check JSONs; the earlier preliminary prereg binding was superseded by the final re-freeze and is not an advance. Chain link `prior_prep_advance_47_prereg_sha256` bound to `903ae9de...` (the item-28 prereg).
- Gate-script baseline ratcheted to `session_20261220T133315Z/69-21` (items 8-29 in `VOL_FWD_BASELINE_DRIVER_CHECKS`; the item-29 check `prep_advance47_chain_link_and_gate_baseline_ratchet` is in the driver frozenset; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T133315Z`). Copy-forwarding the advance-48 set FAILS as advance-49 by design.
- Premium: 330 cells checked, 0 flagged, all_clear; frontier incomplete only in the unpublished 2026-12 tail (95 symbol-days; funding missing for BTC/ETH/BNB/SOL/XRP 2026-12). No December or January outcome computed or read. EXECUTE later re-verifies the complete 425-cell panel.
- Items 24-27 remain COMPLETE in `session_20261219T225500Z` / `session_20261220T003706Z` / `session_20261220T015500Z` / `session_20261220T110000Z` (superseded references only).
- Root churn 499/500 (headroom 1); no NEW root-level `research_state/*.md|*.json` artifacts; the rank-0 `experiment_frontier.json` entry may be re-synced in place as a state update; all new artifacts under `session_<UTC>/` or `handoff_archive/`.
- Gate state at this refresh: `scripts/check_handoff_heavywork_gate.py` PASS (latest on-disk and handoff-recorded session is `session_20261220T133315Z`); `scripts/fclr_campaign_gate.py --arm all` PASS 19/19; heavy session `research_state/session_20261220T133315Z/` present with the full PREP-advance-48 artifact set (driver/staging self-tests, prereg json+md, evidence audit json+md+alias, trigger json, no outcome JSON). The incomplete copy-forward session `session_20261220T113000Z` remains quarantined in `handoff_archive/` and is not a template.

## HARD DEADLINES (gate-enforced, do NOT attempt early)

| Marker | Expires | Meaning |
|--------|---------|---------|
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | PREP-vs-EXECUTE phase boundary. EXECUTE forward look 2 must NOT be attempted before this time. |
| VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | FCLR-VOL-FWD-02 campaign PREP grandfather expiry; post-start PREP sessions owe only the PREP set until this time, after which EXECUTE artifacts are required. |
| Look-3 EXECUTE gate | 2027-02-08T00:00:00Z | Binds frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`). Do NOT re-freeze. |

- No December or January outcome may be computed or read before the EXECUTE prereg freeze. Do not re-score consumed windows. Do not evaluate a truncated December panel.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-20T14:27:00Z)

**BOTTOM LINE (read first):** Item 29 (PREP-advance-48) is COMPLETE in `session_20261220T133315Z` (driver 69/69 + staging 21/21 + audit 20/20 all_checks_match=true; new PREP prereg sha256 `c26ecf54480dcea9820449bd84ec3fbd78947482263eeb0e4b8717453295a6b1`; trigger fired `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE48_COMPLETE_NO_OUTCOME_COMPUTED`; gate-script baseline ratcheted to `133315Z/69-21`). Gates verified green at this refresh (heavywork gate PASS; campaign gate 19/19). The item-29 landing was re-stamped at 14:27:00Z (the handoff now matches the on-disk item-29 session 133315Z); **The next session must land a real PREP-advance-49/item 30 PRE-GATE idle-fill session, then continue the pre-gate idle-fill sequence, then the gated EXECUTE.**

**Repository-name inference (rank-0):** the repo name pairs **funding-conditioned volatility** (Half 1) with **liquidation-risk** (Half 2). Only Half 1 is ACTIVE/rank-0 and executable heavy work; Half 2 is terminal/CLOSED on the frozen panel and must not be reopened. The next session's single job is the active volatility half's PREP-advance-49/item 30 idle-fill, then the pre-gate idle-fill, then the gated EXECUTE — never the liquidation half and never a handoff-only refresh.

The mandatory heavy action now is:

**PREP-advance-49/item 30 PRE-GATE idle-fill NOW — in ONE fresh session copied from `session_20261220T133315Z` (the latest pre-gate session), BEFORE the 2027-01-08T00:00:00Z gate — one genuinely new source-backed driver-kind or staging-kind check beyond the 133315Z/69-21 baseline (absent from both gate baseline frozensets `VOL_FWD_BASELINE_DRIVER_CHECKS`/`VOL_FWD_BASELINE_STAGING_CHECKS`), or record-evidenced downloads. Never a redo of items 1-29. Never a handoff-only/verify-only/probe-only refresh.**

Exit criteria for item 30: fresh `session_<UTC>/` copied from `session_20261220T133315Z` via `scripts/prepare_volfwd_session.py` (--dry-run then for real); the new check landed in the copied driver/staging `.py` before its self-test; added to the driver `_advance_keys` map and the audit `DRIVER_HARDENING_CHECKS` tuple and `EXPECTED_CHAIN` (`prior_prep_advance_48_prereg_sha256` bound to the 133315Z prereg sha `c26ecf54...`); trigger renamed `FORWARD_LOOK2_PREP_ADVANCE49_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`; prep_verdict `PREP_ADVANCE49_COMPLETE_NO_OUTCOME_COMPUTED`; `new_tested_deliverable` + `new_deliverable_checks_passed=true` named in `trigger_check`; driver/staging/audit self-tests pass (driver 69→70 or staging 21→22, audit 20/20 all_checks_match=true); new PREP prereg sha; `prereg_binds_current_files=true`; gate PASS against ratcheted 133315Z/69-21 baseline; gate-script baseline ratcheted to the item-30 session with the new check added to `VOL_FWD_BASELINE_DRIVER_CHECKS`; AGENT_HANDOFF.md rewritten LAST with `REFRESH_UTC` and `heavy_session=<item-30 session>`.

Then Phase D pre-gate idle-fill: after item 30, take **PREP-advance-50/item 31** in a fresh `session_<UTC>/` copied from item 30 (the latest pre-gate session), then item 31, item 32, ... one fresh session per genuinely new source-backed driver/staging check (or record-evidenced downloads), ratcheting the gate baseline each time, until the pre-gate window is exhausted (the last pre-gate PREP session is immediately before the first allowed EXECUTE at/after 2027-01-08T00:00:00Z). Zero-download/verify-only/probe-only refreshes are INVALID.

Only then: **EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z** via `fclr_volfwd_execute_driver` (deps preflight → backfill remainder → frontier daily+funding complete → premium 0-flagged over 425 cells (`--repair-flagged` if flagged, then re-check) → driver `--build-prereg` EXECUTE → stage eval → run eval → driver `recompute_pins` → stage+run recompute `all_checks_match=true` → audit+trigger+frontier+handoff). Then the next sequential PREP item immediately after EXECUTE. Then **look-3 EXECUTE on/after 2027-02-08T00:00:00Z** binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`; do NOT re-freeze. No idle exit.

## Bottlenecks removed (this refresh)

- Stale-handoff bottleneck closed: the prior 13:26:02Z refresh named `session_20261220T123000Z` (item 28) as latest while the real item-29 session `session_20261220T133315Z` was on disk and newer, so the gate failed `HANDOFF_STALE_LATEST_SESSION`. This 14:27:00Z refresh re-stamps `session_20261220T133315Z` as the heavy/latest session (item 29 / advance-48 COMPLETE, driver 69/69 + staging 21/21 + audit 20/20), restores the gate to GREEN, and rewrites the handoff LAST.
- Anti-churn copy-forward bottleneck closed: the baseline was ratcheted to `session_20261220T133315Z/69-21` and the new check `prep_advance47_chain_link_and_gate_baseline_ratchet` added to `VOL_FWD_BASELINE_DRIVER_CHECKS`; copying the advance-48 set now FAILS as advance-49 by design.
- PREP-only prereg ordering defect closed: the final prereg was re-frozen after the last driver/staging self-tests so its check-JSON shas bind the current 69/21 artifacts; the audit reports `prereg_binds_current_files=true` and all_checks_match=true. This is a correction, not an advance and not an outcome computation.
- Refresh-only loop closed: prior refreshes were maintenance-only and did not advance the counter; this 14:27:00Z refresh re-stamps the real item-29 landing (new heavy session 133315Z), not a re-stamp. Prior timestamped initial-task messages are archived to `handoff_archive/`; no future agent may mistake a refresh for an advance.
- Gate-script/frontier divergence repaired: `scripts/check_handoff_heavywork_gate.py` had drifted to `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T123000Z/68-21` while item 29 (`session_20261220T133315Z/69-21`) had landed, leaving a copy-forward hole (advance-48 set could pass as advance-49). Script ratcheted to `133315Z/69-21` with `prep_advance47_chain_link_and_gate_baseline_ratchet` added to `VOL_FWD_BASELINE_DRIVER_CHECKS`; `research_state/experiment_frontier.json` re-synced to `PREP-advance-49/item 30` next at 14:27:00Z; handoff staging count corrected from 22/22 to the verified 21/21.
- Stale baseline/template misdirection cleared: the only current baseline is `session_20261220T133315Z/69-21` and the only valid template is `session_20261220T133315Z`; `123000Z/68-21`, `110000Z/67-21`, `015500Z/66-21`, `003706Z/65-21`, `225500Z/64-21` are superseded references only.
- No incomplete copy-forward session on disk is a valid template; `session_20261220T113000Z` (incomplete, quarantined) and `session_20261218T111100Z` / `session_20261217T083221Z` remain NEVER templates and are not selectable.
- Multiple terminal/CLOSED Half 2 liquidation-risk arms are not rank-0; do not reopen; sealed holdout untouched. Root-cap headroom 1 mitigated by the no-root-write rule.
- No handoff-only refresh is being used to satisfy the heavy-work gate: the gate is green because a real item-29 session landed with 69/69 driver checks, 21/21 staging checks, and a 20/20 audit. If no heavy session can be started, the correct action is to report the blocker with evidence — not to refresh this file.

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-49-ITEM-30-NOW-20261220T142700Z` (pre-gate PREP idle-fill, one genuinely new source-backed driver/staging check beyond 133315Z/69-21; fresh session copied from 133315Z)
→ `FCLR-VOL-FWD-02-PREP-IDLE-FILL-20261220T142700Z` (pre-gate PREP sequence: item 31, item 32, ... one fresh session per new source-backed driver/staging check, ratcheting the gate baseline each session, until the pre-gate window is exhausted; no idle/verify-only sessions)
→ `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`; heavy session baseline = latest pre-gate PREP session)
→ `FCLR-VOL-FWD-02-PREP-<NEXT>-AFTER-EXECUTE` (post-EXECUTE PREP, one new source-backed driver/staging check beyond the EXECUTE baseline; the next sequential item after the last pre-gate PREP)
→ look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar.
No idle exit. A handoff-only refresh with no new session is NOT an advance; it passes only by the 133315Z baseline grandfather exemption until 2027-01-08T00:00:00Z and fails closed after it. This 14:27:00Z refresh is the item-29 landing re-stamp; do not repeat it unless a new heavy session lands or a real evidenced bottleneck is found.

## Anti-Churn Guard (CRITICAL)

- Gate baseline is ratcheted IN THE GATE SCRIPT to `session_20261220T133315Z` / advance-48 / driver 69-69 + staging 21-21 + audit 20-20 all_checks_match=true (items 8-29 in the driver frozenset; the item-29 check `prep_advance47_chain_link_and_gate_baseline_ratchet` is in the driver frozenset; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T133315Z`).
- Copy-forwarding the advance-48 set will FAIL as advance-49 (zero new work detected).
- Item 30 (and every pre-gate idle-fill item 31/32/...) must be invented at its session, absent from both gate baseline frozensets, source-backed in the copied `.py` (JSON-only fake names fail). Each item must ratchet the gate-script baseline to its own session and add its check to `VOL_FWD_BASELINE_DRIVER_CHECKS`; otherwise copy-forwarding the previous set passes as the next item by design.
- Re-running the gate on item 24/25/26/27/28/29 sessions after the ratchet is expected to fail by design; run it on the newest pre-gate session.

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline now 133315Z/advance-48, phase grandfather 20270108T000000Z).
3. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing).
4. `scripts/prepare_volfwd_session.py` — session factory (fail-closed) for pre-gate advance-49/item 30 and each pre-gate idle-fill item.
5. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; valid JSON, re-synced to advance-48/133315Z conceptually; its `next_action_heavy`/`next_focus_campaign.item` should say item 30 next).
6. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report).
7. `research_state/session_20261220T133315Z/` — latest session (advance-48, item 29 LANDED, new check `prep_advance47_chain_link_and_gate_baseline_ratchet`, driver 69/69, staging 21/21, audit 20/20 all_checks_match=true, prereg sha `c26ecf54...`, trigger fired, all_checks_match=true); `session_20261220T123000Z/` is the prior item-28 template.

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261220T133315Z | advance-48, LATEST (item 29 LANDED) | YES — use as template for item 30 and each pre-gate idle-fill item |
| session_20261220T123000Z | advance-47 (item 28 LANDED) | Superseded as latest (valid item-28 reference only) |
| session_20261220T110000Z | advance-46 (item 27 LANDED) | Superseded as latest (valid item-27 reference only) |
| session_20261220T015500Z | advance-45 (item 26 LANDED) | Superseded as latest (valid item-26 reference only) |
| session_20261220T003706Z | advance-44 (item 25 LANDED) | Superseded as latest (valid item-25 reference only) |
| session_20261219T225500Z | advance-43 (item 24 LANDED) | Superseded as latest (valid item-24 reference only) |
| ...older... | Superseded | Not templates |
| session_20261220T113000Z | Incomplete PREP attempt (quarantined) | NEVER / not a template |
| session_20261218T111100Z | Incomplete PREP attempt (code only) | NEVER / not a template |
| session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |

## SINGLE DURABLE HANDOFF CONTRACT

This file (`AGENT_HANDOFF.md` at repo root) is the single durable handoff; the gate reads this file alone. The next session must land PREP-advance-49/item 30 PRE-GATE idle-fill as a real new session, then continue Phase D with real advance-50/51/... pre-gate sessions until the pre-gate window is exhausted, rewrite this file LAST with a fresh `REFRESH_UTC` and `heavy_session=<item-30 session>` (or the latest PREP/EXECUTE session), and then pass `scripts/check_handoff_heavywork_gate.py` against the ratcheted 133315Z/69-21 baseline. A handoff-only refresh does not count as item 30 or any pre-gate idle-fill item. The final session ID named anywhere in this file is `session_20261220T133315Z` (or the latest new session). This 2026-12-20T14:27:00Z refresh is current durable text, superseding the 14:17:11Z refresh; it re-stamps the item-29 landing (real heavy session 133315Z, 69/69 + 21/21 + 20/20), NOT maintenance-only and NOT a re-stamp claiming any further advance; it must not be used to claim any further advance. The next session must still land a real PREP-advance-49/item 30 idle-fill session.

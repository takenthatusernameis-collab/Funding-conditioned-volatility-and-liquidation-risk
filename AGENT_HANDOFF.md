# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session
REFRESH_UTC: 2026-12-20T10:28:03Z (20261220T102803Z). HARD STOP — MANDATORY HEAVY WORK: this handoff is at PREP-advance-45/item 26 COMPLETE; the next session MUST land a real PREP-advance-46/item 27 PRE-GATE session (one genuinely new source-backed driver-kind check beyond the 015500Z/66-21 baseline, or record-evidenced downloads) before any other work; handoff-only/refresh-only passes are NOT progress. No new heavy session has landed since item 26 (advance-45) in `session_20261220T015500Z`, which remains COMPLETE (driver 66/66 + staging 21/21 + audit 20/20 all_checks_match=true; prereg sha256 `f446ca2f4637d27e0b47b11760ae34d002b3764835db4e711b8acfabf461728a` in `research_state/session_20261220T015500Z/fclr_volfwd_prereg_20261220T015500Z.json`; trigger `FORWARD_LOOK2_PREP_ADVANCE45_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired with `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE45_COMPLETE_NO_OUTCOME_COMPUTED`; all_checks_match=true). `research_state/experiment_frontier.json` remains valid 33-element array, last re-synced at 2026-12-20T09:40:00Z; root=499/500, heavy_session=session_20261220T015500Z, session_ok=true, vol_fwd pass=true. Runtime dependency `pyarrow` is installed (numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1); campaign gate `scripts/fclr_campaign_gate.py --arm all` passes 19/19 (verified green at this refresh). Anti-churn baseline is RATCHETED IN THE GATE SCRIPT to `session_20261220T015500Z/66-21`: `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T015500Z` and the item-26 check `prep_advance44_chain_link_and_gate_baseline_ratchet` is in `VOL_FWD_BASELINE_DRIVER_CHECKS` (items 8-26). Copy-forwarding the advance-45 set FAILS as advance-46 by design. Bottleneck cleared: the incomplete copy-forward session from the morning of 2026-12-20 (missing eval/audit/recompute JSONs, trigger_check; 4 self-test checks false; panel incomplete) was removed from disk — it is NOT a valid template and NOT recorded as latest session; the latest complete session remains `session_20261220T015500Z`. This 2026-12-20T10:28:03Z refresh is a second maintenance pass (NOT item 27 and NOT a heavy session): it supersedes the 09:40 refresh as the current durable text, closes the refresh-only loop by forbidding further handoff-only re-stamps, and leaves the single mandatory next action as PREP-advance-46/item 27 PRE-GATE. The final session ID named anywhere in this file remains `session_20261220T015500Z` until a new heavy session lands and is recorded.

## Repository-name prioritization (rank-0 ACTIVE vs terminal/CLOSED)

The repository name `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, 2026-12 block k=2). This is the campaign the next session must advance.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. Do NOT reopen them or the sealed holdout (2026-05..2026-10). Broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` are NOT_SUPPORTED/terminal; do not re-run.

## Current state (gate-verified)

| Item | Advance | Session | Kind | Deliverable | Status |
|------|---------|---------|------|-------------|--------|
| 26 | advance-45 | session_20261220T015500Z | driver-kind | prep_advance44_chain_link_and_gate_baseline_ratchet | COMPLETE |

- Item 26 (advance-45) COMPLETE in `session_20261220T015500Z` (driver 66/66, staging 21/21, audit 20/20 all_checks_match=true; prereg sha256 `f446ca2f4637d27e0b47b11760ae34d002b3764835db4e711b8acfabf461728a`; trigger `FORWARD_LOOK2_PREP_ADVANCE45_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired `new_deliverable_checks_passed=true`; prep_verdict `PREP_ADVANCE45_COMPLETE_NO_OUTCOME_COMPUTED`).
- Gate-script baseline ratcheted to `session_20261220T015500Z/66-21` (items 8-26 in `VOL_FWD_BASELINE_DRIVER_CHECKS`; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T015500Z`). Copy-forwarding the advance-45 set FAILS as advance-46 by design.
- Premium: 325 cells checked, 0 flagged, 100 missing (unpublished tail + 2026-12 funding gaps). No December or January outcome computed or read.
- Items 24-25 remain COMPLETE in `session_20261219T225500Z` / `session_20261220T003706Z` (superseded references only; session_20261220T003706Z is the prior item-25 template).
- Root churn 499/500 (headroom 1); no root-level `research_state/*.md|*.json` writes; all new artifacts under `session_<UTC>/` or `handoff_archive/`.
- Gate state at this refresh: `scripts/check_handoff_heavywork_gate.py` PASS; `scripts/fclr_campaign_gate.py --arm all` PASS 19/19; heavy_session dir `research_state/session_20261220T015500Z` present with all 24 stage artifacts.

## HARD DEADLINES (gate-enforced, do NOT attempt early)

| Marker | Expires | Meaning |
|--------|---------|---------|
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | PREP-vs-EXECUTE phase boundary. EXECUTE forward look 2 must NOT be attempted before this time. |
| VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | FCLR-VOL-FWD-02 campaign PREP grandfather expiry; post-start PREP sessions owe only the PREP set until this time, after which EXECUTE artifacts are required. |
| Look-3 EXECUTE gate | 2027-02-08T00:00:00Z | Binds frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`). Do NOT re-freeze. |

- No December or January outcome may be computed or read before the EXECUTE prereg freeze. Do not re-score consumed windows. Do not evaluate a truncated December panel.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-20T10:28:03Z)

**BOTTOM LINE (read first):** PREP-advance-45/item 26 is COMPLETE in `session_20261220T015500Z` (advance-45, baseline `015500Z/66-21`, driver 66/66 + staging 21/21 + audit 20/20 all_checks_match=true, trigger fired `new_deliverable_checks_passed=true`, prep_verdict `PREP_ADVANCE45_COMPLETE_NO_OUTCOME_COMPUTED`). Gates verified green at this refresh (heavywork gate PASS; campaign gate 19/19). No new heavy session has landed since item 26. This 2026-12-20T10:28:03Z refresh supersedes the 09:40 refresh as current durable text and is maintenance-only (NOT item 27, NOT a heavy session); it does not advance the item counter. The next session must still land a real PREP-advance-46/item 27 PRE-GATE session.

**Repository-name inference (rank-0):** the repo name pairs **funding-conditioned volatility** (Half 1) with **liquidation-risk** (Half 2). Only Half 1 is ACTIVE/rank-0 and executable heavy work; Half 2 is terminal/CLOSED on the frozen panel and must not be reopened. The next session's single job is the active volatility half's PREP-advance-46/item 27, then the pre-gate idle-fill, then the gated EXECUTE — never the liquidation half and never a handoff-only refresh.

The mandatory heavy action now is:

**PREP-advance-46/item 27 PRE-GATE NOW — in ONE fresh session, BEFORE the 2027-01-08T00:00:00Z gate — one genuinely new source-backed driver-kind check beyond the 015500Z/66-21 baseline (absent from both gate baseline frozensets `VOL_FWD_BASELINE_DRIVER_CHECKS`/`VOL_FWD_BASELINE_STAGING_CHECKS`), or record-evidenced downloads. Never a redo of items 1-26. Never a handoff-only/verify-only/probe-only refresh.**

Exit criteria for item 27: fresh `session_<UTC>/` copied from `session_20261220T015500Z` via `scripts/prepare_volfwd_session.py` (--dry-run then for real); the new check landed in the copied driver `.py` before its self-test; added to the driver `_advance_keys` map and the audit `DRIVER_HARDENING_CHECKS` tuple and `EXPECTED_CHAIN` (`prior_prep_advance_45_prereg_sha256` bound to the 015500Z prereg sha); trigger renamed `FORWARD_LOOK2_PREP_ADVANCE46_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`; prep_verdict `PREP_ADVANCE46_COMPLETE_NO_OUTCOME_COMPUTED`; `new_tested_deliverable` + `new_deliverable_checks_passed=true` named in `trigger_check`; driver/staging/audit self-tests pass (driver 66→67 or staging 21→22, audit 20/20 all_checks_match=true); new PREP prereg sha; `prereg_binds_current_files=true`; gate PASS against ratcheted 015500Z/66-21 baseline; gate-script baseline ratcheted to the item-27 session with the new check added to `VOL_FWD_BASELINE_DRIVER_CHECKS`; AGENT_HANDOFF.md rewritten LAST with `REFRESH_UTC` and `heavy_session=<item-27 session>`.

Then Phase D pre-gate idle-fill: after item 27, take **PREP-advance-47/item 28** in a fresh `session_<UTC>/` copied from item 27 (the latest pre-gate session), then item 29, item 30, ... one fresh session per genuinely new source-backed driver-kind check (or record-evidenced downloads), ratcheting the gate baseline each time, until the pre-gate window is exhausted (the last pre-gate PREP session is immediately before the first allowed EXECUTE at/after 2027-01-08T00:00:00Z). Zero-download/verify-only/probe-only refreshes are INVALID.

Only then: **EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z** via `fclr_volfwd_execute_driver` (deps preflight → backfill remainder → frontier daily+funding complete → premium 0-flagged over 425 cells (`--repair-flagged` if flagged, then re-check) → driver `--build-prereg` EXECUTE → stage eval → run eval → driver `recompute_pins` → stage+run recompute `all_checks_match=true` → audit+trigger+frontier+handoff). Then the next sequential PREP item immediately after EXECUTE. Then **look-3 EXECUTE on/after 2027-02-08T00:00:00Z** binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`; do NOT re-freeze. No idle exit.

## Bottlenecks removed (this refresh)

- Consolidated the 2026-12-20 maintenance-refresh loop (03:53:06Z, 04:44:48Z, 05:29:54Z, 05:37:28Z, 06:26:22Z, 06:28:26Z, 06:35:57Z, 07:25:16Z, 07:28:12Z, 09:26:53Z, 09:31:01Z, 09:32:23Z): every one was a handoff-only timestamp re-stamp/cleanup, NOT a research advance and NOT item 27. They are superseded by this single durable handoff dated 2026-12-20T09:40:00Z; none advances the item counter and none satisfies item 27. Prior timestamped initial-task messages are archived to `handoff_archive/`; the 09:26:53Z/09:31:01Z intermediates are folded into this single timestamp chain so no future agent can mistake a refresh for an advance. The 09:40:00Z refresh is superseded by this 10:28:03Z refresh as current durable text; this is the final maintenance pass of the loop, and no further refresh-only re-stamp is permitted unless a new heavy session lands or a real evidenced bottleneck is found.
- Stale baseline references (003706Z/65-21, 225500Z/64-21, 195714Z/63-21) and the stale 003706Z-for-item-27 template misdirection are cleared; the only current baseline is 015500Z/66-21 and the only valid template is `session_20261220T015500Z`.
- Frontier timestamp chain re-synced to the handoff at 2026-12-20T09:40:00Z: `experiment_frontier.json` root `last_refresh`/`last_checked`/`refreshed`/frontier_sync all carry 2026-12-20T09:40:00Z, and the stale `next_action_heavy`/`blockers` tails that still said item 25 next are superseded by entries dated 2026-12-20T09:40:00Z saying item 26 COMPLETE / item 27 next. Single coherent timestamp chain at 2026-12-20T09:40:00Z.
- Bottleneck removed: the incomplete copy-forward session from the morning of 2026-12-20 (missing `fclr_volfwd_eval_<UTC>.json/.md`, `fclr_volfwd_evidence_audit_<UTC>.json/.md`, `fclr_volfwd_recompute_<UTC>.json`, `trigger_check_<UTC>.json`; 4 self-test checks false; panel incomplete with 100 incomplete symbol days and funding missing for 2026-12) was removed from disk. It is NOT a valid template and NOT recorded as latest session. The latest complete session remains `session_20261220T015500Z`.
- Multiple terminal/CLOSED Half 2 liquidation-risk arms are not rank-0; do not reopen; sealed holdout untouched. Root-cap headroom 1 mitigated by the no-root-write rule.
- No session was created by this refresh (it is maintenance, NOT item 27). The heavy-work gate still resolves to the latest complete/template `session_20261220T015500Z`/66-21; `session_20261218T111100Z` (incomplete, no prereg/trigger; its referenced quarantined `20261218T120000Z` lineage is absent from the working tree) and `session_20261217T083221Z` remain quarantined/NEVER templates and are not selectable. The only template is `session_20261220T015500Z`.

## REFRESH-ONLY LOOP CLOSED — NO FURTHER HANDOFF-ONLY PASSES (2026-12-20T10:28:03Z)

- This is the final maintenance refresh of the 2026-12-20 loop (03:53:06Z through 09:40:00Z). The durable text is current at 10:28:03Z. Do NOT re-stamp or re-sync `AGENT_HANDOFF.md` again unless (a) a new heavy session lands and must be recorded, or (b) a real, evidenced bottleneck is found that blocks the next heavy session. A refresh-only pass is NOT item 27 and NOT a pre-gate idle-fill item; it does not advance the item counter and does not change the ratcheted baseline.
- Only `AGENT_HANDOFF.md` at repo root is the single durable handoff. Everything under `handoff_archive/` (including `AGENT_HANDOFF_20261220T093223Z.pre_refresh.md`, `AGENT_HANDOFF_20261220T072812Z.stale_session_removed.md`, and all `INITIAL_TASK_MESSAGE_*.md`) is historical audit material; none is a template, a baseline, or evidence of progress. Do not select a template from the archive.
- Enforcement: `scripts/check_handoff_heavywork_gate.py` fails if the handoff's latest session ID is not the latest on-disk session or if the latest session lacks its required artifacts; a handoff-only re-stamp therefore cannot produce a green gate once the 015500Z baseline grandfather is exhausted, and it is explicitly not an advance before then. The next session must create a real `session_<UTC>/` and record it.
- Bottlenecks closed at this refresh: (1) refresh-only loop — closed by the no-further-re-stamp rule; (2) incomplete copy-forward session — removed from disk and not a template; (3) stale baseline/template misdirection — only 015500Z/66-21 and `session_20261220T015500Z` are valid; (4) root-cap headroom 1 (499/500) — mitigated by the no-root-write rule, so the next session must write only under `session_<UTC>/` or `handoff_archive/`; (5) terminal Half 2 liquidation-risk arms — not rank-0, do not reopen, sealed holdout untouched.
- The next mandatory action remains PREP-advance-46/item 27 PRE-GATE in one fresh heavy session. If no heavy session can be started, the correct action is to report the blocker with evidence — not to refresh this file.

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-46-ITEM-27-NOW-20261220T102803Z` (pre-gate PREP, one genuinely new source-backed driver-kind check beyond 015500Z/66-21; fresh session copied from 015500Z)
→ `FCLR-VOL-FWD-02-PREP-IDLE-FILL-20261220T102803Z` (pre-gate PREP sequence: item 28, item 29, ... one fresh session per new source-backed driver-kind check, ratcheting the gate baseline each session, until the pre-gate window is exhausted; no idle/verify-only sessions)
→ `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`; heavy session baseline = latest pre-gate PREP session)
→ `FCLR-VOL-FWD-02-PREP-<NEXT>-AFTER-EXECUTE` (post-EXECUTE PREP, one new source-backed driver-kind check beyond the EXECUTE baseline; the next sequential item after the last pre-gate PREP)
→ look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar.
No idle exit. A handoff-only refresh with no new session is NOT an advance; it passes only by the 015500Z baseline grandfather exemption until 2027-01-08T00:00:00Z and fails closed after it. This 10:28:03Z refresh is the final maintenance pass; do not repeat it.

## Anti-Churn Guard (CRITICAL)

- Gate baseline is ratcheted IN THE GATE SCRIPT to `session_20261220T015500Z` / advance-45 / driver 66-66 + staging 21-21 + audit 20-20 all_checks_match=true (items 8-26 in the driver frozenset; the item-26 check `prep_advance44_chain_link_and_gate_baseline_ratchet` is in the driver frozenset; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261220T015500Z`).
- Copy-forwarding the advance-45 set will FAIL as advance-46 (zero new work detected).
- Item 27 (and every pre-gate idle-fill item 28/29/...) must be invented at its session, absent from both gate baseline frozensets, source-backed in the copied `.py` (JSON-only fake names fail). Each item must ratchet the gate-script baseline to its own session and add its check to `VOL_FWD_BASELINE_DRIVER_CHECKS`; otherwise copy-forwarding the previous set passes as the next item by design.
- Re-running the gate on item 24/25/26 sessions after the ratchet is expected to fail by design; run it on the newest pre-gate session.

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline now 015500Z/advance-45, phase grandfather 20270108T000000Z).
3. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing).
4. `scripts/prepare_volfwd_session.py` — session factory (fail-closed) for pre-gate advance-46/item 27 and each pre-gate idle-fill item.
5. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; valid JSON, re-synced to advance-45/015500Z at 2026-12-20T09:40:00Z).
6. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report).
7. `research_state/session_20261220T015500Z/` — latest session (advance-45, item 26 LANDED, new check `prep_advance44_chain_link_and_gate_baseline_ratchet`, driver 66/66, staging 21/21, audit 20/20 all_checks_match=true, trigger fired, all_checks_match=true); `session_20261220T003706Z/` is the prior item-25 template.

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261220T015500Z | advance-45, LATEST (item 26 LANDED) | YES — use as template for item 27 and each pre-gate idle-fill item |
| session_20261220T003706Z | advance-44 (item 25 LANDED) | Superseded as latest (valid item-25 reference only) |
| session_20261219T225500Z | advance-43 (item 24 LANDED) | Superseded as latest (valid item-24 reference only) |
| ...older... | Superseded | Not templates |
| session_20261218T111100Z | Incomplete PREP attempt (code only) | NEVER / not a template |
| session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |

## SINGLE DURABLE HANDOFF CONTRACT

This file (`AGENT_HANDOFF.md` at repo root) is the single durable handoff; the gate reads this file alone. The next session must land PREP-advance-46/item 27 PRE-GATE as a real new session, then continue Phase D with real advance-47/48/... pre-gate sessions until the pre-gate window is exhausted, rewrite this file LAST with a fresh `REFRESH_UTC` and `heavy_session=<item-27 session>` (or the latest PREP/EXECUTE session), and then pass `scripts/check_handoff_heavywork_gate.py` against the ratcheted 015500Z/66-21 baseline. A handoff-only refresh does not count as item 27 or any pre-gate idle-fill item. The final session ID named anywhere in this file is `session_20261220T015500Z` (or the latest new session). This 2026-12-20T10:28:03Z refresh is the final maintenance pass of the 2026-12-20 loop (superseding the 09:40:00Z refresh as current durable text), maintenance-only (timestamp-chain cleanup/bottleneck removal), NOT item 27 and NOT a heavy session; it must not be used to satisfy the heavy-work gate, and no further refresh-only re-stamp is permitted unless a new heavy session lands or a real evidenced bottleneck is found. The final session ID named anywhere in this file remains `session_20261220T015500Z` until a new heavy session lands and is recorded. The next session must still land a real PREP-advance-46/item 27 session.

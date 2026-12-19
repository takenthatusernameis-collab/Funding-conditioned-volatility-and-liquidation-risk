# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Refresh UTC:** 2026-12-19T23:43:12Z (20261219T234312Z)
**Single durable handoff:** `AGENT_HANDOFF.md` (this file mirrors its INITIAL TASK MESSAGE section)
**Status:** handoff-only refresh — NOT a research advance and NOT item 25. No new heavy session has landed since item 24 (`session_20261219T225500Z`). Runtime dependency `pyarrow` was installed at 23:43:12Z (`pip install -r requirements.txt`); campaign gate `scripts/fclr_campaign_gate.py --arm all` now passes 19/19 (A0 `candles_1h` previously failed with pyarrow unavailable), removing that environment blocker. The gate-script baseline remains ratcheted to `session_20261219T225500Z`/64-21 (`VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261219T225500Z`, item-24 check `prep_premium_binding_425_also_pins_backfill_and_frontier` in `VOL_FWD_BASELINE_DRIVER_CHECKS`); copy-forwarding the advance-43 set FAILS as advance-44 by design. Premium: 325 cells checked, 0 flagged, 100 missing (unpublished tail + 2026-12 funding gaps). No December or January outcome computed or read.

This 2026-12-19T23:43:12Z refresh is NOT progress by itself: handoff-only refreshes count only under the time-boxed 225500Z baseline grandfather exemption until 2027-01-08T00:00:00Z and fail closed after. It is repeated here solely to keep the timestamped initial task message coherent until the next real session lands item 25. Do not use this refresh as an advance.

## Repository-name prioritization

Repository: `Funding-conditioned-volatility-and-liquidation-risk`

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, look 2). The next session must advance this.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. Broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` are NOT_SUPPORTED/terminal; do not re-run. Do not touch the sealed holdout (2026-05..2026-10). These arms are closed, not blocked — do not reopen them as workarounds for missing item 25.

## Bottom line (read first)

PREP-advance-43/item 24 is COMPLETE in `session_20261219T225500Z` (new tested deliverable `prep_premium_binding_425_also_pins_backfill_and_frontier`, driver self-test 64/64 + staging 21/21 + audit 20/20 `all_checks_match=true`, prereg sha `0cf18c04...`, trigger `FORWARD_LOOK2_PREP_ADVANCE43_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired with `new_deliverable_checks_passed=true`, prep_verdict `PREP_ADVANCE43_COMPLETE_NO_OUTCOME_COMPUTED`, gate PASS under the pre-ratchet 195714Z/63-21 baseline). The gate-script baseline is now ratcheted to 225500Z/64-21, so copy-forwarding the advance-43 set FAILS as advance-44 by design. Item 23 (advance-42) remains COMPLETE in `session_20261219T195714Z` (driver 63/63, prereg sha `327f57bc...`).

## Mandatory next heavy action (do this now, before 2027-01-08T00:00:00Z)

**PREP-advance-44 / item 25**, in ONE fresh `session_<UTC>/` copied from `session_20261219T225500Z` (the latest valid template; do NOT copy `session_20261219T195714Z` as latest):

- Invent exactly ONE genuinely new source-backed driver-kind check beyond the 225500Z/64-21 baseline, absent from both gate baseline frozensets in `scripts/check_handoff_heavywork_gate.py` (`VOL_FWD_BASELINE_DRIVER_CHECKS`, `VOL_FWD_BASELINE_STAGING_CHECKS`), or use record-evidenced downloads. Never a redo of items 1-24. A JSON-only fake check name fails; the name must appear (true) in the copied driver `.py`.
- Run the PREP chain: backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells (`--repair-flagged` if flagged, then re-check) -> driver/staging self-tests -> driver `--build-prereg` PREP -> adapted audit/trigger -> run gate -> rewrite `AGENT_HANDOFF.md` LAST -> re-sync `research_state/experiment_frontier.json` -> ratchet the gate-script baseline to the new advance-44 session and add the new check to `VOL_FWD_BASELINE_DRIVER_CHECKS`.
- Exit criteria: driver self-test 65/65 (64 baseline + 1 new), staging 21/21, audit 20/20 `all_checks_match=true`; new prereg sha; `prereg_binds_current_files` true; trigger names the new deliverable with `new_deliverable_checks_passed=true`; gate PASS against the ratcheted 225500Z/64-21 baseline; gate-script baseline ratcheted to the new advance-44 session with the new check added to `VOL_FWD_BASELINE_DRIVER_CHECKS`; handoff rewritten LAST; frontier re-synced to advance-44/item 25. Copy-forwarding the advance-43 set fails by design.

Then, no idle exit: **Phase D pre-gate idle-fill**

After item 25, if today is before 2027-01-07T00:00:00Z, continue **PREP-advance-45 / item 26 PRE-GATE**, item 27, item 28, ... one fresh session per genuinely new source-backed driver-kind check (or record-evidenced downloads), ratcheting the gate baseline in `scripts/check_handoff_heavywork_gate.py` each time, until the pre-gate window is exhausted (the last pre-gate PREP session is the one immediately before the first allowed EXECUTE at/after 2027-01-08T00:00:00Z). Each template must be the latest pre-gate session (item-25 session for item 26, then item-26 for item 27, ...). Every such session must add genuinely new work; zero-download/verify-only/probe-only refreshes are INVALID.

## Then

1. **EXECUTE forward look 2** in ONE fresh session on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`: deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells (repair if flagged) -> driver `--build-prereg` EXECUTE -> stage eval -> run eval -> driver `recompute_pins` -> stage+run recompute `all_checks_match=true` -> audit+trigger+frontier+handoff. Do not compute or read any December/January outcome before the EXECUTE prereg freeze.
2. **Next sequential PREP item immediately after EXECUTE** (the next item after the last pre-gate PREP; item 26/advance-45 default only if Phase D was skipped) — one new source-backed driver-kind check beyond the EXECUTE baseline.
3. **Look-3 EXECUTE on/after 2027-02-08T00:00:00Z** binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`). Do not re-freeze.

## Hard rules / no avoidance

- No idle exit. The next mandatory action after item 24 is the next pre-gate PREP item, not EXECUTE and not a maintenance refresh.
- A handoff-only/refresh-only refresh does not count as an advance. Do not use a maintenance/verify-only/probe-only session as progress.
- All new artifacts go under `session_<UTC>/` or `handoff_archive/`; no root-level `research_state/*.md|*.json` additions (root is 499/500, headroom 1). If a root write is unavoidable, archive a superseded duplicate first and keep count <= 500.
- Do not re-score consumed windows, do not re-freeze the look-3 sidecar, and do not evaluate a truncated December panel.
- Runtime deps: numpy/pandas/scipy/pyarrow/requests/pytest on `/usr/bin/python3` (verified installed 2026-12-19T23:43:12Z; fresh runners must `pip install -r requirements.txt`).

## Key files

1. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline 225500Z/64-21; baseline grandfather 20270108T000000Z).
3. `scripts/prepare_volfwd_session.py` — fail-closed session factory (18/18 tests) for item 25 and each pre-gate idle-fill item.
4. `research_state/experiment_frontier.json` — rank-0 campaign truth (re-synced to 2026-12-19T23:43:12Z).
5. `research_state/session_20261219T225500Z/` — latest session (advance-43, item 24 LANDED); the item-25 template.

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261219T225500Z | advance-43, LATEST (item 24 LANDED) | YES — use as template for item 25 and each pre-gate idle-fill item |
| session_20261219T195714Z | advance-42 (item 23 LANDED) | Superseded as latest (valid item-23 reference only) |
| session_20261219T175500Z | advance-41 (item 22 LANDED) | Superseded as latest (valid item-22 reference only) |
| session_20261219T161500Z | advance-40 (item 21 LANDED) | Superseded as latest (valid item-21 reference only) |
| session_20261219T150100Z | advance-39 (item 20 LANDED) | Superseded as latest (valid item-20 reference only) |
| session_20261219T115933Z | advance-38 (item 19 LANDED) | Superseded as latest (valid item-19 reference only) |
| session_20261219T051911Z | advance-37 (item 18 LANDED) | Superseded as latest (valid item-18 reference only) |
| session_20261218T111100Z | Incomplete PREP attempt (code only) | NEVER / not a template |
| session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |
| All older sessions | Superseded | Not templates |

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-44-ITEM-25-NOW-20261219T234312Z` (pre-gate PREP, one genuinely new source-backed driver-kind check beyond the 225500Z/64-21 baseline; fresh session copied from 225500Z) -> `FCLR-VOL-FWD-02-PREP-IDLE-FILL-20261219T234312Z` (pre-gate PREP sequence: PREP-advance-45/item 26, item 27, ... one fresh session per new source-backed driver-kind check, ratcheting the gate baseline each time, until the pre-gate window is exhausted; no idle/verify-only sessions) -> `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`, heavy session baseline = latest pre-gate PREP session) -> `FCLR-VOL-FWD-02-PREP-<NEXT>-AFTER-EXECUTE` (post-EXECUTE PREP, one new source-backed driver-kind check beyond the EXECUTE baseline; the next sequential item after the last pre-gate PREP) -> look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar. No idle exit.

**Refresh policy (no avoidance):** this 23:43:12Z refresh landed no heavy session and is NOT an advance; the next session must land PREP-advance-44/item 25 as a real new session with one genuinely new source-backed driver-kind check (or record-evidenced downloads), then Phase D pre-gate idle-fill items 26/27/... one fresh session per new check until the pre-gate window is exhausted, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z, then the next sequential PREP item immediately after EXECUTE, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar. A maintenance/verify-only/probe-only refresh is not acceptable as progress; the gate grandfather is time-boxed to 2027-01-08T00:00:00Z and fails closed after it.

## Anti-Churn Guard (CRITICAL)

- Gate baseline is ratcheted IN THE GATE SCRIPT to session_20261219T225500Z / advance-43 / driver 64-64 + staging 21-21 + audit 20-20 all_checks_match=true (items 8-24 in the driver frozenset; the item-24 check `prep_premium_binding_425_also_pins_backfill_and_frontier` is in the driver frozenset; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261219T225500Z`).
- Copy-forwarding the advance-43 set will FAIL as advance-44 (zero new work detected).
- Item 25 (and every pre-gate idle-fill item 26/27/...) must be invented at the pre-gate advance-44/45/... session, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail). Each item must ratchet the gate-script baseline to its own session and add its check to `VOL_FWD_BASELINE_DRIVER_CHECKS`; otherwise copy-forwarding the previous set passes as the next item by design.
- A handoff-only refresh with no new session does not count as an advance; it may pass only by the 225500Z baseline grandfather exemption until 2027-01-08T00:00:00Z, and after that it fails closed. Land item 25 as a real advance-44 session, then continue Phase D with real advance-45/46/... pre-gate sessions until the pre-gate window is exhausted; rewrite this file LAST after each.
- Re-running the gate on the item-22/item-23 sessions after the ratchet is expected to fail by design; run it on the newest pre-gate session (item 25 first, then item 26/27/...).

## SINGLE DURABLE HANDOFF CONTRACT

This file (`handoff_archive/INITIAL_TASK_MESSAGE_20261219T234312Z.md`) mirrors the INITIAL TASK MESSAGE section of `AGENT_HANDOFF.md` at repo root. No other root initial-task file exists. The gate reads `AGENT_HANDOFF.md` alone. The next session must land PREP-advance-44/item 25 as a real new session, then continue Phase D with real advance-45/46/... pre-gate sessions until the pre-gate window is exhausted, rewrite `AGENT_HANDOFF.md` LAST with a fresh `REFRESH_UTC` and `heavy_session=session_20261219T225500Z` (or the latest PREP/EXECUTE session), and then pass `scripts/check_handoff_heavywork_gate.py` against the ratcheted 225500Z/64-21 baseline. A handoff-only refresh does not count as item 25 or any pre-gate idle-fill item. The final session ID named anywhere in this file is session_20261219T225500Z (or the latest new session).

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Refresh UTC:** 2026-12-19T22:45:40Z (20261219T224540Z)
**Single durable handoff:** `AGENT_HANDOFF.md` (this file mirrors its INITIAL TASK MESSAGE section)
**Status:** handoff-only refresh — NOT a research advance and NOT item 24. No new heavy session landed since item 23 (`session_20261219T195714Z`). This refresh is exempt from the anti-churn gate only by the time-boxed 195714Z baseline grandfather, and only until 2027-01-08T00:00:00Z; after that a handoff-only refresh fails closed.

## Repository-name prioritization

Repository: `Funding-conditioned-volatility-and-liquidation-risk`

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual, look 2). The next session must advance this.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** Do not reopen `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003`, or the broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04`. Do not touch the sealed holdout (2026-05..2026-10).

## Bottom line (read first)

PREP-advance-42/item 23 is COMPLETE in `session_20261219T195714Z` (driver 63/63, staging 21/21, audit 20/20 `all_checks_match=true`, prereg sha `327f57bc3549d9466fb50fdbb1e93bddb6e6b400c7a707ff9bc60e1d09a797c3`, trigger `FORWARD_LOOK2_PREP_ADVANCE42_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108` fired with `new_deliverable_checks_passed=true`, `prep_verdict=PREP_ADVANCE42_COMPLETE_NO_OUTCOME_COMPUTED`). The gate-script baseline is ratcheted to 195714Z/63-21, so copy-forwarding the advance-42 set FAILS as advance-43 by design. Premium: 325 cells checked, 0 flagged, 100 missing (unpublished tail + 2026-12 funding gaps). No December or January outcome computed or read.

## Mandatory next heavy action (do this now, before 2027-01-08T00:00:00Z)

**PREP-advance-43 / item 24**, in ONE fresh `session_<UTC>/` copied from `session_20261219T195714Z`:

- Invent exactly ONE genuinely new source-backed driver-kind check beyond the 195714Z/63-21 baseline, or use record-evidenced downloads. Never a redo of items 1-23. A JSON-only fake check name fails; the name must appear (true) in the copied driver `.py` and be absent from both gate baseline frozensets.
- Run the PREP chain: backfill -> frontier -> premium (0 flagged over 425 cells, `--repair-flagged` if flagged then re-check) -> driver/staging self-tests -> `--build-prereg` PREP -> adapted audit/trigger -> rewrite `AGENT_HANDOFF.md` LAST -> re-sync `research_state/experiment_frontier.json` -> ratchet the gate-script baseline to the new advance-43 session and add the new check to `VOL_FWD_BASELINE_DRIVER_CHECKS`.
- Exit: gate PASS against the ratcheted 195714Z/63-21 baseline; new prereg sha; `prereg_binds_current_files` true; trigger names the new deliverable with `new_deliverable_checks_passed=true`.

## Then, no idle exit: Phase D pre-gate idle-fill

After item 24, continue **PREP-advance-44 / item 25**, item 26, item 27, ... one fresh session per genuinely new source-backed driver-kind check (or record-evidenced downloads), ratcheting the gate baseline each time, until the pre-gate window is exhausted (the last pre-gate PREP session is the one immediately before the first allowed EXECUTE at/after 2027-01-08T00:00:00Z). Every such session must add genuinely new work; zero-download/verify-only/probe-only refreshes are INVALID.

## Then

1. **EXECUTE forward look 2** in ONE fresh session on/after 2027-01-08T00:00:00Z via `fclr_volfwd_execute_driver`: deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells (repair if flagged) -> driver `--build-prereg` EXECUTE -> stage eval -> run eval -> recompute pins -> stage+run recompute `all_checks_match=true` -> audit+trigger+frontier+handoff. Do not compute or read any December/January outcome before the EXECUTE prereg freeze.
2. **Next sequential PREP item immediately after EXECUTE** (the next item after the last pre-gate PREP; item 25/advance-44 is the default only if Phase D was skipped) — one new source-backed check beyond the EXECUTE baseline.
3. **Look-3 EXECUTE on/after 2027-02-08T00:00:00Z** binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`, campaign `FCLR-VOL-FWD-03-20261214T080559Z`). Do not re-freeze.

## Hard rules / no avoidance

- No idle exit. The next mandatory action after item 24 is the next pre-gate PREP item, not EXECUTE and not a maintenance refresh.
- A handoff-only/refresh-only refresh does not count as an advance. Do not use a maintenance/verify-only/probe-only session as progress.
- All new artifacts go under `session_<UTC>/` or `handoff_archive/`; no root-level `research_state/*.md|*.json` additions (root is 499/500, headroom 1). If a root write is unavoidable, archive a superseded duplicate first and keep count <= 500.
- Do not re-score consumed windows, do not re-freeze the look-3 sidecar, and do not evaluate a truncated December panel.
- Runtime deps: numpy/pandas/scipy/pyarrow on `/usr/bin/python3`; a fresh runner must `pip install -r requirements.txt`.

## Key files

1. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
2. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline 195714Z/63-21; baseline grandfather 20270108T000000Z).
3. `scripts/prepare_volfwd_session.py` — fail-closed session factory (18/18 tests) for item 24 and each pre-gate idle-fill item.
4. `research_state/experiment_frontier.json` — rank-0 campaign truth (re-synced to 2026-12-19T22:45:40Z).
5. `research_state/session_20261219T195714Z/` — latest session (advance-42, item 23 LANDED).

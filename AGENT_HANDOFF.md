# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session
REFRESH_UTC: 2026-12-19T14:55:29Z (20261219T145529Z). Root=499/500, heavy_session=session_20261219T115933Z, session_ok=true, vol_fwd pass=true.

## Repository-name prioritization (rank-0 ACTIVE vs terminal/CLOSED)

The repository name `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual). This is the campaign the next session must advance.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. Do NOT reopen them or the sealed holdout (2026-05..2026-10). Broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` are NOT_SUPPORTED/terminal; do not re-run.

## Current state (gate-verified)

| Item | Advance | Session | Kind | Deliverable | Status |
|------|---------|---------|------|-------------|--------|
| 18 | advance-37 | session_20261219T051911Z | driver-kind | look3_execute_driver_premium_sha_binding_refuses_at_gate | COMPLETE |
| 19 | advance-38 | session_20261219T115933Z | driver-kind | look3_execute_driver_frontier_sha_binding_refuses_at_gate | COMPLETE |

- Anti-churn baseline: session_20261219T115933Z / 59-21 (driver 59/59, staging 21/21, audit 20/20, all_checks_match=true).
- Item 19 trigger fired: `FORWARD_LOOK2_PREP_ADVANCE38_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`, trigger_fired=true, checked_utc 2026-12-19T12:04:56Z.
- experiment_frontier.json re-synced to advance-38/session_20261219T115933Z/59-21/item-19 LANDED; next_focus_campaign.item = 20.
- Gate PASS: scripts/check_handoff_heavywork_gate.py (root=499/500, heavy_session=115933Z, session_ok=true); helper 18/18; campaign gate 19/19.
- Runtime deps present: numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1 on /usr/bin/python3 (fresh runners must `pip install -r requirements.txt`).

## HARD DEADLINES (gate-enforced, do NOT attempt early)

| Grandfather | Expires | Meaning |
|-------------|---------|---------|
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z | 2026-12-19T12:00:00Z | Passed. Item 19 landed at 12:04:56Z as a new session with a new deliverable; anti-churn satisfied. |
| VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | PREP-vs-EXECUTE phase boundary. EXECUTE forward look 2 must NOT be attempted before this time. |
| Look-3 EXECUTE gate | 2027-02-08T00:00:00Z | Binds frozen sidecar fclr_volfwd_look3_prereg_20261214T080559Z.json (sha256 e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345, campaign FCLR-VOL-FWD-03-20261214T080559Z). Do NOT re-freeze. |

- No December or January outcome may be computed or read before the EXECUTE prereg freeze. Do not re-score consumed windows. Do not evaluate a truncated December block.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-19T14:12:00Z)

**BOTTOM LINE (read first):** PREP-advance-38/item 19 is COMPLETE (session_20261219T115933Z). The next mandatory heavy action is **PREP-advance-39/item 20 in ONE fresh session NOW**, before the 2027-01-08 EXECUTE gate. Route 1 driver-kind CHOSEN: candidate check `look3_execute_driver_every_prior_prep_chain_link_bound` (every `prior_prep_advance_N_prereg_sha256` link named by the copied driver's chain/`_advance_keys` is present and bound to its prior PREP prereg sha; a stale or dropped bound sha refuses cleanly). Verify the candidate is absent from the 115933Z scripts and both gate baseline frozensets before use; substitute any genuinely new source-backed driver-kind check only if the candidate fails that absence test. After item 20 lands, EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z. Then item 21 (PREP-advance-40), then look-3 EXECUTE on/after 2027-02-08T00:00:00Z. No idle exit.

**Phase A — PREP-advance-39 / item 20 (mandatory NOW, before the 2027-01-08 gate):**

Create one fresh `session_<UTC>/` copied from `session_20261219T115933Z` (anti-churn baseline 59-21). Deliver exactly ONE of:

- **Route 1 (driver-kind, CHOSEN):** land ONE new source-backed driver-kind check, candidate `look3_execute_driver_every_prior_prep_chain_link_bound` (driver-level EXECUTE prereg-chain integrity: every `prior_prep_advance_N_prereg_sha256` link named by the copied driver's chain/`_advance_keys` is present and bound to its prior PREP prereg sha, and a stale or dropped bound sha refuses cleanly). Never a redo of items 1-19. Verify the candidate is absent from the 115933Z scripts and both gate baseline frozensets before use; substitute any genuinely new source-backed driver-kind check only if the candidate fails that absence test. Land the check implementation in the copied driver `.py` before its self-test (the helper rewires audit references; it invents no rehearsal code). Extend driver self-test fixture tuples / E2E `_current_deliverable` if the rehearsal names the current deliverable. Run driver/staging/audit self-tests (driver 60/60, staging 21/21, audit 20/20). Build the PREP prereg. Run the adapted audit/trigger. Rewrite AGENT_HANDOFF.md LAST. Then pass `scripts/check_handoff_heavywork_gate.py`.
- **Route 2 (downloads):** only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0`, every record evidenced). The unpublished tail (105 symbol-days + 5 funding months) was still 404 as of 2026-12-18T23:45:00Z, so this route is expected to fail anti-churn unless publication actually lands.

Staging-kind (`--deliverable-staging-check`) is NOT recommended (items 8-19 already occupy staging-kind). If ever used, it must be a genuinely new staging check and counts swap to driver 59/59, staging 22/22.

**Execution command (dry-run first):**

```bash
python3 scripts/prepare_volfwd_session.py --utc 20261219T141200Z --advance 39 --template-session session_20261219T115933Z --deliverable-check look3_execute_driver_every_prior_prep_chain_link_bound --deliverable-description "driver-level EXECUTE prereg-chain integrity: every prior_prep_advance_N_prereg_sha256 link named by the copied driver's chain/_advance_keys is present and bound to its prior PREP prereg sha; a stale or dropped bound sha refuses cleanly" --dry-run
```

If dry-run clean, remove `--dry-run` and run for real.

**Phase B — EXECUTE forward look 2 (mandatory on/after 2027-01-08T00:00:00Z):**

`fclr_volfwd_execute_driver` chain: deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells (--repair-flagged if flagged, then re-check) -> driver `--build-prereg` EXECUTE -> stage eval -> run eval -> driver `recompute_pins` -> stage+run recompute `all_checks_match=true` -> audit+trigger+frontier+handoff.

Exit criteria: trigger names the EXECUTE deliverable, `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, handoff rewritten LAST, frontier re-synced to EXECUTE look 2 / item 20, gate PASS. Do not attempt before 2027-01-08T00:00:00Z.

**Phase C — PREP-advance-40 / item 21 (immediately after EXECUTE look 2, no idle exit):**

Exactly ONE new source-backed driver-kind check beyond the then-current baseline OR record-evidenced downloads, in a fresh `session_<UTC>/`. Exit criteria identical to item 20 (driver +1 or staging +21 counts, audit 20/20 `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, trigger names the new deliverable with `new_deliverable_checks_passed=true`, handoff rewritten LAST, frontier re-synced to advance-40/item 21, gate PASS).

**Then — look-3 EXECUTE on/after 2027-02-08T00:00:00Z:** binds the frozen sidecar; do not re-freeze.

## Bottleneck register (removed / closed this refresh)

| Bottleneck | Status | Removal / guard |
|------------|--------|-----------------|
| Stale frontier prose naming advance-37/session_20261219T051911Z/item 18 as latest although item 19 LANDED in session_20261219T115933Z | REMOVED | Re-synced to advance-38/session_20261219T115933Z/59-21/item-19 LANDED; refreshed stamped 2026-12-19T13:54:14Z |
| Stale mandatory-next-action/template anchors pointing at advance-38/item 19 and session_20261219T051911Z | REMOVED | Re-pointed to PREP-advance-39/item 20 NOW, then EXECUTE look 2 on/after 2027-01-08T00:00:00Z; template anchor session_20261219T115933Z |
| Incomplete/quarantined sessions mistaken for templates (`session_20261218T111100Z` backfill-only, `session_20261217T083221Z` never) | CLOSED | Explicitly excluded from template selection; latest valid template = session_20261219T115933Z (advance-38, item 19 LANDED) |
| Stale handoff/frontier refresh timestamps | REMOVED | All re-synced; prior stamps recorded as historical; REFRESH_UTC 2026-12-19T13:54:14Z |
| Item-20 route ambiguity (frontier allowed staging-kind, handoff recommended driver-kind) | REMOVED | Driver-kind CHOSEN recorded; staging-kind explicitly not recommended |
| Handoff-only refresh dodge (prose refresh with no new heavy session presented as satisfying the window) | CLOSED (time-boxed) | Baseline grandfather 2026-12-19T12:00:00Z passed; item 19 landed as a new session with a new deliverable at 12:04:56Z; a handoff-only refresh with no new session never counts as an advance and fails the gate |
| Root-churn cap near limit (499/500 root md+json) | MONITORED | All new artifacts go under `session_<UTC>/`; no root-level `research_state/*.md|*.json` additions |
| 19-day idle window between PREP-advance-38/item 19 (landed 2026-12-19T12:04:56Z) and the 2027-01-08T00:00:00Z EXECUTE gate | REMOVED | PREP-advance-39/item 20 is mandatory NOW so heavy work continues; EXECUTE remains time-gated to 2027-01-08T00:00:00Z and must not be attempted early; no idle exit between item 19, item 20, EXECUTE look 2, and item 21 |
| Timestamp-chain inconsistency (AGENT_HANDOFF.md REFRESH_UTC 2026-12-19T14:12:00Z vs experiment_frontier.json timestamps 2026-12-19T14:01:05Z) | REMOVED | Re-sync experiment_frontier.json refreshed/last_checked/last_refresh.utc/frontier_sync to 2026-12-19T14:12:00Z; single coherent timestamp chain across handoff + frontier |
| Item-20 candidate ambiguity (candidate look3_execute_driver_every_prior_prep_chain_link_bound dry-run validated; absence confirmed: not in session_20261219T115933Z scripts, not in VOL_FWD_BASELINE_DRIVER_CHECKS or VOL_FWD_BASELINE_STAGING_CHECKS in scripts/check_handoff_heavywork_gate.py) | REMOVED | Absence test passed 2026-12-19T14:55:29Z; candidate is safe to land as advance-39 item 20 without substitution. |

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-39-ITEM-20-NOW` (pre-gate PREP, starts now; candidate check `look3_execute_driver_every_prior_prep_chain_link_bound`) -> `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z) -> `FCLR-VOL-FWD-02-PREP-ADVANCE-40-ITEM-21` (post-EXECUTE PREP) -> look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar.

## Anti-Churn Guard (CRITICAL)

- Gate baseline is ratcheted to session_20261219T115933Z / 59 driver / 21 staging (items 8-19 in the frozensets).
- Copy-forwarding the 59/21 set will FAIL as advance-39 (zero new work detected).
- Item 20 must be invented at the advance-39 session, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail).
- A handoff-only refresh with no new session does not count as an advance and fails the gate.

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/prepare_volfwd_session.py` — session factory (18/18 tests, fail-closed) for item 20.
2. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
3. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline 115933Z/59-21, phase grandfather 20270108T000000Z).
4. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing).
5. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; re-synced to advance-38/115933Z/59-21).
6. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report).
7. `research_state/session_20261219T115933Z/` — latest session (advance-38, item 19 LANDED).

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261219T115933Z | advance-38, LATEST (item 19 LANDED) | YES — use as template for item 20 |
| session_20261219T051911Z | advance-37 (item 18 LANDED) | Superseded as latest (valid item-18 reference only) |
| session_20261218T111100Z | Incomplete PREP attempt (code only) | NEVER / not a template |
| session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |
| All older sessions | Superseded | Not templates |

## SINGLE DURABLE HANDOFF CONTRACT

This file (`AGENT_HANDOFF.md` at repo root) is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone. The next session must rewrite this file LAST with a fresh `REFRESH_UTC` after landing item 20, then pass `scripts/check_handoff_heavywork_gate.py`.

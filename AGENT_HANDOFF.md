# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session
REFRESH_UTC: 2026-12-19T15:08:00Z (20261219T150800Z). Root=499/500, heavy_session=session_20261219T150100Z, session_ok=true, vol_fwd pass=true.

## Repository-name prioritization (rank-0 ACTIVE vs terminal/CLOSED)

The repository name `Funding-conditioned-volatility-and-liquidation-risk` has two halves:

1. **Half 1 — funding-conditioned volatility: rank-0, ACTIVE, only executable heavy work.** Campaign `FCLR-VOL-FWD-02-20261212T091813Z` (forward volatility accrual). This is the campaign the next session must advance.
2. **Half 2 — liquidation-risk: terminal/CLOSED on the frozen panel.** `FCLR-LIQ-CONTAGION-001`, `FCLR-JOINT-STRESS-REGIME-01`, `FCLR-JOINT-TAIL-DEPENDENCE-01`, `FCLR-SIGNAL-EXISTENCE-01/02`, `FCLR-POOLED-ROBUST-003` are COMPLETED_VALIDATED or SUPERSEDED_TERMINAL. Do NOT reopen them or the sealed holdout (2026-05..2026-10). Broad arms `FCLR-VOL-BROAD-01/02`, `FCLR-VOL-CORR-01`, `FCLR-VOL-STRESS-01`, `FCLR-VOL-JUMP-01..04` are NOT_SUPPORTED/terminal; do not re-run.

## Current state (gate-verified)

| Item | Advance | Session | Kind | Deliverable | Status |
|------|---------|---------|------|-------------|--------|
| 18 | advance-37 | session_20261219T051911Z | driver-kind | look3_execute_driver_premium_sha_binding_refuses_at_gate | COMPLETE |
| 19 | advance-38 | session_20261219T115933Z | driver-kind | look3_execute_driver_frontier_sha_binding_refuses_at_gate | COMPLETE |
| 20 | advance-39 | session_20261219T150100Z | driver-kind | look3_execute_driver_every_prior_prep_chain_link_bound | COMPLETE |

- Anti-churn baseline for the item-20 gate was session_20261219T115933Z / 59-21 (driver 59/59, staging 21/21, audit 20/20, all_checks_match=true). The item-20 gate PASSED under that baseline.
- Item 20 trigger: `FORWARD_LOOK2_PREP_ADVANCE39_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`, new_tested_deliverable=`look3_execute_driver_every_prior_prep_chain_link_bound`, new_deliverable_checks_passed=true.
- Item-20 PREP prereg sha256 `87f99c8c9fbc9e48b96a33c401a4c4a0eb065134dc767127a08b9439c0beac11`; it binds all 35 `prior_prep_advance_N_prereg_sha256` links (advance 10..38) and names `prior_session_id=session_20261219T115933Z`.
- Baseline now RATCHETED to session_20261219T150100Z / 60-21 for advance-40: the new item-20 check is in `VOL_FWD_BASELINE_DRIVER_CHECKS`, and `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261219T150100Z`. Copy-forwarding the 60-21 set will FAIL as advance-40; advance-40 must add a genuinely new driver-kind check (or record-evidenced downloads).
- Gate PASS was recorded for item 20 under the 115933Z/59-21 baseline before the ratchet. After ratcheting, re-running the gate on the item-20 session is expected to fail by design (it is now the baseline); run the gate on the advance-40 session.
- Runtime deps present: numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1 on /usr/bin/python3 (fresh runners must `pip install -r requirements.txt`).

## HARD DEADLINES (gate-enforced, do NOT attempt early)

| Grandfather | Expires | Meaning |
|-------------|---------|---------|
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | Ratcheted baseline grandfather for the 150100Z/60-21 baseline: the item-20 baseline session is grandfathered through the PREP phase, while the next advance-40 session is > baseline and must add a new check. The 2026-12-19T12:00:00Z row below is the historical item-19 deadline. |
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z | 2026-12-19T12:00:00Z | Passed (historical item-19 deadline). Item 19 landed at 12:04:56Z as a new session with a new deliverable; anti-churn satisfied. |
| VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | PREP-vs-EXECUTE phase boundary. EXECUTE forward look 2 must NOT be attempted before this time. |
| Look-3 EXECUTE gate | 2027-02-08T00:00:00Z | Binds frozen sidecar fclr_volfwd_look3_prereg_20261214T080559Z.json (sha256 e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345, campaign FCLR-VOL-FWD-03-20261214T080559Z). Do NOT re-freeze. |

- No December or January outcome may be computed or read before the EXECUTE prereg freeze. Do not re-score consumed windows. Do not evaluate a truncated December block.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-19T15:08:00Z)

**BOTTOM LINE (read first):** PREP-advance-39/item 20 is COMPLETE (session_20261219T150100Z, 60-21, new check `look3_execute_driver_every_prior_prep_chain_link_bound`, audit 20/20, prereg sha 87f99c8c...). The next mandatory heavy action is **PREP-advance-40/item 21 in ONE fresh session NOW, before the 2027-01-08 EXECUTE gate**. Route 1 driver-kind CHOSEN: candidate check `look3_execute_driver_every_prior_prep_chain_link_bound` is now BASELINE; invent a genuinely NEW source-backed driver-kind check (or use record-evidenced downloads) absent from the 150100Z/60-21 baseline. After item 21 lands, run EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z. Then PREP-advance-41/item 22 immediately after EXECUTE, then look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar. No idle exit.

**Phase A — PREP-advance-40 / item 21 (mandatory NOW, before the 2027-01-08 gate):**

Create one fresh `session_<UTC>/` copied from `session_20261219T150100Z` (anti-churn baseline 60-21). Deliver exactly ONE of:

- **Route 1 (driver-kind, CHOSEN):** land ONE new source-backed driver-kind check, absent from the 150100Z scripts and from `VOL_FWD_BASELINE_DRIVER_CHECKS`/`VOL_FWD_BASELINE_STAGING_CHECKS` in `scripts/check_handoff_heavywork_gate.py`. Candidate direction: an EXECUTE-side integrity check that the new PREP prereg's full advance-chain (all `prior_prep_advance_N_prereg_sha256` links, including the item-20 advance-39 link) is present, bound to the prior session prereg sha on disk, and that a stale/dropped link refuses cleanly — but do NOT re-land the item-20 check itself; it is baseline. Never a redo of items 1-20. Verify the candidate is absent from the 150100Z scripts and both gate baseline frozensets before use; substitute any genuinely new source-backed driver-kind check only if the candidate fails that absence test. Land the check implementation in the copied driver `.py` before its self-test (the helper rewires audit references; it invents no rehearsal code). Extend driver self-test fixture tuples / E2E `_current_deliverable` if the rehearsal names the current deliverable. Run driver/staging/audit self-tests (driver 61/61, staging 21/21, audit 20/20). Build the PREP prereg. Run the adapted audit/trigger. Rewrite AGENT_HANDOFF.md LAST. Then pass `scripts/check_handoff_heavywork_gate.py` with the ratcheted 150100Z/60-21 baseline.
- **Route 2 (downloads):** only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0`, every record evidenced). The unpublished tail was still 404 as of 2026-12-18T23:45:00Z; this route is expected to fail anti-churn unless publication actually lands.

Staging-kind (`--deliverable-staging-check`) is NOT recommended (items 8-20 already occupy staging-kind). If ever used, it must be a genuinely new staging check and counts swap to driver 60/60, staging 22/22.

**Sequencing guard (removed bottleneck):** run backfill -> frontier -> premium BEFORE the driver self-test. The item-6 leakage checks read the session's `fclr_volfwd_frontier_recompute_<UTC>.json`; a self-test run before the frontier exists yields 5 false item-6 checks. The new chain-link check also needs the template prereg and the prior session preregs on disk (they are historical and present).

**Execution command (dry-run first):**

```bash
python3 scripts/prepare_volfwd_session.py --utc 20261219T151500Z --advance 40 --template-session session_20261219T150100Z --deliverable-check <NEW_CHECK> --deliverable-description "<honest one-line description>" --dry-run
```

If dry-run clean, remove `--dry-run` and run for real. The helper adds the template session -> `prior_prep_advance_40_prereg_sha256` to the copied driver/audit chain and rewires the audit trigger/hardening references; it does not invent the check implementation.

**Phase B — EXECUTE forward look 2 (mandatory on/after 2027-01-08T00:00:00Z):**

`fclr_volfwd_execute_driver` chain: deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells (--repair-flagged if flagged, then re-check) -> driver `--build-prereg` EXECUTE -> stage eval -> run eval -> driver `recompute_pins` -> stage+run recompute `all_checks_match=true` -> audit+trigger+frontier+handoff.

Exit criteria: trigger names the EXECUTE deliverable, `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, handoff rewritten LAST, frontier re-synced to EXECUTE look 2 / item 21, gate PASS. Do not attempt before 2027-01-08T00:00:00Z.

**Phase C — PREP-advance-41 / item 22 (immediately after EXECUTE look 2, no idle exit):**

Exactly ONE new source-backed driver-kind check beyond the then-current baseline OR record-evidenced downloads, in a fresh `session_<UTC>/`. Exit criteria identical to item 21 (driver +1 or staging +21 counts, audit 20/20 `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, trigger names the new deliverable with `new_deliverable_checks_passed=true`, handoff rewritten LAST, frontier re-synced to advance-41/item 22, gate PASS against the then-current baseline).

**Then — look-3 EXECUTE on/after 2027-02-08T00:00:00Z:** binds the frozen sidecar; do not re-freeze. If a look-3 PREP is required before look-3 EXECUTE, land it as the next PREP item immediately after EXECUTE look 2, before the 2027-02-08 gate.

## Bottleneck register (removed / closed this refresh)

| Bottleneck | Status | Removal / guard |
|------------|--------|-----------------|
| Item-19 frontier stale (latest heavy session named 115933Z while item 20 session 150100Z existed on disk) | REMOVED | Handoff re-pointed to 150100Z/60-21; gate no longer reports HANDOFF_STALE_LATEST_SESSION |
| Item-20 new check initially false due to source extraction (`_advance_keys = {` matched the string literal inside the check itself) and a missing `import re` / `_ke` typo | REMOVED | Line-anchored regex for the last `_advance_keys` assignment, slice `_cb:_ke`, added `import re`; self-test now 60/60 |
| Item-6 leakage checks false when driver self-test runs before the session frontier JSON exists | GUARDED | Sequencing guard: backfill -> frontier -> premium before driver self-test; item-6 reads the session frontier JSON |
| 19-day idle window between item 20 (2026-12-19T15:01Z) and the 2027-01-08T00:00:00Z EXECUTE gate | REMOVED | PREP-advance-40/item 21 moved BEFORE the gate; PREP-advance-41/item 22 scheduled immediately after EXECUTE look 2; no idle exit |
| Gate baseline copy-forward hole (item-20 check not in baseline would let advance-40 copy it forward) | REMOVED | Baseline ratcheted to 150100Z/60-21; item-20 check added to `VOL_FWD_BASELINE_DRIVER_CHECKS`; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261219T150100Z` |
| Audit campaign-status prose accumulated every historical "incl. new tested deliverable" phrase (cosmetic, not a gate blocker) | MONITORED | Leave it; the gate binds the trigger JSON, not the prose. Do not hand-edit the frozen look-3 sidecar. |
| Root-churn cap near limit (499/500 root md+json) | MONITORED | All new artifacts go under `session_<UTC>/`; no root-level `research_state/*.md|*.json` additions |
| Timestamp-chain inconsistency (handoff vs frontier) | REMOVED | Both re-synced to 2026-12-19T15:08:00Z; single coherent timestamp chain |
| Item-20 route ambiguity (staging vs driver) | CLOSED | Driver-kind CHOSEN and landed; staging-kind explicitly not recommended |

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-40-ITEM-21-NOW` (pre-gate PREP, starts now; one genuinely new source-backed driver-kind check beyond the 150100Z/60-21 baseline, or record-evidenced downloads) -> `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z) -> `FCLR-VOL-FWD-02-PREP-ADVANCE-41-ITEM-22-AFTER-EXECUTE` (post-EXECUTE PREP, one new check) -> look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar.

## Anti-Churn Guard (CRITICAL)

- Gate baseline is ratcheted to session_20261219T150100Z / 60 driver / 21 staging (items 8-20 in the frozensets; the item-20 check is in the driver frozenset).
- Copy-forwarding the 60-21 set will FAIL as advance-40 (zero new work detected).
- Item 21 must be invented at the advance-40 session, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail).
- A handoff-only refresh with no new session does not count as an advance and fails the gate.
- Re-running the gate on the item-20 session after the ratchet is expected to fail by design; run it on advance-40.

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/prepare_volfwd_session.py` — session factory (18/18 tests, fail-closed) for item 21.
2. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
3. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline now 150100Z/60-21, phase grandfather 20270108T000000Z).
4. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing).
5. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; re-synced to advance-39/150100Z/60-21).
6. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report).
7. `research_state/session_20261219T150100Z/` — latest session (advance-39, item 20 LANDED, 60-21, new check true, prereg sha 87f99c8c...).

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261219T150100Z | advance-39, LATEST (item 20 LANDED) | YES — use as template for item 21 |
| session_20261219T115933Z | advance-38 (item 19 LANDED) | Superseded as latest (valid item-19 reference only) |
| session_20261219T051911Z | advance-37 (item 18 LANDED) | Superseded as latest (valid item-18 reference only) |
| session_20261218T111100Z | Incomplete PREP attempt (code only) | NEVER / not a template |
| session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |
| All older sessions | Superseded | Not templates |

## SINGLE DURABLE HANDOFF CONTRACT

This file (`AGENT_HANDOFF.md` at repo root) is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone. The next session must rewrite this file LAST with a fresh `REFRESH_UTC`, heavy_session=session_20261219T150100Z (or the new advance-40 session), and a new initial-task timestamp after landing item 21, then pass `scripts/check_handoff_heavywork_gate.py` against the ratcheted 150100Z/60-21 baseline. The final session ID named anywhere in this file is session_20261219T150100Z.
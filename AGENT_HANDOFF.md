# AGENT HANDOFF — Single Durable Handoff for Next Agentic Work Session
REFRESH_UTC: 2026-12-19T19:43:48Z (20261219T194348Z). Root=499/500, heavy_session=session_20261219T175500Z, session_ok=true, vol_fwd pass=true. Gate re-verified green at this refresh; no new heavy session landed since 175500Z.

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
| 21 | advance-40 | session_20261219T161500Z | driver-kind | prep_newest_chain_link_bound_in_driver_and_audit | COMPLETE |
| 22 | advance-41 | session_20261219T175500Z | driver-kind | prep_prereg_phase_status_and_freeze_boundary_enforced | COMPLETE |

- Item-22 gate baseline was session_20261219T161500Z / 61-21 (driver 61/61, staging 21/21, audit 20/20, all_checks_match=true). The item-22 gate PASSED under that baseline.
- Item-22 deliverable: `prep_prereg_phase_status_and_freeze_boundary_enforced` — verifies the session PREP prereg declares phase=PREP, status=FROZEN_PRE_OUTCOMES, frozen_before_outcomes=true, outcome_data_inspected_before_freeze=false, frozen_utc after the template and before 2027-01-08T00:00:00Z, and that build_prereg refuses an EXECUTE-phase prereg (incomplete premium) and refuses a PREP stamp at/after the grandfather expiry. Source-backed in the copied driver .py (new check function + registration + self-test fixture), named in the trigger JSON via `new_tested_deliverable`, with `new_deliverable_checks_passed=true`. Absent from both gate baseline frozensets.
- Item-22 PREP prereg: `research_state/session_20261219T175500Z/fclr_volfwd_prereg_20261219T175500Z.json`, sha256 `27cfaf3522fae8e3108784cee2bca3e8457c523ca3e849c017eeb663b47fb722`, phase PREP, session_20261219T175500Z. Audit 20/20 `all_checks_match=true`, `prereg_chain=true`, `prereg_binds_current_files=true`; trigger names the new deliverable with `new_deliverable_checks_passed=true`.
- Driver self-test 62/62 (61 baseline + 1 new), staging self-test 21/21, audit 20/20 for the new session.
- Baseline is now RATCHETED to session_20261219T175500Z / 62-21 for advance-42: the new item-22 check is in `VOL_FWD_BASELINE_DRIVER_CHECKS`, and `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261219T175500Z`. Copy-forwarding the 62-21 set will FAIL as advance-42; advance-42 must add a genuinely new driver-kind check (or record-evidenced downloads).
- The item-21 session (161500Z/61-21) is now the prior template, not the baseline. Re-running the gate on it is expected to fail by design; run the gate on advance-42.
- Runtime deps present: numpy 2.5.5/pandas 3.1.2/scipy 1.18.1/pyarrow 26.0.1 on /usr/bin/python3 (fresh runners must `pip install -r requirements.txt`).
- Gate re-verified at 2026-12-19T18:05:00Z: `scripts/check_handoff_heavywork_gate.py` -> `[PASS] handoff-heavywork gate: handoff=True markers=True heavy_session=session_20261219T175500Z session_ok=True root=499/500 reason=OK`. Ground is green; item 23 (advance-42) must now add genuinely new work (copy-forward of the 62-21 set fails by design).

## HARD DEADLINES (gate-enforced, do NOT attempt early)

| Grandfather | Expires | Meaning |
|-------------|---------|---------|
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | Ratcheted baseline grandfather for the 175500Z/62-21 baseline: the item-22 baseline session is grandfathered through the PREP phase, while the next advance-42 session is > baseline and must add a new check. |
| VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261219T120000Z | 2026-12-19T12:00:00Z | Passed (historical item-19 deadline). Item 19 landed at 12:04:56Z as a new session with a new deliverable; anti-churn satisfied. |
| VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z | 2027-01-08T00:00:00Z | PREP-vs-EXECUTE phase boundary. EXECUTE forward look 2 must NOT be attempted before this time. |
| Look-3 EXECUTE gate | 2027-02-08T00:00:00Z | Binds frozen sidecar fclr_volfwd_look3_prereg_20261214T080559Z.json (sha256 e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345, campaign FCLR-VOL-FWD-03-20261214T080559Z). Do NOT re-freeze. |

- No December or January outcome may be computed or read before the EXECUTE prereg freeze. Do not re-score consumed windows. Do not evaluate a truncated December panel.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-19T19:43:48Z)

**BOTTOM LINE (read first):** PREP-advance-41/item 22 is COMPLETE (session_20261219T175500Z, 62-21, new check `prep_prereg_phase_status_and_freeze_boundary_enforced`, prereg sha 27cfaf35..., audit 20/20, gate PASS under ratcheted 161500Z/61-21 baseline before ratchet). The next mandatory heavy action is **PREP-advance-42/item 23 in ONE fresh session NOW, before the 2027-01-08 EXECUTE gate — do not idle**. Route 1 driver-kind CHOSEN: invent ONE genuinely NEW source-backed driver-kind check absent from the 175500Z/62-21 baseline and from both gate baseline frozensets (`VOL_FWD_BASELINE_DRIVER_CHECKS`/`VOL_FWD_BASELINE_STAGING_CHECKS` in `scripts/check_handoff_heavywork_gate.py`). Do NOT re-land item 22 (it is baseline) or items 1-22. After item 23 lands, run **EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z**, then **PREP-advance-43/item 24 immediately after EXECUTE**, then **look-3 EXECUTE on/after 2027-02-08T00:00:00Z** binding the frozen sidecar. No idle exit.

**Phase A — PREP-advance-42 / item 23 (mandatory NOW, before the 2027-01-08 gate):**

Create one fresh `session_<UTC>/` copied from `session_20261219T175500Z` (anti-churn baseline 62-21). Deliver exactly ONE of:

- **Route 1 (driver-kind, CHOSEN):** land ONE new source-backed driver-kind check, absent from the 175500Z scripts and from `VOL_FWD_BASELINE_DRIVER_CHECKS`/`VOL_FWD_BASELINE_STAGING_CHECKS` in `scripts/check_handoff_heavywork_gate.py`. Candidate direction (NOT item 22): a PREP prereg phase/status/freeze-boundary integrity extension, e.g. verifying the look-3 prereg sidecar's freeze boundary (frozen_before_outcomes=true, phase=PREP, frozen_utc before 2027-02-08 gate), or a premium binding integrity check at the driver level distinct from items 18-22. Verify the candidate is absent from the 175500Z scripts and both gate baseline frozensets before use; substitute any genuinely new source-backed driver-kind check only if the candidate fails that absence test. Land the check implementation in the copied driver `.py` before its self-test. Extend driver self-test fixture tuples / E2E `_current_deliverable` if the rehearsal names the current deliverable. Run driver/staging/audit self-tests (driver 63/63, staging 21/21, audit 20/20). Build the PREP prereg. Run the adapted audit/trigger. Rewrite AGENT_HANDOFF.md LAST. Then pass `scripts/check_handoff_heavywork_gate.py` with the ratcheted 175500Z/62-21 baseline.
- **Route 2 (downloads):** only if new December daily cells are published on Binance Vision (record-evidenced downloads with zip sha256+URL per record; `downloaded_verified>0`, every record evidenced). The unpublished tail was still 404 as of 2026-12-18T23:45:00Z; this route is expected to fail anti-churn unless publication actually lands.

Staging-kind (`--deliverable-staging-check`) is NOT recommended (items 8-21 already occupy staging-kind). If ever used, it must be a genuinely new staging check and counts swap to driver 62/62, staging 22/22.

**Sequencing guard (removed bottleneck):** run backfill -> frontier -> premium BEFORE the driver self-test. The item-6 leakage checks read the session's `fclr_volfwd_frontier_recompute_<UTC>.json`; a self-test run before the frontier exists yields 5 false item-6 checks. The new chain-link check also needs the template prereg and the prior session preregs on disk (they are historical and present).

**Execution command (dry-run first):**

```bash
python3 scripts/prepare_volfwd_session.py --utc 20261219T183000Z --advance 42 --template-session session_20261219T175500Z --deliverable-check <NEW_CHECK> --deliverable-description "<honest one-line description>" --dry-run
```

If dry-run clean, remove `--dry-run` and run for real. The helper adds the template session -> `prior_prep_advance_41_prereg_sha256` to the copied driver/audit chain and rewires the audit trigger/hardening references; it does not invent the check implementation.

**Phase B — EXECUTE forward look 2 (mandatory on/after 2027-01-08T00:00:00Z):**

`fclr_volfwd_execute_driver` chain: deps preflight -> backfill remainder -> frontier daily+funding complete -> premium 0-flagged over 425 cells (--repair-flagged if flagged, then re-check) -> driver `--build-prereg` EXECUTE -> stage eval -> run eval -> driver `recompute_pins` -> stage+run recompute `all_checks_match=true` -> audit+trigger+frontier+handoff.

Exit criteria: trigger names the EXECUTE deliverable, `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, handoff rewritten LAST, frontier re-synced to EXECUTE look 2 / item 22, gate PASS. Do not attempt before 2027-01-08T00:00:00Z.

**Phase C — PREP-advance-43 / item 24 (immediately after EXECUTE look 2, no idle exit):**

Exactly ONE new source-backed driver-kind check beyond the then-current baseline OR record-evidenced downloads, in a fresh `session_<UTC>/`. Exit criteria identical to item 22 (driver +1 or staging +21 counts, audit 20/20 `all_checks_match=true`, new prereg sha, `prereg_binds_current_files` true, trigger names the new deliverable with `new_deliverable_checks_passed=true`, handoff rewritten LAST, frontier re-synced to advance-43/item 24, gate PASS against the then-current baseline).

**Then — look-3 EXECUTE on/after 2027-02-08T00:00:00Z:** binds the frozen sidecar; do not re-freeze. If a look-3 PREP is required before look-3 EXECUTE, land it as the next PREP item immediately after EXECUTE look 2, before the 2027-02-08 gate.

## Bottleneck register (removed / closed this refresh)

| Bottleneck | Status | Removal / guard |
|------------|--------|-----------------|
| Item-19 frontier stale (latest heavy session named 115933Z while item 20 session 150100Z existed on disk) | REMOVED | Handoff re-pointed to 150100Z/60-21; gate no longer reports HANDOFF_STALE_LATEST_SESSION |
| Item-20 new check initially false due to source extraction (`_advance_keys = {` matched the string literal inside the check itself) and a missing `import re` / `_ke` typo | REMOVED | Line-anchored regex for the last `_advance_keys` assignment, slice `_cb:_ke`, added `import re`; self-test now 60/60 |
| Item-6 leakage checks false when driver self-test runs before the session frontier JSON exists | GUARDED | Sequencing guard: backfill -> frontier -> premium before driver self-test; item-6 reads the session frontier JSON |
| 19-day idle window between item 20 (2026-12-19T15:01Z) and the 2027-01-08T00:00:00Z EXECUTE gate | PARTIALLY REMOVED | Item 21 landed before the gate (161500Z). Item 22 landed before the gate (175500Z). The remaining window is addressed by scheduling PREP-advance-42/item 23 BEFORE the gate, so there is no idle exit between item 22 and EXECUTE. |
| Gate baseline copy-forward hole (item-21 check not in baseline would let advance-40 copy it forward) | REMOVED | Baseline ratcheted to 161500Z/61-21; item-21 check added to `VOL_FWD_BASELINE_DRIVER_CHECKS`; `VOL_FWD_ANTI_CHURN_BASELINE_SESSION=session_20261219T161500Z` |
| Item-21 check initially false in the copied driver because the item-20 fixture hardcoded the prior advance instead of binding every `_advance_keys` link to disk | REMOVED | Item-20 fixture now binds every link to its on-disk PREP sha (generation-general), and the new item-21 check covers the advance-39 link in driver + audit; self-test 61/61 |
| Item-22 `prep_newest_chain_link_bound_in_driver_and_audit` hardcoded to advance_39, fails when copied to advance-41 (template maps to advance_40) | REMOVED | Check now derives `_new_key` dynamically from the driver's `_advance_keys` mapping instead of hardcoding advance_39; self-test 62/62 |
| Audit campaign-status prose accumulated every historical "incl. new tested deliverable" phrase (cosmetic, not a gate blocker) | MONITORED | Leave it; the gate binds the trigger JSON, not the prose. Do not hand-edit the frozen look-3 sidecar. |
| Root-churn cap near limit (499/500 root md+json) | MONITORED | All new artifacts go under `session_<UTC>/`; no root-level `research_state/*.md|*.json` additions |
| Timestamp-chain inconsistency (handoff vs frontier) | REMOVED | Both re-synced to 2026-12-19T16:07:00Z; single coherent timestamp chain |
| Item-22 route ambiguity (staging vs driver) | CLOSED | Driver-kind CHOSEN and landed; staging-kind explicitly not recommended |
| Item-22 fixture/copy-forward risk (baseline not ratcheted after landing) | REMOVED | Gate baseline ratcheted to 175500Z/62-21 and item-22 check added to the driver frozenset before the handoff rewrite; gate PASS on 175500Z |

## NEXT FOCUS CAMPAIGN (MANDATORY, NO IDLE EXIT)

`FCLR-VOL-FWD-02-PREP-ADVANCE-42-ITEM-23-NOW` (pre-gate PREP, one genuinely new source-backed driver-kind check beyond the 175500Z/62-21 baseline, or record-evidenced downloads) -> `FCLR-VOL-FWD-02-EXECUTE-LOOK2-20270108` (time-gated EXECUTE on/after 2027-01-08T00:00:00Z) -> `FCLR-VOL-FWD-02-PREP-ADVANCE-43-ITEM-24-AFTER-EXECUTE` (post-EXECUTE PREP, one new check) -> look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding the frozen sidecar.

## Anti-Churn Guard (CRITICAL)

- Gate baseline is ratcheted to session_20261219T175500Z / 62 driver / 21 staging (items 8-22 in the frozensets; the item-22 check is in the driver frozenset).
- Copy-forwarding the 62-21 set will FAIL as advance-42 (zero new work detected).
- Item 23 must be invented at the advance-42 session, absent from both gate baseline frozensets, and source-backed in the copied `.py` (JSON-only fake names fail).
- A handoff-only refresh with no new session does not count as an advance and fails the gate.
- Re-running the gate on the item-21 session after the ratchet is expected to fail by design; run it on advance-42.

## KEY FILES TO READ FIRST IN NEXT SESSION

1. `scripts/prepare_volfwd_session.py` — session factory (18/18 tests, fail-closed) for item 23.
2. `scripts/fclr_volfwd_execute_driver` — EXECUTE driver for look 2 (time-gated to 2027-01-08T00:00:00Z).
3. `scripts/check_handoff_heavywork_gate.py` — heavy-work + anti-churn gate (baseline now 175500Z/62-21, phase grandfather 20270108T000000Z).
4. `scripts/next_campaign_status.py` — campaign truth (run with `--json` for machine parsing).
5. `research_state/experiment_frontier.json` — rank-0 campaign state (source of truth; re-synced to advance-41/175500Z/62-21).
6. `scripts/fclr_campaign_gate.py` — definition-of-done gate (re-run `--arm all` and report).
7. `research_state/session_20261219T175500Z/` — latest session (advance-41, item 22 LANDED, 62-21, new check true, prereg sha 27cfaf35...).

## SESSION TRIAGE (do NOT select wrong template)

| Session | Role | Valid Template? |
|---------|------|-----------------|
| session_20261219T175500Z | advance-41, LATEST (item 22 LANDED) | YES — use as template for item 23 |
| session_20261219T161500Z | advance-40 (item 21 LANDED) | Superseded as latest (valid item-21 reference only) |
| session_20261219T150100Z | advance-39 (item 20 LANDED) | Superseded as latest (valid item-20 reference only) |
| session_20261219T115933Z | advance-38 (item 19 LANDED) | Superseded as latest (valid item-19 reference only) |
| session_20261219T051911Z | advance-37 (item 18 LANDED) | Superseded as latest (valid item-18 reference only) |
| session_20261218T111100Z | Incomplete PREP attempt (code only) | NEVER / not a template |
| session_20261217T083221Z | Incomplete (never) | NEVER / quarantined |
| All older sessions | Superseded | Not templates |

## SINGLE DURABLE HANDOFF CONTRACT

This file (`AGENT_HANDOFF.md` at repo root) is the single durable artifact. No other root `AGENT_HANDOFF_*.md` or initial-task file exists. The gate reads this file alone. The next session must rewrite this file LAST with a fresh `REFRESH_UTC`, heavy_session=session_20261219T175500Z (or the new advance-42 session), and a new initial-task timestamp after landing item 23, then pass `scripts/check_handoff_heavywork_gate.py` against the ratcheted 175500Z/62-21 baseline. The final session ID named anywhere in this file is session_20261219T175500Z.

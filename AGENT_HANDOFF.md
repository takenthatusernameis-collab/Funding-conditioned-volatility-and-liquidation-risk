# AGENT HANDOFF — 2026-12-17T11:18:55Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Repository:** `Funding-conditioned-volatility-and-liquidation-risk`
**Durable handoff:** this file is the single active handoff. All prior handoffs are archived under `handoff_archive/` and are stale; do not re-read them for instructions.
**Handoff timestamp:** 2026-12-17T11:18:55Z
**Next valid EXECUTE window:** on/after 2027-01-08T00:00:00Z
**Look-3 EXECUTE window:** on/after 2027-02-08T00:00:00Z (frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json`, sha256 e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345)
**Grandfather / phase marker:** `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z`

### START HERE (next agent)
```bash
cd /home/runner/work/Funding-conditioned-volatility-and-liquidation-risk/Funding-conditioned-volatility-and-liquidation-risk
date -u
python3 scripts/check_handoff_heavywork_gate.py --json   # expect failures=[] and vol_fwd.phase="PREP"
python3 scripts/next_campaign_status.py | tail -40       # rank-0 ACTIVE: FCLR-VOL-FWD-02-20261212T091813Z
cat research_state/session_20261217T091916Z/trigger_check_20261217T091916Z.json
cat research_state/session_20261217T091916Z/fclr_volfwd_prereg_20261217T091916Z.md
```
If `date -u` < 2027-01-08: do NOT fake EXECUTE. Verify the PREP bundle is intact, do not compute any 2026-12/2027-01 outcome, and either wait or run only a legitimate zero-download PREP advance with a new source-backed tested deliverable (none is currently owed). If `date -u` >= 2027-01-08: run the EXECUTE template below in ONE fresh session.

### REPOSITORY-NAME PRIORITY
The name leads with **Funding-conditioned-volatility**. That lead pillar is the only repo-name frontier with admissible free data left:
- **Half 1 — Funding-conditioned volatility:** 16+ confirmatory campaigns across 2 source families (ironflow_bulk 342-coin + Binance 5-symbol) are closed NOT_SUPPORTED. Program closure certified by `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01` (session_20261129T181533Z). The forward volatility accrual (FCLR-VOL-FWD) is the sole remaining admissible campaign.
- **Half 2 — Liquidation risk:** `FCLR-LIQ-CONTAGION-001` forecast-skill COMPLETED_VALIDATED NOT_SUPPORTED (session_20261201T141300Z); Track-B boundary-breach CLOSED NOT_SUPPORTED. No remaining admissible source.
Both halves are structurally exhausted per the program-closure synthesis. Do not reopen them. Do not declare the program closed while FCLR-VOL-FWD-02 is unexecuted.

### CURRENT RANK-0 CAMPAIGN (ONLY ACTIVE HEAVY WORK)
**`FCLR-VOL-FWD-02-20261212T091813Z` — Forward Volatility Accrual, Look 2 (2026-12 block, k=2, α₂=0.05/(2·3)=0.00833...)**

| Field | Value |
|-------|-------|
| Status | `READY_EXECUTE` (program_status: `ACTIVE`) |
| Phase | `PREP` (PREP-advance-24, session_20261217T091916Z); gate phase `PREP`, grandfather NOT expired |
| Prereg | Frozen 2026-12-17T09:33:21Z, sha256 `6bcee280fcda040f82d9833481fa2a0d5a9d277714638dd516976d27534a75f3`, frozen_before_outcomes=true, outcome_data_read=false |
| Evidence audit | `all_checks_match=true` (20/20 checks; includes driver/staging self-tests, prereg chain incl. prior advances 2-23, look-3 scaffold, premium clear, no outcome artifacts in PREP) |
| Latest trigger | `FORWARD_LOOK2_READINESS_ITEM7_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`, trigger_fired=true, prep_verdict=`PREP_READINESS_ITEM7_COMPLETE_NO_OUTCOME_COMPUTED` |
| New deliverable (item 7) | key/schema robustness: duplicate_out_of_order_keys_detected, funding_missing_not_zero_filled, mark_index_alignment_tolerance_enforced, delisted_symbol_identity_preserved, interrupted_grid_resumes_exact_terminal_keys — all true in source + check JSON; synthetic fixtures only, no outcome data read |
| Driver self-test | 54/54 checks true (`fclr_volfwd_execute_driver_check_20261217T091916Z.json`, all_checks_match=true) |
| Staging helper | 12/12 checks true (`fclr_volfwd_staging_check_20261217T091916Z.json`, all_checks_match=true) |
| Premium check | 314/425 cells checked, 0 flagged, max median|close|=0.000602775; 111 cells not yet published |
| Frontier | incomplete only in the unpublished Dec-2026 tail (111 symbol-days) + funding-2026-12 missing for BTCUSDT/ETHUSDT/BNBUSDT/SOLUSDT/XRPUSDT; split readiness daily=False, funding_monthly=False; Dec-13 control = 200 OK, Dec-14/15 = HTTP 404 (unpublished) |
| Last verdict | `LOOK_1_NOT_SUPPORTED` (session_20261212T085247Z; primary C2 vs B1 @24h rel +3.344%, 95% CI [-9.04%, +4.34%], p=0.731 vs α₁=0.025) |
| Time gate | EXECUTE ONLY on/after 2027-01-08T00:00:00Z (Dec-2026 daily cells, fundingRate-2026-12 monthly, and 168h secondary maturity) |
| Look-3 scaffold | FROZEN as sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 e7859748...); look-3 EXECUTE binds it on/after 2027-02-08, never re-freeze |

**Stale numbers to ignore:** the superseded 2026-12-16T11:49:30Z handoff and any advance-13/sha 3f7df800/290-cell text are outdated. Current truth is advance-24, sha 6bcee280..., 314 cells. The evidence_audit JSON's `campaign_status` string still ends at "READINESS ITEM 6"; the authoritative latest trigger_check records READINESS ITEM 7 complete. The gate does not bind that string; use the trigger.

### BOTTLENECK REMOVAL — WHAT THE NEXT SESSION MUST DO
**DO NOT** re-probe dead discovery endpoints.
**DO NOT** re-score consumed windows (2024-01/02 are train-infeasible traps; the disjoint 30-day frontier is empty).
**DO NOT** create a fake EXECUTE session before 2027-01-08. The driver `--preflight` will refuse with `EXECUTE_READY=false` (frontier incomplete, funding-monthly split false, premium n_cells_checked < 425).
**DO NOT** write root-level `research_state/*.md|*.json` — cap is 499/500 (1 slot left). All artifacts MUST go under `session_<UTC>/`.
**DO NOT** re-freeze look-3 or hand-copy the eight stage scripts/frozen sidecar.
**DO NOT** leave a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL observed pre-refresh).

**Real bottleneck (not removable before 2027-01-08):** data maturity — Dec-2026 is unpublished, fundingRate-2026-12 is missing, and 168h targets are unmatured. A truncated December evaluation is forbidden by RESEARCH_PROMPT §17. The gate's PREP phase is the correct pre-expiry state; it is not a defect. **§2C items 1-9 are all complete** (look-3 freeze; complete-panel staged-recompute execution; EXECUTE-adapted audit rehearsal; backfill corruption/resume; look-3 staging dress rehearsal; EXECUTE date gate; funding-monthly landing; look-3 staging date gate; repair-flagged → EXECUTE_READY — mapped to PREP advances 9-19). Readiness items 1-7 are complete (advance-24). The evidence_audit JSON's `gate_binder` string still contains the prepare helper's boilerplate "Remaining section-2C backlog: the next item in AGENT_HANDOFF.md section 2C..." — that string is not a live item and does not bind any check. **No legitimate PREP advance is owed unless new data arrives or a new source-backed tested deliverable beyond the baseline is produced; never redo a baseline-frozen check and never invent a §2C item without a new source-backed check.** The previous refresh-loop trap (handoff missing the expiry marker → gate forced EXECUTE → only verify-and-stop passed) is removed by the `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` marker and the exact handoff markers below.

**Next focus campaign (so heavy work cannot be avoided):** after 2027-01-08, the only admissible heavy work is EXECUTE look 2 in ONE fresh session. The gate binder is `required: true` and binds the full artifact set; a session that does not produce it FAILS the handoff gate and cannot claim progress. Then look 3 is bound by the frozen sidecar on/after 2027-02-08. There is no legitimate "explore/verify-and-stop" substitute.

### 2C BACKLOG STATUS — COMPLETE, DO NOT REDO / DO NOT INVENT
The handoff helper's audit template appends a generic "Remaining section-2C backlog..." string; ignore it as a live item. The actual §2C items 1-9 all landed in PREP advances 9-19 and are source-backed new checks (not baseline-frozen redos):

| §2C item | Check(s) | Landed in |
|----------|----------|----------|
| 1. Look-3 prereg freeze | `look3_scaffold_prereg_frozen_pre_outcomes` | PREP-advance-9 |
| 2. Complete-panel staged-recompute execution | `cli_staged_recompute_runs_all_checks_match_complete_panel` | PREP-advance-11 |
| 3. EXECUTE-adapted evidence-audit rehearsal | `execute_adapted_audit_rehearsal_all_checks_match` | PREP-advance-12 |
| 4. Backfill corruption/resume rehearsal | `backfill_corrupt_zip_quarantines_and_resume_idempotent` | PREP-advance-13 |
| 5. Look-3 staging dress rehearsal | `look3_staging_placeholders_fail_closed` | PREP-advance-18 |
| 6. EXECUTE date gate | `--preflight` refuses before 2027-01-08, passes at it | PREP-advance-16 |
| 7. Funding-monthly landing flips readiness | `cli_frontier_funding_monthly_landing_flips_readiness` | PREP-advance-17 |
| 8. Look-3 staging date/sidecar boundary | `look3_staging_refuses_before_20270208_boundary` | PREP-advance-18 |
| 9. Repair-flagged → EXECUTE_READY | `cli_repair_flagged_restores_execute_ready` | PREP-advance-19 |

Readiness items 1-7 (hardening) are complete through PREP-advance-24; item 7 = key/schema robustness (5 new checks). The advance-8 staging/CLI rehearsals are baseline-frozen and must not be redone. If a future handoff defines a new §2C item, it must be a new source-backed check absent from both gate baseline frozensets — never a redo and never a fabricated JSON flag.

### MECHANISED EXECUTE SESSION TEMPLATE (run on/after 2027-01-08)
```bash
# 1. Create the EXECUTE session (copies PREP template, rewires --downloads route + --deliverable-check §2C, self-tests 16/16)
python3 scripts/prepare_volfwd_session.py --phase execute --campaign FCLR-VOL-FWD-02-20261212T091813Z

# 2. Install deps on fresh runner (driver preflight enforces)
pip install -r requirements.txt  # numpy 2.5.5, pandas 3.1.2, scipy 1.18.1 verified 2026-12-13

# 3. Run the EXECUTE driver (--preflight refuses until deps present AND frontier panel_and_funding_complete=true)
python3 research_state/session_<NEW_UTC>/fclr_volfwd_execute_driver_<NEW_UTC>.py --preflight
# → if PASS: runs full EXECUTE (build prereg from frozen chain, score Dec-2026 block, emit eval JSON)
```
Order inside EXECUTE: deps preflight → backfill remainder → frontier daily+funding complete → premium 0-flagged/425 (--repair-flagged if flagged, then re-check) → driver --build-prereg EXECUTE → stage eval → run eval → driver recompute_pins → stage+run recompute all_checks_match=true → audit+trigger+frontier+handoff. Refusals are the point; do not bypass them.

### VERIFICATION CHECKLIST FOR NEXT SESSION (FAIL-CLOSED)
Before declaring progress, the next session MUST produce under its `session_<UTC>/`:
- [ ] `fclr_volfwd_backfill_<UTC>.py` + `fclr_volfwd_backfill_manifest_<UTC>.json/.md`
- [ ] `fclr_volfwd_frontier_recompute_<UTC>.py/.json/.md`
- [ ] `fclr_volfwd_prereg_<UTC>.json/.md` (frozen from advance-24 chain, sha256 6bcee280...)
- [ ] `fclr_volfwd_premium_check_<UTC>.py/.json/.md` (425 expected, 0 flagged; PREP may show 314 checked / 111 unpublished — EXECUTE must reach 425 after backfill)
- [ ] `fclr_volfwd_execute_driver_<UTC>.py` (self-test must match the current 54/54 driver check JSON incl. CLI pass-path + staging rehearsal)
- [ ] `fclr_volfwd_execute_driver_check_<UTC>.json/.md` (`all_checks_match=true`)
- [ ] `fclr_volfwd_staging_check_<UTC>.py/.json/.md` (12/12 incl. 3 CLI in-place checks)
- [ ] `fclr_volfwd_evidence_audit_<UTC>.py/.json/.md` (`all_checks_match=true` incl. driver_hardening_checks_present_and_true with items 3-4, prereg chain incl. prior_prep_advance_2..23 keys and current sha 6bcee280)
- [ ] `evidence_audit_<UTC>.json` + `trigger_check_<UTC>.json` (trigger: `FORWARD_LOOK2_EXECUTE_COMPLETE_EVIDENCE_AUDIT_PASS_20270108`)

**Gate enforcement:** `scripts/check_handoff_heavywork_gate.py` vol_fwd binder (currently `phase: "PREP"`, `grandfather_expired: false`; EXECUTE-only eval/recompute artifacts are not yet required). `scripts/next_campaign_status.py` `vol_fwd_campaign_status` (phase=PREP_COMPLETE_EXECUTE_PENDING). **Actual time gate opens 2027-01-08** — driver `--preflight` enforces `frontier panel_and_funding_complete=true` (requires Dec-2026 data).

**Handoff refresh contract (prevents the refresh-loop trap):** every root `AGENT_HANDOFF.md` MUST contain the exact substrings `INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION` and `AGENT HANDOFF`, plus `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z`. Missing any of these makes the gate fail with `HANDOFF_MARKERS_MISSING` or force the binder into EXECUTE (missing marker = expired = fail closed). A handoff refresh with a post-2027-01-08 session and no new heavy work must instead be a real PREP-advance session or must not be created.

### IF TIME GATE NOT YET OPEN (PRE-2027-01-08)
**DO NOT** create a fake EXECUTE session. The driver `--preflight` will refuse with `EXECUTE_READY=false`. Only valid pre-gate work is a zero-download PREP session via `prepare_volfwd_session.py --phase prep` (lands exactly ONE named §2C deliverable per session, tested in `tests/test_prepare_volfwd_session.py`) — but PREP is complete through advance-24 and readiness items 1-7 are complete, so no further PREP session is owed unless new data arrives or a new source-backed tested deliverable is produced. If new Dec-2026 data lands before 2027-01-08, a PREP advance may re-run backfill/frontier/premium/prereg/audit/trigger in one fresh session with a new tested deliverable if the anti-churn rule requires one; EXECUTE still waits for 2027-01-08.

### REPOSITORY-NAME PRIORITY: NO OTHER WORK EXISTS
Both halves are structurally exhausted per `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01` (§16: 8+ distinct confirmatory routes × 2 independent source families = structural exhaustion). FCLR-VOL-FWD is the **sole remaining** campaign touching the repo name's first half on admissible free data (Binance Vision unauthenticated). The second half (liquidation risk) has no remaining admissible source — `FCLR-LIQ-CONTAGION-001` closed it. The locally cached 3-block frontier is exhausted (2024-01/02 are train-infeasible traps); the rank-0 campaign is a different estimand (sequential forward accrual) and MUST be executed before the program is closed. Do NOT declare exhaustion.

### TIMESTAMP
**Handoff created:** 2026-12-17T11:18:55Z (single durable handoff; supersedes 2026-12-16T11:49:30Z and all archive entries)
**Next valid EXECUTE window:** on/after 2027-01-08T00:00:00Z
**Look-3 EXECUTE window:** on/after 2027-02-08T00:00:00Z (bound by frozen sidecar sha256 e7859748...)
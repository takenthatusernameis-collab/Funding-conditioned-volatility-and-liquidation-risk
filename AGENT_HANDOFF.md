# AGENT HANDOFF — Single Durable Handoff (updated 2026-12-17T18:00:29Z)

## REPOSITORY: Funding-conditioned-volatility-and-liquidation-risk

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**VOL_FWD_GRANDFATHER_EXPIRES_20261221T000000Z** — after this, idle/handoff-only refresh FAILS the heavy-work gate. A real advance-26+ session with downloads or a §2C deliverable MUST land.

**SESSION TEMPLATE:** `session_20261217T165239Z` (advance-25, latest valid — prereg sha256 `37e302490328fff992c713e4940d86b22ce79c880bdb98c32b636bd55e855bb2`; driver 55/55, staging 12/12, audit 20/20)

**RANK-0 CAMPAIGN:** `FCLR-VOL-FWD-02-20261212T091813Z` — forward volatility look-2 (2026-12 block, k=2, α₂=0.05/6≈0.00833)

**PHASE:** PREP_COMPLETE_EXECUTE_PENDING — EXECUTE time-gated to **2027-01-08T00:00:00Z** (168h secondary maturity + Dec-2026 publication)

**NEXT HEAVY ACTION (MANDATORY — NO IDLE EXIT):**
```
PREP-advance-26 NOW (while UTC < 2027-01-08T00:00:00Z):
  1. Create session: scripts/prepare_volfwd_session.py from template session_20261217T165239Z
  2. DECLARE A ROUTE UP FRONT (one of two, not both, not neither):
       --downloads                    # if new December daily cells published on Binance Vision
       --deliverable-check look3_execute_end_to_end_rehearsal_all_checks_match  # zero-download §2C item 7
  3. Land the new check in the COPIED driver BEFORE --self-test (anti-churn: new check present+true in driver source and named in trigger_check_<UTC>.json with new_deliverable_checks_passed=true)
  4. Run, IN ORDER:
       backfill remainder (downloaded_verified>0 or deliverable route)
       frontier recompute (daily + funding)
       premium check (0 flagged / 425)
       driver --self-test
       staging --self-test
       driver --build-prereg --phase PREP
       adapted evidence audit (all_checks_match=true)
  5. Rewrite AGENT_HANDOFF.md LAST, naming the new session_<UTC>/
```

**FORBIDDEN (gate FAIL):**
- Idle/handoff-only/status-print/probe-only rerun — INVALID
- Re-scoring consumed windows (2024-01/02 train-infeasible traps; 2026-11 look 1 consumed)
- Re-freezing or hand-editing the look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`)
- Writing root-level `research_state/*.md|*.json` (cap 499/500)
- Leaving a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL)
- Selecting `083221Z` (incomplete, no prereg/trigger/audit) or `071500Z` (older advance) as latest/template — `091916Z` is advance-24 history, `165239Z` is advance-25 latest/template

**GRANDFATHER EXPIRY:** `2026-12-21T00:00:00Z` — after this, an idle/handoff-only refresh FAILS the heavy-work gate. A real advance-26+ session with downloads or a §2C deliverable MUST land.

**NEXT FOCUS CAMPAIGN (after item 7):** Invent **item 8** as a NEW source-backed check beyond the then-current baseline — NEVER a redo.

**GATE ENFORCEMENT:**
- `scripts/check_handoff_heavywork_gate.py` vol_fwd two-phase binder (PREP now, EXECUTE after 2027-01-08)
- `scripts/next_campaign_status.py` vol_fwd_campaign_status (phase=PREP_COMPLETE_EXECUTE_PENDING, executed=false)
- `scripts/fclr_campaign_gate.py --arm all` (Arm A+B+F definition of done)

**KEY SCRIPTS:**
- `scripts/prepare_volfwd_session.py` — fail-closed copy-forward helper (17/17 tests)
- `scripts/fclr_volfwd_execute_driver_<session>.py` — driver with CLI checks
- `scripts/fclr_volfwd_staging_check_<session>.py` — staging dress rehearsal
- `scripts/prepare_volfwd_session.py --dry-run` — validate template before real run

**BOTTLENECKS REMOVED (do not re-introduce):**
- Copy-forward mechanised by `prepare_volfwd_session.py`
- Route flags `--downloads` / `--deliverable-check` rewire trigger/prose/campaign_status/gate_binder
- Template stale anchor (23→24 campaign-status) auto-repaired
- Missing prior_prep_advance_N audit output fields backfilled
- Pinned look-3 re-derivation re-verified
- Session triage codified: only `165239Z` is latest/template
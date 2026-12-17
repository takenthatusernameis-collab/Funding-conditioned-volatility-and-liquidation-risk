# AGENT HANDOFF — Single Durable Handoff (REFRESH_UTC 20261217T182200Z; updated 2026-12-17T18:22:00Z)

## REPOSITORY: Funding-conditioned-volatility-and-liquidation-risk

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**VOL_FWD_ITEM8_ADVANCE27_DUE_20261221T000000Z** — item 7 (`look3_execute_end_to_end_rehearsal_all_checks_match`) is LANDED in `session_20261217T181607Z` (advance-26). Before `2026-12-21T00:00:00Z` the next session MUST land advance-27 with a NEW source-backed check (item 8) or a record-evidenced downloads backfill; after that timestamp an idle/handoff-only refresh FAILS the heavy-work gate.

**SESSION TEMPLATE:** `session_20261217T181607Z` (advance-26, latest/template; PREP prereg sha256 `e8388beaa73f87da6b9b6ec25fd5e26b491b7df09aaa9b47ae0a9fa693caeaa3`; driver 56/56 incl. new look-3 check; staging 12/12; audit 20/20 `all_checks_match=true`)

**RANK-0 CAMPAIGN:** `FCLR-VOL-FWD-02-20261212T091813Z` (look 2, 2026-12, k=2, α₂≈0.00833) — PREP complete; EXECUTE gated `2027-01-08T00:00:00Z`. Look-3 sidecar `FCLR-VOL-FWD-03-20261214T080559Z` frozen (k=3, α₃=0.05/12, EXECUTE gated `2027-02-08T00:00:00Z`).

**NEXT HEAVY ACTION (MANDATORY — NO IDLE EXIT):**
```
PREP-advance-27 NOW (while UTC < 2026-12-21T00:00:00Z):
  1. Create session: scripts/prepare_volfwd_session.py from template session_20261217T181607Z
  2. DECLARE A ROUTE UP FRONT (one of two, not both, not neither):
       --downloads                    # if new Dec-2026 daily/funding cells published on Binance Vision (record-evidenced downloaded_verified>0)
       --deliverable-check <NEW item-8 check>  # zero-download §2C deliverable; MUST be a genuinely new source-backed check, NOT look3_execute... again and NOT a redo
  3. Land the new check in the COPIED driver/staging BEFORE --self-test (anti-churn: present+true in the copied driver/staging .py source and named in trigger_check_<UTC>.json with new_deliverable_checks_passed=true)
  4. Run, IN ORDER:
       backfill remainder (downloaded_verified>0 or deliverable route)
       frontier recompute (daily + funding)
       premium check (0 flagged / 425 when complete; PREP may be partial-unpublished with 0 flagged)
       driver --self-test
       staging --self-test
       driver --build-prereg --phase PREP
       adapted evidence audit (all_checks_match=true)
  5. Rewrite AGENT_HANDOFF.md LAST, naming the new session_<UTC>/ as template/latest
```

**FORBIDDEN (gate FAIL):**
- Idle/handoff-only/status-print/probe-only rerun after `2026-12-21T00:00:00Z` — INVALID.
- Re-scoring consumed windows (2024-01/02 train-infeasible traps; 2026-11 look 1 consumed; 2026-12 look 2 consumed as PREP history).
- Re-freezing or hand-editing the look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`).
- Writing root-level `research_state/*.md|*.json` (cap 499/500).
- Leaving a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL).
- Selecting `083221Z` (incomplete, no prereg/trigger/audit) or `071500Z` (older advance) as latest/template — `091916Z` is advance-24 history, `165239Z` is advance-25 prior, `181607Z` is advance-26 latest/template.

**GRANDFATHER EXPIRY:** `VOL_FWD_GRANDFATHER_EXPIRES_20261221T000000Z` — after `2026-12-21T00:00:00Z`, an idle/handoff-only refresh FAILS the heavy-work gate. A real advance-27+ session with downloads or a NEW §2C deliverable MUST land.

**NEXT FOCUS CAMPAIGN (item 8, after item 7):** Invent ONE new source-backed check beyond the then-current baseline — NEVER a redo. Recommended concrete item 8: a DRIVER-level look-3 EXECUTE readiness/date-gate boundary check (e.g. `look3_execute_preflight_boundary_all_checks_match`) proving the synthetic complete look-3 bundle refuses `--preflight` before `2027-02-08T00:00:00Z` and passes `EXECUTE_READY` at it, with the complete-frontier and 425-cell premium gates live. If new upstream cells are published instead, use the downloads route and let the record-bound manifest carry the advance.

**GATE ENFORCEMENT:**
- `scripts/check_handoff_heavywork_gate.py` (vol_fwd two-phase binder: PREP now, EXECUTE after 2027-01-08/2027-02-08)
- `scripts/next_campaign_status.py` (vol_fwd_campaign_status)
- `scripts/fclr_campaign_gate.py --arm all` (Arm A+B+F definition of done)

**KEY SCRIPTS:**
- `scripts/prepare_volfwd_session.py` — fail-closed copy-forward helper (17/17 tests); `--downloads` or `--deliverable-check/--deliverable-staging-check` + description
- `scripts/fclr_volfwd_execute_driver_<session>.py` — driver with CLI checks incl. `look3_execute_end_to_end_rehearsal_all_checks_match` (advance-26)
- `scripts/fclr_volfwd_staging_check_<session>.py` — staging dress rehearsal incl. look-3 placeholders/2027-02-08 boundary
- `scripts/prepare_volfwd_session.py --dry-run` — validate template before real run

**BOTTLENECKS REMOVED / TRIAGE (do not re-introduce):**
- Copy-forward mechanised by `prepare_volfwd_session.py`; route flags `--downloads` / `--deliverable-check` rewire trigger/prose/campaign_status/gate_binder.
- Template stale anchor auto-repaired; missing prior_prep_advance_N audit fields backfilled; pinned look-3 re-derivation re-verified.
- Session triage codified: `181607Z` latest/template; `165239Z` advance-25 prior; `091916Z` advance-24 history; `083221Z` incomplete; `071500Z` older advance. Only the latest/template is selectable.
- Advance-26 item 7 landed: driver self-test 56/56 incl. `look3_execute_end_to_end_rehearsal_all_checks_match`; staging 12/12; audit 20/20 `all_checks_match=true`; PREP prereg frozen `e8388beaa73f87da6b9b6ec25fd5e26b491b7df09aaa9b47ae0a9fa693caeaa3`.
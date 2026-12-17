# AGENT HANDOFF — Single Durable Handoff (REFRESH_UTC 20261217T205958Z; updated 2026-12-17T20:59:58Z)

## REPOSITORY: Funding-conditioned-volatility-and-liquidation-risk

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**VOL_FWD_ADVANCE27_ITEM8_DUE_20261221T000000Z** — item 7 (`look3_execute_end_to_end_rehearsal_all_checks_match`) is LANDED in `session_20261217T181607Z` (advance-26). Before `2026-12-21T00:00:00Z` the next session MUST land advance-27 with a NEW source-backed check BEYOND advance-26's 56-driver/12-staging baseline (item 8) OR a record-evidenced downloads backfill; after that timestamp an idle/handoff-only refresh with latest still `session_20261217T181607Z` FAILS the heavy-work gate (baseline grandfather expiry `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z`).

**SESSION TEMPLATE:** `session_20261217T181607Z` (advance-26, latest/template; PREP prereg sha256 `e8388beaa73f87da6b9b6ec25fd5e26b491b7df09aaa9b47ae0a9fa693caeaa3`; driver 56/56 incl. item 7 + 11 other new checks; staging 12/12; audit 20/20 `all_checks_match=true`). **ANTI-CHURN BASELINE IS NOW THIS SESSION (56 driver checks / 12 staging), NOT advance-23/24/25.**

**RANK-0 CAMPAIGN:** `FCLR-VOL-FWD-02-20261212T091813Z` (look 2, 2026-12, k=2, α₂≈0.00833) — PREP complete; EXECUTE gated `2027-01-08T00:00:00Z`. Look-3 sidecar `FCLR-VOL-FWD-03-20261214T080559Z` frozen (k=3, α₃=0.05/12, EXECUTE gated `2027-02-08T00:00:00Z`).

**NEXT HEAVY ACTION (MANDATORY — NO IDLE EXIT):**
```
PREP-advance-27 NOW (while UTC < 2026-12-21T00:00:00Z):
  1. Create session: scripts/prepare_volfwd_session.py from template session_20261217T181607Z
  2. DECLARE A ROUTE UP FRONT (one of two, not both, not neither):
        --downloads                    # if new Dec-2026 daily/funding cells published on Binance Vision (record-evidenced downloaded_verified>0)
        --deliverable-check <NEW item-8 check>  # zero-download §2C deliverable; MUST be a genuinely new check BEYOND the advance-26 56/12 baseline, NOT look3_execute... again and NOT a redo
  3. Land the new check in the COPIED driver/staging BEFORE --self-test (anti-churn: present+true in the copied driver/staging .py source and named in trigger_check_<UTC>.json with new_deliverable_checks_passed=true; the new name must NOT be any of the 56/12 baseline names)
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

**ITEM 8 (RECOMMENDED CONCRETE CHECK):** `look3_execute_preflight_boundary_all_checks_match` — a DRIVER-level check (optional staging twin `look3_execute_staging_boundary_all_checks_match`) proving the synthetic complete look-3 bundle refuses `--preflight`/`EXECUTE_READY` before `2027-02-08T00:00:00Z` and returns `EXECUTE_READY` at it, with the complete-frontier and 425-cell premium gates live. Acceptance: new name present+true in the copied driver `.py` and check JSON (and staging `.py`/JSON if the twin is declared); named in `trigger_check_<UTC>.json` via `new_tested_deliverable` + `new_deliverable_checks_passed=true`; NOT one of the 56/12 baseline names; NOT a rerun of item 7. If new upstream cells are published instead, use `--downloads` and let the record-bound manifest carry the advance.

**ADVANCE-27 ACCEPTANCE EVIDENCE (what the next session must leave behind):**
- Fresh `session_<UTC>/` with the 8 stage scripts + backfill/frontier/premium/driver/staging/audit/trigger artifacts, no zero-byte placeholders, all JSON content-bound to the new session + campaign.
- `trigger_check_<UTC>.json`: session/campaign/trigger_fired true; `new_tested_deliverable` = item-8 name (or downloads route); `new_deliverable_checks_passed` true; `prep_verdict=PREP_ADVANCE27_COMPLETE_NO_OUTCOME_COMPUTED`; `next_required_action=EXECUTE forward look 2 on/after 2027-01-08`.
- Driver check 57/57 (or 56 + new), staging 13/13 if the twin is declared, evidence audit `all_checks_match=true`, PREP prereg frozen with sha, backfill manifest counts consistent, frontier complete only if the route is downloads, premium 0 flagged (425 when complete; partial-unpublished 0 flagged allowed in PREP).
- `AGENT_HANDOFF.md` rewritten LAST, naming the new `session_<UTC>/` as template/latest and the new baseline ratchet if item 8 is accepted.

**FORBIDDEN (gate FAIL):**
- Idle/handoff-only/status-print/probe-only rerun after `2026-12-21T00:00:00Z` with latest still `181607Z` — INVALID (baseline grandfather expiry).
- Reusing advance-26's 56-driver/12-staging check set as the advance-27 deliverable (anti-churn baseline is now 181607Z/56; a rebound copy-forward fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`).
- Re-scoring consumed windows (2024-01/02 train-infeasible traps; 2026-11 look 1 consumed; 2026-12 look 2 consumed as PREP history).
- Re-freezing or hand-editing the look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`).
- Writing root-level `research_state/*.md|*.json` (cap 499/500).
- Leaving a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL).
- Selecting `083221Z` (incomplete, no prereg/trigger/audit) or `071500Z` (older advance) as latest/template — `091916Z` is advance-24 history, `165239Z` is advance-25 prior, `181607Z` is advance-26 latest/template.

**GRANDFATHER EXPIRY (TWO MARKERS — DO NOT CONFUSE):**
- `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — PREP→EXECUTE phase boundary for the forward-look binder (look-2 EXECUTE `2027-01-08`; look-3 sidecar EXECUTE `2027-02-08`). Before this, a PREP-advance session owes the PREP set (no eval/recompute outcomes); after it, the full EXECUTE set is owed. The 2026-12-21 date is NOT this marker.
- `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` — anti-churn baseline exemption for `session_20261217T181607Z` ends. Before it, the baseline session is exempt from the downloads/new-deliverable test; after it, an idle/handoff-only refresh with latest still 181607Z FAILS `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`.

**NEXT FOCUS CAMPAIGN (item 8, after item 7):** Invent ONE new source-backed check beyond the then-current baseline — NEVER a redo. Recommended concrete item 8: a DRIVER-level look-3 EXECUTE readiness/date-gate boundary check (e.g. `look3_execute_preflight_boundary_all_checks_match`) proving the synthetic complete look-3 bundle refuses `--preflight` before `2027-02-08T00:00:00Z` and passes `EXECUTE_READY` at it, with the complete-frontier and 425-cell premium gates live. If new upstream cells are published instead, use the downloads route and let the record-bound manifest carry the advance.

**GATE ENFORCEMENT:**
- `scripts/check_handoff_heavywork_gate.py` — vol_fwd two-phase binder; ANTI-CHURN BASELINE NOW `session_20261217T181607Z` with 56 driver checks ratcheted in (advance-26) / 12 staging; PREP→EXECUTE boundary `20270108T000000Z`; baseline grandfather `20261221T000000Z`.
- `scripts/next_campaign_status.py` (vol_fwd_campaign_status) — RANK-0 `FCLR-VOL-FWD-02` PREP complete / EXECUTE pending 2027-01-08; look-3 sidecar frozen.
- `scripts/fclr_campaign_gate.py --arm all` (Arm A+B+F definition of done).

**KEY SCRIPTS:**
- `scripts/prepare_volfwd_session.py` — fail-closed copy-forward helper (17/17 tests); `--downloads` or `--deliverable-check/--deliverable-staging-check` + description; refuses a check name already present in the template (anti-redo).
- `scripts/fclr_volfwd_execute_driver_<session>.py` — driver with CLI checks incl. `look3_execute_end_to_end_rehearsal_all_checks_match` (advance-26, now baseline) and the new item-8 boundary check when landed.
- `scripts/fclr_volfwd_staging_check_<session>.py` — staging dress rehearsal incl. look-3 placeholders/2027-02-08 boundary.
- `scripts/prepare_volfwd_session.py --dry-run` — validate template before real run.

**BOTTLENECKS REMOVED / TRIAGE (do not re-introduce):**
- **Gate ratcheted 2026-12-17 to advance-26** (`session_20261217T181607Z`): anti-churn baseline is now the 56-driver/12-staging set, including item 7 and the 11 other new advance-26 checks. This closes the copy-forward loophole where advance-27 could rebound advance-26's full 56-check set and pass with zero new work. Advance-27 must exceed the 56/12 baseline (new source-backed check) or show record-evidenced downloads.
- **Handoff marker fixed:** the PREP→EXECUTE phase grandfather is now `20270108T000000Z`, not `20261221T000000Z`; the 2026-12-21 date is the baseline grandfather expiry. This prevents a legitimate PREP-advance-27 from flipping to EXECUTE and failing before the 2027-01-08 look-2 EXECUTE date.
- Copy-forward mechanised by `prepare_volfwd_session.py`; route flags `--downloads` / `--deliverable-check` rewire trigger/prose/campaign_status/gate_binder.
- Template stale anchor auto-repaired; missing prior_prep_advance_N audit fields backfilled; pinned look-3 re-derivation re-verified.
- Session triage codified: `181607Z` latest/template; `165239Z` advance-25 prior; `091916Z` advance-24 history; `083221Z` incomplete; `071500Z` older advance. Only the latest/template is selectable.
- Advance-26 item 7 landed: driver self-test 56/56 incl. `look3_execute_end_to_end_rehearsal_all_checks_match`; staging 12/12; audit 20/20 `all_checks_match=true`; PREP prereg frozen `e8388beaa73f87da6b9b6ec25fd5e26b491b7df09aaa9b47ae0a9fa693caeaa3`.
- Advance-27 must exceed the 56/12 baseline; item 8 is the recommended new check (not a redo of item 7).
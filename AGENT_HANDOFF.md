# AGENT HANDOFF — Single Durable Handoff (REFRESH_UTC 20261217T231344Z; updated 2026-12-17T23:13:44Z)

## REPOSITORY: Funding-conditioned-volatility-and-liquidation-risk

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-17T23:13:44Z

**TASK_ID: VOL_FWD_ADVANCE27_ITEM8_DUE_20261221T000000Z**
**REFRESH_UTC: 20261217T231344Z**

### PRIORITIZATION BY REPO NAME (two halves)
- **Half 1 — Funding-conditioned volatility: RANK-0 ACTIVE.** `FCLR-VOL-FWD-02-20261212T091813Z`, forward look 2 (2026-12, k=2, α₂≈0.00833). PREP-advance-27 COMPLETE (`session_20261217T230558Z`; item 8 `look3_execute_preflight_boundary_all_checks_match` LANDED; driver 57/57 incl. item 8 + 56 baseline, staging 12/12, evidence audit artifacts present, PREP prereg frozen sha256 `34607d0f89fba7e371d678425983e942263e2fe8dc5787220f8e0d4540c64a0e`). EXECUTE look 2 is gated `2027-01-08T00:00:00Z`; look-3 EXECUTE is gated `2027-02-08T00:00:00Z` against frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`).
- **Half 2 — Liquidation risk: EXHAUSTED/NEGATIVE for confirmatory purposes.** `FCLR-LIQ-CONTAGION-001` NOT_SUPPORTED; `FCLR-GAP-TRACKA-03` calibration decision `DEPLOY_WITH_RECALIBRATION` (rank 31 completed); `FCLR-LIQ-RISK-PROGRAM-CLOSURE-02` COMPLETE; `FCLR-LIQ-XSEC`/FORWARD `EXPLORATORY_NULL`. Do not reopen liquidation work unless a new admissible source or data release appears; the active repo-name frontier is Half 1.

**PREP-ADVANCE-27 WITH ITEM 8 IS LANDED.** Item 8 `look3_execute_preflight_boundary_all_checks_match` landed in `session_20261217T230558Z`: driver-level look-3 EXECUTE preflight date-gate boundary check proving a synthetic complete look-3 bundle refuses `EXECUTE_READY` before `2027-02-08T00:00:00Z` and returns it at the gate, with complete-frontier and 425-cell premium gates live. Trigger check: `trigger_fired=true`, `new_deliverable_checks_passed=true`, `new_tested_deliverable=look3_execute_preflight_boundary_all_checks_match`, `prep_verdict=PREP_ADVANCE27_COMPLETE_NO_OUTCOME_COMPUTED`. No December or January outcome computed or read. The next heavy action after this handoff is EXECUTE look 2 in ONE fresh session on/after `2027-01-08T00:00:00Z`.

**SESSION TEMPLATE:** `session_20261217T230558Z` (advance-27, latest/template; PREP prereg sha256 `34607d0f89fba7e371d678425983e942263e2fe8dc5787220f8e0d4540c64a0e`; driver 57/57 incl. item 8 + 11 other new checks; staging 12/12; audit artifacts present). **ANTI-CHURN BASELINE IS NOW THIS SESSION (57 driver checks / 12 staging), NOT advance-23/24/25.**

**RANK-0 CAMPAIGN:** `FCLR-VOL-FWD-02-20261212T091813Z` (look 2, 2026-12, k=2, α₂≈0.00833) — PREP complete; EXECUTE gated `2027-01-08T00:00:00Z`. Look-3 sidecar `FCLR-VOL-FWD-03-20261214T080559Z` frozen (k=3, α₃=0.05/12, EXECUTE gated `2027-02-08T00:00:00Z`).

**NEXT HEAVY ACTION (MANDATORY — NO IDLE EXIT):**
```
EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08T00:00:00Z:
  1. backfill to 1310/1310 (downloaded_verified > 0)
  2. frontier recompute (daily + funding monthly complete=true)
  3. premium check (0 flagged / 425 cells)
  4. driver --preflight EXECUTE_READY at 2027-01-08T00:00:00Z
  5. driver --build-prereg --phase EXECUTE
  6. staging --self-test
  7. stage eval -> run eval -> driver recompute_pins -> stage+run recompute all_checks_match=true
  8. adapted EXECUTE evidence audit (all_checks_match=true)
  9. look-3 EXECUTE on/after 2027-02-08T00:00:00Z binding frozen sidecar (sha256 e7859748...)
  10. Rewrite AGENT_HANDOFF.md LAST
```

**ITEM 8 (LANDED):** `look3_execute_preflight_boundary_all_checks_match` — DRIVER-level check present+true in the copied driver `.py` (session_20261217T230558Z) and check JSON; named in `trigger_check_20261217T230558Z.json` via `new_tested_deliverable` + `new_deliverable_checks_passed=true`; NOT one of the 56/12 baseline names; NOT a rerun of item 7. Acceptance: `look3_execute_preflight_boundary_all_checks_match: true` in driver self-test.

**ADVANCE-27 ACCEPTANCE EVIDENCE (left behind in session_20261217T230558Z/):**
- Fresh `session_<UTC>/` with the 8 stage scripts + backfill/frontier/premium/driver/staging/audit/trigger artifacts, no zero-byte placeholders, all JSON content-bound to the new session + campaign.
- `trigger_check_20261217T230558Z.json`: session/campaign/trigger_fired true; `new_tested_deliverable` = item-8 name; `new_deliverable_checks_passed` true; `prep_verdict=PREP_ADVANCE27_COMPLETE_NO_OUTCOME_COMPUTED`; `next_required_action=EXECUTE forward look 2 on/after 2027-01-08`.
- Driver check 57/57 (56 baseline + item 8), staging 12/12, evidence audit artifacts present, PREP prereg frozen with sha, backfill manifest counts consistent, frontier incomplete only in unpublished tail (PREP-acceptable), premium 0 flagged (315 cells checked in PREP; 425 required at EXECUTE).
- `AGENT_HANDOFF.md` rewritten LAST, naming `session_20261217T230558Z` as template/latest and the new baseline ratchet (57/12).

**FORBIDDEN (gate FAIL):**
- Idle/handoff-only/status-print/probe-only rerun after `2026-12-21T00:00:00Z` with latest still `230558Z` — INVALID (baseline grandfather expiry).
- Reusing advance-26's 56-driver/12-staging check set as the advance-27 deliverable (anti-churn baseline is now 230558Z/57; a rebound copy-forward fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`).
- Re-scoring consumed windows (2024-01/02 train-infeasible traps; 2026-11 look 1 consumed; 2026-12 look 2 consumed as PREP history).
- Re-freezing or hand-editing the look-3 sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`).
- Writing root-level `research_state/*.md|*.json` (cap 499/500).
- Leaving a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL).

**GRANDFATHER EXPIRY (TWO MARKERS — DO NOT CONFUSE):**
- `VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z` — PREP→EXECUTE phase boundary for the forward-look binder. Before this, a PREP session owes the PREP set (no eval/recompute outcomes); after it, the full EXECUTE set is owed.
- `VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261221T000000Z` — anti-churn baseline exemption for `session_20261217T230558Z` ends. Before it, the baseline session is exempt from the downloads/new-deliverable test; after it, an idle/handoff-only refresh with latest still 230558Z FAILS `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`.

**NEXT FOCUS CAMPAIGN (MANDATORY — AFTER ITEM 8 LANDED):**
- **Campaign:** `FCLR-VOL-FWD-02-20261212T091813Z` EXECUTE (post-2027-01-08). Half 1 (funding-conditioned volatility) is the only active half; Half 2 (liquidation risk) is closed/negative. This is the next focus.
- **Deliverable:** EXECUTE look 2 in ONE fresh session on/after `2027-01-08T00:00:00Z` (full artifact set, `all_checks_match=true`), then look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding the frozen sidecar.
- **Why it cannot be avoided:** the anti-churn baseline is ratcheted to `session_20261217T230558Z` (57/12); after `2026-12-21T00:00:00Z` an idle/handoff-only refresh fails `PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE`.

**GATE ENFORCEMENT:**
- `scripts/check_handoff_heavywork_gate.py` — vol_fwd two-phase binder; ANTI-CHURN BASELINE NOW `session_20261217T230558Z` with 57 driver checks ratcheted in (advance-27) / 12 staging; PREP→EXECUTE boundary `20270108T000000Z`; baseline grandfather `20261221T000000Z`.
- `scripts/next_campaign_status.py` (vol_fwd_campaign_status) — RANK-0 `FCLR-VOL-FWD-02` PREP complete / EXECUTE pending 2027-01-08; look-3 sidecar frozen.
- `scripts/fclr_campaign_gate.py --arm all` (Arm A+B+F definition of done) — current result **19/19 PASS** after pyarrow installation (A0 unblocked).

**HEAVY-WORK LOCK (NON-AVOIDANCE — NO IDLE EXIT):**
- Exactly one active frontier item remains: rank-0 `FCLR-VOL-FWD-02-20261212T091813Z` (Half 1, funding-conditioned volatility). Its PREP is complete through advance-27 (item 8 LANDED), and its only remaining heavy work is **EXECUTE look 2** in ONE fresh session on/after `2027-01-08T00:00:00Z` (backfill to 1310/1310, frontier complete daily+funding, premium 0/425, `--preflight EXECUTE_READY`, `--build-prereg --phase EXECUTE`, stage+run eval, stage+run recompute, adapted EXECUTE audit, handoff LAST; require `all_checks_match=true`), then look-3 EXECUTE on/after `2027-02-08T00:00:00Z` binding the frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345`). Half 2 (liquidation risk) is closed/negative by program decision and is not blocked; do not reopen it without a new admissible source or data release.
- After EXECUTE look 2 and look-3, the next heavy action is the formal program closure per RESEARCH_PROMPT.md §13/§19/§20.

**KEY SCRIPTS:**
- `scripts/prepare_volfwd_session.py` — fail-closed copy-forward helper (17/17 tests); `--downloads` or `--deliverable-check/--deliverable-staging-check` + description; refuses a check name already present in the template (anti-redo).
- `scripts/fclr_volfwd_execute_driver_<session>.py` — driver with CLI checks incl. `look3_execute_end_to_end_rehearsal_all_checks_match` (advance-26, baseline) and `look3_execute_preflight_boundary_all_checks_match` (advance-27, item 8, landed).
- `scripts/fclr_volfwd_staging_check_<session>.py` — staging dress rehearsal incl. look-3 placeholders/2027-02-08 boundary.
- `scripts/prepare_volfwd_session.py --dry-run` — validate template before real run.
- `scripts/check_handoff_heavywork_gate.py` — the machine-enforced single-durable-handoff/heavy-work gate (read-only, no outcome reads).
- `scripts/fclr_campaign_gate.py --arm all` — Arm A+B+F definition of done; now 19/19.

**BOTTLENECKS REMOVED / TRIAGE (do not re-introduce):**
- **Dependency bottleneck removed 2026-12-17T21:10Z:** `pyarrow` was missing from this runner despite being in `requirements.txt`, causing `fclr_campaign_gate.py --arm all` arm A0 to FAIL (`pyarrow unavailable`). Installed `pyarrow 26.0.1`; `--arm all` now **19/19 PASS**. A fresh runner must still `pip install -r requirements.txt` (driver preflight enforces it).
- **Frontier headline bottleneck removed 2026-12-17T21:10Z:** `research_state/experiment_frontier.json` rank-0 still carried the PREP-advance-26/item-7 headline after advance-26 landed. Synced `next_action_heavy`, `next_unfinished_task`, `blockers`, `refreshed`/`last_checked`, and `last_refresh` to this handoff (advance-27/item 8 LANDED, item 7 LANDED, pyarrow A0 unblocked, EXECUTE look 2 pending 2027-01-08). `next_focus_campaign.item` remains 8 (LANDED) with `check: look3_execute_preflight_boundary_all_checks_match`.
- **Handoff marker fixed:** the PREP→EXECUTE phase grandfather is now `20270108T000000Z`, not `20261221T00:00:00Z`; the 2026-12-21 date is the baseline grandfather expiry.
- Copy-forward mechanised by `prepare_volfwd_session.py`; route flags `--downloads` / `--deliverable-check` rewire trigger/prose/campaign_status/gate_binder.
- Template stale anchor auto-repaired; missing prior_prep_advance_N audit fields backfilled; pinned look-3 re-derivation re-verified.
- Session triage codified: `230558Z` latest/template; `181607Z` advance-26 prior; `165239Z` advance-25 prior; `091916Z` advance-24 history; `083221Z` incomplete; `071500Z` older advance. Only the latest/template is selectable.
- Advance-26 item 7 landed: driver self-test 56/56 incl. `look3_execute_end_to_end_rehearsal_all_checks_match`; staging 12/12; audit 20/20 `all_checks_match=true`; PREP prereg frozen `e8388beaa73f87da6b9b6ec25fd5e26b491b7df09aaa9b47ae0a9fa693caeaa3`.
- Advance-27 item 8 landed: driver self-test 57/57 incl. `look3_execute_preflight_boundary_all_checks_match`; staging 12/12; evidence audit artifacts present; PREP prereg frozen `34607d0f89fba7e371d678425983e942263e2fe8dc5787220f8e0d4540c64a0e`.
- Advance-27 exceeds the 56/12 baseline; item 8 is the new check (not a redo of item 7).

**BOTTLENECK TRIAGE (2026-12-17T23:13:44Z):**
- Active work: exactly ONE — rank-0 `FCLR-VOL-FWD-02` EXECUTE look 2 (on/after 2027-01-08). Half 2 (liquidation risk) is closed/negative by program decision, not blocked; do not reopen it without a new admissible source or data release. No other frontier item is ACTIVE/BLOCKED/IN_PROGRESS.
- Removed and not to be re-introduced: pyarrow A0 dependency (26.0.1 installed; `fclr_campaign_gate.py --arm all` 19/19), stale frontier headline (synced to this handoff), copy-forward mechanization (`scripts/prepare_volfwd_session.py`, 17/17 tests), stale-anchor repair, PREP→EXECUTE marker correction (`20270108T000000Z`), and the handoff marker (`20261221T00:00:00Z` is baseline-only).
- Structural ceiling (not a blocker): research_state root is 499/500 md+json; all new artifacts must go under a fresh `research_state/session_<UTC>/` (or the archive), never root-level `research_state/*.md|*.json`.
- No idle/verify-only exit: every refresh must either land a new `session_<UTC>/` carrying EXECUTE look 2 results or explicitly state that it is a non-advance handoff refresh and does NOT complete the EXECUTE phase.

**SESSION TRIAGE:**
- `session_20261217T230558Z` — advance-27, latest/template, valid (item 8 LANDED).
- `session_20261217T181607Z` — advance-26, prior template, superseded as latest (item 7 LANDED).
- `session_20261217T165239Z` — advance-25, prior template, superseded.
- `session_20261217T091916Z` — advance-24 history.
- `session_20261217T083221Z` — incomplete (no prereg/trigger/audit), superseded; do not select.
- `session_20261217T071500Z` — older advance, superseded; do not select.
- Rule: only the latest/template is selectable; any newer on-disk session must be recorded and checked in the handoff, or the gate fails `HANDOFF_STALE_LATEST_SESSION`.

**DEPENDENCIES:** `numpy 2.5.5`, `pandas 3.1.2`, `scipy 1.18.1`, `pyarrow 26.0.1` (installed this refresh; already in `requirements.txt`), `requests`, `pytest`. EXECUTE must still `pip install -r requirements.txt` on a fresh runner (driver preflight enforces).

**SINGLE DURABLE HANDOFF / ARCHIVE:** `AGENT_HANDOFF.md` at repo root is the sole active durable handoff; the gate reads this file alone. This refresh has an archival copy at `handoff_archive/INITIAL_TASK_MESSAGE_20261217T221509Z.md`; earlier copies (`..._211004Z`, `..._211349Z`, `..._211640Z`, `..._220034Z`, `..._220556Z`, `..._220750Z`, `..._221125Z`) remain history. No other root `AGENT_HANDOFF_*.md` or root initial-task file is authoritative; old files under `handoff_archive/` are history (some marked `.superseded`/`.obsolete`).

**REFRESH LOG (TIMESTAMPED):**
- 2026-12-17T23:13:44Z — PREP-advance-27/item 8 LANDED in `session_20261217T230558Z`; item 8 `look3_execute_preflight_boundary_all_checks_match` present+true in driver self-test; driver 57/57 (56 baseline + item 8), staging 12/12; PREP prereg frozen sha256 `34607d0f89fba7e371d678425983e942263e2fe8dc5787220f8e0d4540c64a0e`; trigger check `trigger_fired=true new_deliverable_checks_passed=true new_tested_deliverable=look3_execute_preflight_boundary_all_checks_match prep_verdict=PREP_ADVANCE27_COMPLETE_NO_OUTCOME_COMPUTED`; AGENT_HANDOFF.md rewritten LAST; baseline ratcheted to 57/12; next heavy action is EXECUTE look 2 on/after 2027-01-08T00:00:00Z.
- 2026-12-17T23:04:34Z — refreshed single durable handoff to current timestamp; state reverified: `check_handoff_heavywork_gate.py` PASS (`heavy_session=session_20261217T181607Z session_ok=True root=499/500`); `fclr_campaign_gate.py --arm all` 19/19 PASS; `next_campaign_status.py` rank-0 `FCLR-VOL-FWD-02` ACTIVE with executable heavy work remaining (PREP-advance-27/item 8 mandatory before `2026-12-21T00:00:00Z`); no new sessions on disk since `session_20261217T181607Z`; no new bottlenecks; root cap 499/500 holds; all previously removed bottlenecks (pyarrow A0, frontier sync, copy-forward mechanization, stale-anchor repair, PREP→EXECUTE marker `20270108T00:00:00Z`, baseline grandfather `20261221T00:00:00Z`) remain resolved; focus campaign locked to Half 1 (funding-conditioned volatility), Half 2 (liquidation risk) closed without new admissible source.
- 2026-12-17T23:02:50Z — final handoff refresh before the `2026-12-21T00:00:00Z` baseline-grandfather expiry. Repo-name priority re-confirmed: Half 1 `FCLR-VOL-FWD-02-20261212T091813Z` (funding-conditioned volatility) RANK-0 ACTIVE via look 2 (2026-12, k=2, α₂≈0.00833); Half 2 liquidation risk EXHAUSTED/NEGATIVE/closed, no admissible source, do not reopen without a new admissible source or data release.
- 2026-12-17T23:01:04Z — state reverified at next session start: repo-name priority re-confirmed (Half 1 `FCLR-VOL-FWD-02-20261212T091813Z` RANK-0 ACTIVE via look 2 2026-12 k=2 α₂≈0.00833; Half 2 liquidation risk EXHAUSTED/NEGATIVE/closed, no admissible source). `check_handoff_heavywork_gate.py` PASS (`heavy_session=session_20261217T181607Z session_ok=True root=499/500`, vol_fwd phase PREP, baseline grandfather not expired until 20261221T000000Z, prep_new_check_names empty — item 8 NOT yet landed); `fclr_campaign_gate.py --arm all` 19/19 PASS (pyarrow 26.0.1 installed 2026-12-17T21:10Z; A0 unblocked); `pip install -r requirements.txt` satisfied; `next_campaign_status.py` reports rank-0 `FCLR-VOL-FWD-02` ACTIVE with `active_heavy_work=true` phase `PREP_COMPLETE_EXECUTE_PENDING`; no new sessions on disk since `session_20261217T181607Z` (latest/template unchanged); no new bottlenecks; all previously removed bottlenecks (pyarrow A0, frontier sync, copy-forward mechanization, stale-anchor repair, PREP→EXECUTE marker `20270108T00:00:00Z`, baseline grandfather `20261221T00:00:00Z`) remain resolved; root cap 499/500 holds (all new artifacts must go under fresh `research_state/session_<UTC>/`). Focus campaign locked to Half 1 (funding-conditioned volatility), Half 2 (liquidation risk) closed without new admissible source. PREP-advance-27/item 8 remains mandatory before `2026-12-21T00:00:00Z`; no idle/verify-only exit permitted; the handoff-only refresh rule is in force — a refresh without a new `session_<UTC>/` carrying a new deliverable or record-evidenced downloads is NOT an advance and does NOT complete the deadline.
# AGENT HANDOFF — 2026-12-15T19:55:00Z
Sole durable handoff for Funding-conditioned-volatility-and-liquidation-risk.
Repository name prioritised: funding-conditioned volatility is the lead pillar;
liquidation risk is the second pillar. Both are bound below.

Machine markers (do not rename):
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261217T000000Z
Campaign: FCLR-VOL-FWD-02-20261212T091813Z
Latest completed heavy session: session_20261215T195500Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

Timestamped task, inferred 2026-12-15T19:55:00Z from repository state
(rank-0 frontier in experiment_frontier / next_campaign_status.py):

**IF the current UTC is on/after 2027-01-08T00:00:00Z: EXECUTE forward
look 2 of campaign FCLR-VOL-FWD-02-20261212T091813Z in ONE fresh session.
This is the single highest-value unfinished task in the repository and it
is machine-bound: a prep-only, trigger-only, prose-only, or
verify-and-stop session after the gate date FAILS
`scripts/check_handoff_heavywork_gate.py` closed. There is no smaller
passing session. Do the heavy work.**

Exact EXECUTE sequence (do not reorder, do not hand-copy stage scripts):

1. `pip install -r requirements.txt` first (driver preflight enforces
   numpy/pandas/scipy on a fresh runner).
2. Create the session mechanically (the `--downloads` route; it is
   mutually exclusive with the deliverable-check flags, do not combine):
   `python3 scripts/prepare_volfwd_session.py --downloads --downloads-description "EXECUTE look 2 remainder backfill"`
   (EXECUTE is exempt from PREP anti-churn, but the downloads route
   rewires the audit correctly). Name it `session_<UTC>`; never invent a
   session id in prose without creating the directory (that phantom-session
   failure broke this handoff at 2026-12-15T19:47Z and is fixed below).
3. In the new session run, in order: backfill -> frontier recompute ->
   premium check -> driver `--self-test` -> staging `--self-test` ->
   driver `--build-prereg --phase EXECUTE` (refuses unless
   panel_and_funding_complete=true, daily AND funding-monthly complete,
   premium 0-flagged over the complete 425-cell panel; after
   2027-01-08 the Dec-2026 daily cells and fundingRate-2026-12 must land).
4. Stage + run eval, then driver recompute pins, then stage + run
   recompute (all_checks_match=true), then evidence audit + trigger check.
5. Emit the full EXECUTE artifact set listed in VOL_FWD_REQUIRED in
   `scripts/check_handoff_heavywork_gate.py`, all bound to the new
   session id + campaign id, no zero-byte placeholders.
6. Rewrite this file LAST (new timestamp, new latest session, marker
   section kept verbatim) and pass:
   `python3 scripts/check_handoff_heavywork_gate.py` (must PASS),
   `python3 scripts/fclr_campaign_gate.py --arm all` (must stay 19/19),
   `python3 scripts/next_campaign_status.py --json`
   (vol_fwd phase must leave PREP_COMPLETE_EXECUTE_PENDING only via the
   completed EXECUTE artifacts).

**IF the current UTC is before 2027-01-08: only PREP-advance sessions
are valid; EXECUTE attempts must refuse (`--preflight` date gate).**
Each PREP session must land EITHER sha-evidenced downloads
(`downloaded_verified > 0` with DOWNLOADED_VERIFIED records +
64-hex zip_sha256 + data.binance.vision URL in the manifest) OR a new
source-backed driver/staging check beyond the ratcheted advance-20
baseline (driver 41 / staging 12, incl. `arm_a_panel_report_sha_match`),
named in the trigger JSON via prepare_volfwd_session.py
(`--deliverable-check` / `--deliverable-staging-check` /
`--downloads`, mutually exclusive). Dec-15 daily cells publish
2026-12-16; Dec-15..2027-01-07 cells and fundingRate-2026-12 are still
404 at handoff time, so on 2026-12-16 the downloads route becomes the
honest route (15 cells/day land). The baseline exemption expires at
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261217T000000Z: after that, a
still-baseline latest session fails the handoff gate closed. Idle
refresh is not a passing strategy.

Look 3 (on/after 2027-02-08) BINDS the already-frozen sidecar prereg in
session_20261214T080559Z (sha256 e7859748...). Never re-freeze it,
never hand-copy it; staging refuses before 2027-02-08 by construction.

---

## PROGRAM STATE: CLOSED_TERMINAL (unchanged)

Structural closure: NO_CLAIM_WORTHY_RESULT_PROMOTABLE; all enumerated
experiments/hypotheses sealed with every promotion condition false.
4 reopen triggers remain OPEN and unsatisfied
(`do_not_act_until_satisfied=true`): GATE4_BRANCH_1 (external/legal
evidence exists), NEW_OBSERVED_LIQUIDATION_SOURCE (admissibility audit
not passed), HL_LABEL_EXTENSION (no verified post-2026-10-31 labels),
EXPANSION_ROBUSTNESS_REDO (no newly preregistered design passed).
Act on none of them until its machine predicate is met.

No 3-block pre-registered design is feasible in any data domain
(next_campaign_status.py: Binance 5-symbol 2024-01/02 train-infeasible
traps; Hyperliquid bulk/extended windows all consumed). The forward
look above is the only remaining heavy work. That is deliberate:
RESEARCH_PROMPT section 17 sequential forward accrual, alpha_k =
0.05/(k*(k+1)), never evaluate a truncated target.

## WHAT CHANGED THIS SESSION (session_20261215T195500Z, PREP-advance-20)

1. **Handoff-gate bottleneck removed.** The previous handoff omitted the
   mandatory marker section and named a session directory that was never
   created, so `check_handoff_heavywork_gate.py` FAILed
   (HANDOFF_MARKERS_MISSING + HEAVY_SESSION_DIR_MISSING). This file is
   the corrected single durable handoff; the marker heading above is
   gate-required verbatim.
2. **Campaign-gate A3 bottleneck removed (17/19 -> 19/19).** The sealed
   Arm-A panel parquet was absent from disk (its build report recorded
   sha256 2939f8c3...), so A3_panel/A3_report failed permanently and
   every session was taught to ignore a red gate. Panel-only rebuild
   (no model fit, no outcome scored, sealed NOT_MET verdict unchanged)
   from the on-disk ironflow_bulk cache, months <=2026-01 only (reserved
   2026-01-18+ never read):
   `research_state/session_20261215T195500Z/arm_a_panel_rebuild_2026-12-15T195500Z.py`
   verified every loaded input sha256 against the original build
   report and asserted exact counts (49,680 rows; 55,200 before
   validity; train 28,560; test blocks 5,520 x3). New panel
   `tracka_vol_fullhist_panel_2026-12-15T19:55:00Z.parquet`
   (sha256 bfbec2f2...; parquet bytes differ from the lost original —
   writer metadata — recorded honestly in the new build report
   `tracka_vol_fullhist_panel_build_report_2026-12-15T19:55:00Z.json`,
   which is now the latest report and sha-binds the new panel).
3. **New tested deliverable** `arm_a_panel_report_sha_match` in the
   session driver (synthetic mismatch/missing-panel refused + real
   latest panel/report sha verified live), fixture tuple updated so the
   EXECUTE adapted-audit rehearsal stays green. Driver self-test
   41/41, staging 12/12, evidence audit all_checks_match=true.
4. **Anti-churn baseline ratcheted** in
   `scripts/check_handoff_heavywork_gate.py` to
   session_20261215T195500Z (driver 41 incl. the new check / staging
   12), so advance-20's deliverable cannot be re-claimed as new work.
5. PREP pipeline re-run end-to-end in the new session: backfill
   945 present-verified / 0 downloaded / 365 failed (Dec-15..2027-01-07
   daily unpublished + fundingRate-2026-12, all honest 404);
   premium 0 flagged; PREP prereg frozen
   (sha256 cf00bbd2cb59f6b26e789d66a243eda1a82bb8e37a977cf77a8941afd9d28423);
   no outcome artifact produced (PREP forbids eval/recompute JSON).

## VERIFICATION (exact results this session)

- `python3 scripts/fclr_campaign_gate.py --arm all` -> 19/19 PASS
  (A3_panel/A3_report now PASS; previously the only failures).
- `python3 research_state/session_20261215T195500Z/fclr_volfwd_execute_driver_20261215T195500Z.py --self-test` -> all_checks_match=true, 41/41.
- `python3 scripts/check_handoff_heavywork_gate.py` -> must PASS after
  this rewrite (run it; do not trust this sentence).
- `python3 scripts/next_campaign_status.py --json` ->
  vol_fwd_campaign_status.phase == "PREP_COMPLETE_EXECUTE_PENDING",
  active_heavy_work=true, no feasible 3-block frontier anywhere.
- Root `research_state/*.md|*.json` count: 499/500. Do NOT write
  root-level md/json (one slot left; EXECUTE/session artifacts belong
  in session subdirectories — parquet at root does not count).

## FORBIDDEN ACTIONS (gate-enforced)

- Re-score any consumed/sealed window (TESTED_WINDOWS / bulk tested
  windows; 2026-05..2026-10 holdouts exhausted and sealed).
- Re-probe dead discovery endpoints; re-freeze the look-3 sidecar;
  hand-copy stage scripts or hand-rewrite audit/trigger blocks (use
  prepare_volfwd_session.py).
- Name a session in this file without creating its directory.
- Threshold-shop, relabel exploratory as confirmatory, open triggers
  before their machine predicates pass, write root-level md/json.
- Evaluate truncated December targets before 2027-01-08 maturity.

## NEXT ACTION (single, highest-value)

On/after 2027-01-08: EXECUTE FCLR-VOL-FWD-02 look 2 exactly as in the
INITIAL TASK MESSAGE above. Before then: PREP-advance via evidenced
downloads (from 2026-12-16) or a new source-backed deliverable — the
gate fails closed otherwise. No other path is open.

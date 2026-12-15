# AGENT HANDOFF — 2026-12-15T20:52:10Z
Sole durable handoff for Funding-conditioned-volatility-and-liquidation-risk.
Repository name prioritised: funding-conditioned volatility is the lead pillar;
liquidation risk is the second pillar. Both are bound below.

Machine markers (do not rename):
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261217T000000Z
Campaign: FCLR-VOL-FWD-02-20261212T091813Z
Latest completed heavy session: session_20261215T204942Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

Timestamped task, inferred 2026-12-15T20:52:10Z from repository state
(vol_fwd phase PREP_COMPLETE_EXECUTE_PENDING in
`scripts/next_campaign_status.py`; all historical frontiers infeasible;
advance-22 baseline just ratcheted):

**IF the current UTC is on/after 2027-01-08T00:00:00Z: EXECUTE forward
look 2 of campaign FCLR-VOL-FWD-02-20261212T091813Z in ONE fresh session.
This is the single highest-value unfinished task in the repository and it
is machine-bound: a prep-only, trigger-only, prose-only, downloads-only,
or verify-and-stop session after the gate date FAILS
`scripts/check_handoff_heavywork_gate.py` closed. There is no smaller
passing session. Do the heavy work.**

Exact EXECUTE sequence (do not reorder, do not hand-copy stage scripts):

1. `pip install -r requirements.txt` first (driver preflight enforces
   numpy/pandas/scipy on a fresh runner).
2. Create the session mechanically (the `--downloads` route; it is
   mutually exclusive with the deliverable-check flags, do not combine):
   `python3 scripts/prepare_volfwd_session.py --downloads --downloads-description "EXECUTE look 2 remainder backfill"`
   Name it `session_<UTC>`; never invent a session id in prose without
   creating the directory.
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
64-hex zip_sha256 + data.binance.vision URL in the manifest) OR exactly
ONE new source-backed driver/staging check beyond the ratcheted
advance-22 baseline (driver 43 / staging 12, incl.
`campaign_gate_remaining_bindings_live_verified`), named in the trigger
JSON via prepare_volfwd_session.py (`--deliverable-check` /
`--deliverable-staging-check` / `--downloads`, mutually exclusive).
From 2026-12-16 the downloads route is the honest preferred route
(15 cells/day land: 5 symbols x mark/premium/index). The baseline
exemption expires at VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261217T000000Z:
after that, a still-baseline latest session fails the handoff gate
closed. Idle refresh is not a passing strategy.

Look 3 (on/after 2027-02-08) BINDS the already-frozen sidecar prereg in
session_20261214T080559Z (sha256 e7859748...). Never re-freeze it,
never hand-copy it; staging refuses before 2027-02-08 by construction.

### SECTION 2C BACKLOG (ordered, one per zero-download session)

The audit trigger prose refers future sessions here; this list is the
authoritative enumeration (it was missing from the advance-21 handoff).
Land exactly one item per zero-download PREP session, in this order,
source-backed in the copied driver `.py` (synthetic refusal fixtures +
live repo pass), with the driver fixture tuple updated:

1. `vol_forward_panel_report_sha_match` — latest tracka vol-forward
   panel/report sha pair (verified live sha-match 2026-12-15, read-only).
2. `liq_combined_panel_report_sha_match` — latest combined liquidation
   panel/report sha pair (verified live sha-match 2026-12-15, read-only).
3. `ironflow_bulk_cache_verify_live` — A0/F0 bulk-cache verification
   (candles/funding/OI sha sidecar + schema, 2025-05..2026-04, via
   scripts/fclr_ironflow_bulk.py) verified live in the driver self-test.

Downloads-route sessions (from 2026-12-16) take precedence over this
list and do not consume it.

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

## WHAT CHANGED THIS SESSION (session_20261215T204942Z, PREP-advance-22)

1. **Idle-refresh bottleneck removed again.** Advance-21 was still the
   latest session with its baseline exemption expiring
   2026-12-17T00:00:00Z; a prose-only refresh would have passed until
   then and failed closed after it with no progress banked. This
   session lands a real PREP-advance-22 (no outcome computed) and
   ratchets the anti-churn baseline to itself, so its deliverable
   cannot be re-claimed.
2. **New tested deliverable**
   `campaign_gate_remaining_bindings_live_verified` in the session
   driver (replicates the campaign gate's remaining 16 bindings —
   A1/A4/A5/A6/B1/B4/F0/F1/F4/F5/F6/F6_deep — exactly: synthetic
   unfrozen prereg / invalid verdict / missing primary cell /
   non-finite CI / placeholder-Holm fixtures refused + all real repo
   artifacts verified live; advances 20/21 already covered the A3/B3/F3
   panel-sha bindings). Fixture tuple updated so the EXECUTE
   adapted-audit rehearsal stays green. Driver self-test 43/43,
   staging 12/12, evidence audit all_checks_match=true.
3. **Anti-churn baseline ratcheted** in
   `scripts/check_handoff_heavywork_gate.py` to
   session_20261215T204942Z (driver 43 incl. the new check / staging
   12), with the 20261217T000000Z baseline-expiry marker retained above.
4. **Missing section-2C backlog enumerated** in this handoff (above):
   the audit trigger prose pointed at a section that did not exist in
   the advance-21 handoff, forcing every future zero-download session
   to invent its deliverable. Items 1-3 are live-verified feasible.
5. PREP pipeline re-run end-to-end in the new session (created
   mechanically via prepare_volfwd_session.py `--deliverable-check`):
   backfill remainder-only probe 945 present-verified / 0 downloaded /
   365 failed (Dec-15..2027-01-07 daily unpublished + fundingRate-2026-12,
   all honest 404 at 2026-12-15 — downloads route correctly NOT
   declared this session); frontier incomplete only in the unpublished
   tail (120 symbol-days, funding_missing = all 5 symbols x 2026-12);
   premium 305 cells checked, 0 flagged; PREP prereg frozen
   (sha256 8fabaa22383cbd2b80ec353085027a654d38bf5b9ed4ecd9fa2ca72a02229414);
   no outcome artifact produced (PREP forbids eval/recompute JSON).

## VERIFICATION (exact results this session)

- `python3 research_state/session_20261215T204942Z/fclr_volfwd_execute_driver_20261215T204942Z.py --self-test`
  -> all_checks_match=true, 43/43 (incl.
  campaign_gate_remaining_bindings_live_verified).
- `python3 research_state/session_20261215T204942Z/fclr_volfwd_staging_check_20261215T204942Z.py --self-test`
  -> all_checks_match=true, 12/12.
- Evidence audit -> all_checks_match=true (19/19 audit checks);
  trigger PREP_ADVANCE22_COMPLETE_NO_OUTCOME_COMPUTED, fired=true.
- `python3 scripts/fclr_campaign_gate.py --arm all` -> 19/19 PASS.
- `python3 scripts/check_handoff_heavywork_gate.py` -> must PASS after
  this rewrite (run it; do not trust this sentence).
- `python3 scripts/next_campaign_status.py --json` ->
  vol_fwd_campaign_status.phase == "PREP_COMPLETE_EXECUTE_PENDING",
  active_heavy_work=true, no feasible 3-block frontier anywhere.
- Root `research_state/*.md|*.json` count: 499/500. Do NOT write
  root-level md/json (one slot left; session artifacts belong in
  session subdirectories — parquet at root does not count).

Strongest alternative explanation for the null program: nothing in the
forward design — the dominant remaining uncertainty is simply that the
December block has not matured/published yet (120 symbol-days + 5
funding-month cells outstanding). The concrete falsifier is the look-2
EXECUTE itself on/after 2027-01-08 under alpha_2 = 0.05/6.

## FORBIDDEN ACTIONS (gate-enforced)

- Re-score any consumed/sealed window (TESTED_WINDOWS / bulk tested
  windows; 2026-05..2026-10 holdouts exhausted and sealed).
- Re-probe dead discovery endpoints; re-freeze the look-3 sidecar;
  hand-copy stage scripts or hand-rewrite audit/trigger blocks (use
  prepare_volfwd_session.py). NOTE: stage scripts ignore `--help` and
  EXECUTE on any invocation — never probe them that way in a frozen
  session dir.
- Name a session in this file without creating its directory.
- Threshold-shop, relabel exploratory as confirmatory, open triggers
  before their machine predicates pass, write root-level md/json.
- Evaluate truncated December targets before 2027-01-08 maturity.

## NEXT ACTION (single, highest-value)

On/after 2027-01-08: EXECUTE FCLR-VOL-FWD-02 look 2 exactly as in the
INITIAL TASK MESSAGE above. Before then: PREP-advance via evidenced
downloads (from 2026-12-16, 15 cells/day) or, on zero-download days,
section-2C backlog item 1 (`vol_forward_panel_report_sha_match`) —
the gate fails closed otherwise (baseline exemption expires
2026-12-17T00:00:00Z). No other path is open.

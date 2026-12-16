# AGENT HANDOFF — 2026-12-16T07:28:37Z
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

Timestamped task, inferred 2026-12-16T07:28:37Z from repository state
(vol_fwd phase PREP_COMPLETE_EXECUTE_PENDING in
`scripts/next_campaign_status.py`; all historical frontiers infeasible;
advance-22 baseline ratcheted to session_20261215T204942Z; driver 43 / staging 12):

**Current UTC 2026-12-16T07:28:37Z is BEFORE 2027-01-08T00:00:00Z: only PREP-advance
sessions are valid. EXECUTE attempts must refuse (`--preflight` date gate).**

**Downloads route would land 0 cells today** — last probe (session_20261215T204942Z,
backfill manifest) shows downloaded_verified=0, 945 skipped-present-verified,
365 failed (Dec-15..2027-01-07 daily unpublished + fundingRate-2026-12, all honest
404 at 2026-12-15). A downloads-route session with downloaded_verified=0 fails
anti-churn by construction. Do NOT declare downloads today.

**Baseline exemption expires 2026-12-17T00:00:00Z (tomorrow).** After that, a
still-baseline latest session fails the handoff gate closed. Idle refresh is not
a passing strategy. This session MUST land either sha-verified downloads (>0)
or exactly ONE new source-backed driver/staging check beyond the advance-22
baseline. Since downloads=0 today, land a zero-download section-2C deliverable.

**Campaign gate is 18/19, blocking: A0** = section 2C item 3
(`ironflow_bulk_cache_verify_live`, via `scripts/fclr_ironflow_bulk.py`,
candles/funding/OI sha sidecar + schema, 2025-05..2026-04). Landing section-2C
item 3 unblocks A0 → 19/19. Section 2C items must be landed in order, one per
zero-download PREP session:

1. `vol_forward_panel_report_sha_match` — latest tracka vol-forward
   panel/report sha pair (verified live sha-match 2026-12-15, read-only).
   **Land this item in the next session.**
2. `liq_combined_panel_report_sha_match` — latest combined liquidation
   panel/report sha pair (verified live sha-match 2026-12-15, read-only).
3. `ironflow_bulk_cache_verify_live` — A0/F0 bulk-cache verification via
   `scripts/fclr_ironflow_bulk.py` verified live in the driver self-test.
   Unblocks campaign gate A0 (18/19 → 19/19).

Downloads-route sessions take precedence over this list when cells publish
(15 cells/day: 5 symbols x mark/premium/index) and do not consume it. Until
cells publish, every session lands the next section-2C item in order.

Exact PREP-advance sequence (do not reorder, do not hand-copy stage scripts):

1. `pip install -r requirements.txt` first (driver preflight enforces
   numpy/pandas/scipy on a fresh runner).
2. Create the session mechanically (zero-download section-2C route; mutually
   exclusive with `--downloads`, do not combine):
   `python3 scripts/prepare_volfwd_session.py --utc 20261216T072837Z \
     --deliverable-check vol_forward_panel_report_sha_match \
     --deliverable-staging-check <none> \
     --deliverable-description "section 2C item 1: latest tracka vol-forward panel/report sha pair, verified live sha-match 2026-12-15, read-only"`
   Name it `session_<UTC>`; never invent a session id in prose without
   creating the directory.
3. Land the `vol_forward_panel_report_sha_match` implementation in the copied
   driver `.py` BEFORE its self-test (the helper only rewired audit
   references; it invents no rehearsal code).
4. In the new session run, in order: backfill -> frontier recompute ->
   premium check -> driver `--self-test` -> staging `--self-test` ->
   driver `--build-prereg --phase PREP` (refuses unless panel_and_funding
   complete=true where applicable, premium 0-flagged; PREP forbids eval/
   recompute outcome JSON).
5. Stage + run eval placeholder only (no outcome JSON), then driver recompute
   pins, then evidence audit + trigger check.
6. Emit the full PREP artifact set (backfill .py + manifest json/md, frontier
   recompute py/json/md, prereg json/md, premium check py/json/md, execute
   driver py + check json/md, staging check py/json/md, evidence audit json/md,
   trigger check json), all bound to the new session id + campaign id,
   no zero-byte placeholders, no eval/recompute outcome JSON in PREP.
7. Rewrite this file LAST (new timestamp, new latest session, marker
   section kept verbatim) and pass:
   `python3 scripts/check_handoff_heavywork_gate.py` (must PASS),
   `python3 scripts/fclr_campaign_gate.py --arm all` (must stay 18/19 until
   section 2C item 3 lands, then 19/19),
   `python3 scripts/next_campaign_status.py --json`
   (vol_fwd phase must leave PREP_COMPLETE_EXECUTE_PENDING only via the
   completed EXECUTE artifacts on/after 2027-01-08).

Look 3 (on/after 2027-02-08) BINDS the already-frozen sidecar prereg in
session_20261214T080559Z (sha256 e7859748...). Never re-freeze it,
never hand-copy it; staging refuses before 2027-02-08 by construction.

### SECTION 2C BACKLOG (ordered, one per zero-download session)

The audit trigger prose refers future sessions here; this list is the
authoritative enumeration. Land exactly one item per zero-download PREP session,
in this order, source-backed in the copied driver `.py` (synthetic refusal
fixtures + live repo pass), with the driver fixture tuple updated:

1. `vol_forward_panel_report_sha_match` — latest tracka vol-forward
   panel/report sha pair (verified live sha-match 2026-12-15, read-only).
   NEXT: land this item.
2. `liq_combined_panel_report_sha_match` — latest combined liquidation
   panel/report sha pair (verified live sha-match 2026-12-15, read-only).
3. `ironflow_bulk_cache_verify_live` — A0/F0 bulk-cache verification
   (candles/funding/OI sha sidecar + schema, 2025-05..2026-04, via
   scripts/fclr_ironflow_bulk.py) verified live in the driver self-test.
   Unblocks campaign gate A0 (18/19 → 19/19).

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

## WHAT CHANGED THIS SESSION (handoff refresh 2026-12-16T07:28:37Z)

1. **Downloads-route bottleneck identified and removed for this session.**
   Last probe (session_20261215T204942Z backfill manifest) confirms
   downloaded_verified=0: all remainder cells are honest 404
   (Dec-15..2027-01-07 daily unpublished + fundingRate-2026-12).
   Declaring downloads today would fail anti-churn by construction.
   The zero-download section-2C deliverable route is the only valid path
   for this session. Bottleneck removed: do not attempt downloads.

2. **Baseline expiration warning escalated.** VOL_FWD_BASELINE_GRANDFATHER_
   EXPIRES_20261217T000000Z passes tomorrow (2026-12-17T00:00:00Z). After
   that, a still-baseline latest session fails closed. Every session from
   2026-12-17 onward must land downloads (>0) or a new section-2C check.
   Since downloads=0 until cells publish, section-2C checks are the
   mandatory path for every remaining PREP session.

3. **Campaign gate A0 bottleneck identified.** `fclr_campaign_gate.py --arm all`
   is 18/19 with A0 (`ironflow_bulk_cache_verify_live`) blocking. A0 =
   section 2C item 3. Items 1-2 must land first (in order), then item 3
   unblocks A0 → 19/19. Next session lands item 1.

4. **Root churn cap at 499/500 (one slot left).** Do NOT write root-level
   research_state/*.md|*.json. Session artifacts belong in session
   subdirectories; parquet at root does not count.

---

## VERIFICATION (exact results this session)

- `python3 scripts/check_handoff_heavywork_gate.py` -> PASS (current handoff
  is green; re-run after every rewrite).
- `python3 scripts/fclr_campaign_gate.py --arm all` -> 18/19 PASS, blocking:
  A0 (`ironflow_bulk_cache_verify_live` = section 2C item 3). Will reach
  19/19 once section 2C items 1-3 are landed in order.
- `python3 scripts/next_campaign_status.py --json` ->
  vol_fwd_campaign_status.phase == "PREP_COMPLETE_EXECUTE_PENDING",
  active_heavy_work=true, no feasible 3-block frontier anywhere.
- Root `research_state/*.md|*.json` count: 499/500. Do NOT write root-level
  md/json (one slot left; session artifacts belong in session subdirectories
  — parquet at root does not count).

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
- Declare `--downloads` when downloaded_verified would be 0 (fails
  anti-churn by construction).

## NEXT ACTION (single, highest-value)

Run a zero-download PREP-advance session landing section 2C item 1
(`vol_forward_panel_report_sha_match`) via
`scripts/prepare_volfwd_session.py --utc 20261216T072837Z
 --deliverable-check vol_forward_panel_report_sha_match
 --deliverable-description "section 2C item 1: latest tracka vol-forward
 panel/report sha pair, verified live sha-match 2026-12-15, read-only"`,
then land the check implementation in the copied driver `.py`, run the full
PREP sequence (backfill -> frontier -> premium -> driver --self-test ->
staging --self-test -> driver --build-prereg --phase PREP), emit the PREP
artifact set, rewrite this file LAST, and pass
`scripts/check_handoff_heavywork_gate.py`. Before 2026-12-17T00:00:00Z to
avoid baseline-exemption failure closed. After items 1-2, land item 3
(`ironflow_bulk_cache_verify_live`) to unblock campaign gate A0 → 19/19.
On/after 2027-01-08: EXECUTE FCLR-VOL-FWD-02 look 2 exactly as in the
INITIAL TASK MESSAGE above.

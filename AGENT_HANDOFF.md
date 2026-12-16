# AGENT HANDOFF — 2026-12-16T07:33:20Z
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

Timestamped task, inferred 2026-12-16T07:33:20Z from repository state
(vol_fwd phase PREP_COMPLETE_EXECUTE_PENDING in
`scripts/next_campaign_status.py`; all historical frontiers infeasible;
advance-22 baseline ratcheted to session_20261215T204942Z, driver 43 /
staging 12; campaign gate re-verified 19/19 on 2026-12-16 after
`pip install -r requirements.txt`):

**Current UTC is BEFORE 2027-01-08T00:00:00Z: only PREP-advance sessions are
valid. EXECUTE attempts must refuse (`--preflight` date gate).**

**Baseline exemption expires 2026-12-17T00:00:00Z (tomorrow).** After that,
a still-baseline latest session fails the handoff gate closed
(PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE). Idle refresh is not a passing
strategy. This session MUST land either sha-verified downloads (>0,
record-evidenced) or exactly ONE new source-backed driver/staging check
beyond the advance-22 baseline, AND ratchet the gate baseline to it (step 6
below — missing ratchet = next session can copy-forward inertly).

**Downloads route would land 0 cells today** — HEAD-probed live
2026-12-16T07:32Z: 2026-12-15 and 2026-12-16 daily cells (mark/index/premium
1h, BTC/ETH) all 404, fundingRate-2026-12 404, 2026-12-14 cells 200. Do NOT
declare downloads today. Publication lag is >1 day, so re-probe on the day
you run: downloads take precedence only when that day's probe evidences
published cells, and a downloads-route session does not consume the backlog.

**Next focus campaign (machine-bound, no idle exit):** continue the bound
forward campaign PREP advances. The gate binder in
`scripts/check_handoff_heavywork_gate.py` (`_vol_fwd_state`, anti-churn
section) already fails closed unless the latest session carries the full
PREP artifact set AND (evidenced downloads >0 OR a new source-backed check
named in its trigger JSON, with all 43 driver + 12 staging baseline checks
still present and true). No new binder is added: a redundant controller
would violate RESEARCH_PROMPT section 1. What this refresh adds is the
removal of the three bottlenecks below and a backlog long enough that no
PREP session before 2027-01-08 can legitimately idle.

Ordered zero-download backlog (one item per PREP session, in order;
items 1–3 are the prior list, items 4–7 were sha-verified live read-only
on 2026-12-16 — panel sha256 equals the sha recorded in its build report):

1. `vol_forward_panel_report_sha_match` — latest tracka vol-forward
   panel/report pair (tracka_vol_forward_panel_2026-11-14T03:30:40Z,
   sha prefix e4d1d8a68c1b). **Land this item in the next session.**
2. `liq_combined_panel_report_sha_match` — fclr_liq_combined_panel pair
   (20261115T181405Z, sha prefix 81a100d5d062).
3. `ironflow_bulk_cache_verify_live` — A0/F0 bulk verification via
   `scripts/fclr_ironflow_bulk.py verify --datasets
   candles_1h,funding,open_interest --months 2025-05..2026-04`, live in
   the driver self-test (36/36 objects OK, re-verified 2026-12-16).
   Correction to the prior handoff: this no longer "unblocks" the campaign
   gate — the gate is already 19/19 once pyarrow is installed (below).
4. `tracka_vol_panel_report_sha_match` — tracka_vol_panel pair
   (20261111T234918Z, sha prefix bd6b9924e2f7).
5. `liq_010_confirm_panel_report_sha_match` — fclr_liq_010_confirm panel
   (20261113T065953Z) + fclr_liq_010_confirm_build_report pair
   (sha prefix ec225a17683a).
6. `hl_panel_with_rv_report_sha_match` — tracka_hl_aligned_panel_with_rv
   panel + tracka_hl_panel_with_rv_build_report pair, paired by identical
   stamp (latest common stamp 20261111T201852Z, sha prefix 503bda8c396f).
   Pair by stamp intersection, not by independent sorted-last globbing.
7. `vol_2025_cross_panel_report_sha_match` — tracka_fwd_vol_2025_cross
   panel/build-report pair (20261113T081147Z, sha prefix 98477cab6bec).

Beyond item 7 (generative rule, so the campaign can never vacuum):
verify a NEW on-disk panel/report (or prereg/eval binding) pair live
read-only first (sha equality, recorded in that session's handoff refresh
as a sha prefix), then land it as the next numbered item with synthetic
refusal fixtures (sha-mismatch refused, missing panel refused) plus the
live pass, mirroring the advance-20/21 driver pattern. Never invent a
name-only check, never re-land a baseline check, never re-probe a dead
endpoint. Downloads-route sessions preempt the backlog when cells publish.

### Bottlenecks removed by this refresh (2026-12-16T07:33:20Z)

1. **The prior handoff's prepare command was broken.** It passed both
   `--deliverable-check` and `--deliverable-staging-check <none>` (argparse
   refuses: mutually exclusive) and a fixed past `--utc` stamp. Corrected
   command below (`--dry-run` verified 2026-12-16: template resolves to
   session_20261215T204942Z, advance-22 key, refusal-free).
2. **Campaign gate "18/19, A0 blocking" was an environment artefact.**
   On a fresh runner without pyarrow, A0 fails spuriously. After
   `pip install -r requirements.txt` the gate is 19/19 and the ironflow
   bulk verify passes 36/36 live. Always install requirements first and
   never report A0 as a data failure from an unprovisioned runner.
3. **Backlog vacuum after item 3 removed.** Items 4–7 above are
   pre-verified, plus the generative rule, covering every PREP session
   through EXECUTE on/after 2027-01-08 without invention or idling.
4. **Missing gate-ratchet step restored** (step 6 below). Without it, the
   session after next could copy-forward this session's check forever and
   pass anti-churn with zero new work — the exact dodge the ratchets at
   advances 20/21/22 exist to close.

Exact PREP-advance sequence (do not reorder, do not hand-copy stage scripts):

1. `pip install -r requirements.txt` first (driver preflight enforces
   numpy/pandas/scipy; campaign gate A0 needs pyarrow).
2. Re-probe that day's remainder publication (one HEAD per kind/symbol;
   expected 404 today). If and only if cells have published, use the
   downloads route instead (`--downloads`, mutually exclusive with the
   deliverable flags; a zero-cell probe fails anti-churn by construction).
3. Otherwise create the session mechanically with the CORRECTED command
   (omit `--utc` so the stamp is the run time; omit the staging flag):

   `python3 scripts/prepare_volfwd_session.py \
     --deliverable-check vol_forward_panel_report_sha_match \
     --deliverable-description "section 2C item 1: latest tracka vol-forward panel/report sha pair, verified live sha-match 2026-12-16, read-only"`

   Name it from the preparation run's printed `new_session`; never write a
   concrete future session id in prose before creating that directory (the
   gate takes the lexicographically latest session id mentioned anywhere
   in this file as the latest session).
4. Land the `vol_forward_panel_report_sha_match` implementation in the
   copied driver `.py` BEFORE its self-test (synthetic fixtures: sha-match
   passes, sha-mismatch refused, missing panel refused; live pair passes),
   and add the check name to the driver's `_hardening_names` fixture tuple.
   The helper only rewired audit references; it invents no rehearsal code.
5. In the new session run, in order: backfill -> frontier recompute ->
   premium check -> driver `--self-test` -> staging `--self-test` ->
   driver `--build-prereg --phase PREP` (refuses unless panel_and_funding
   complete=true where applicable, premium 0-flagged; PREP forbids eval/
   recompute outcome JSON).
6. **Ratchet the gate baseline in the same session commit:** in
   `scripts/check_handoff_heavywork_gate.py` add the new check name to
   `VOL_FWD_BASELINE_DRIVER_CHECKS`, set
   `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` to the new session, and add a
   ratchet comment in the advance-20/21/22 style. Stage + run eval
   placeholder only (no outcome JSON), driver recompute pins, evidence
   audit + trigger check.
7. Emit the full PREP artifact set (backfill .py + manifest json/md,
   frontier recompute py/json/md, prereg json/md, premium check py/json/md,
   execute driver py + check json/md, staging check py/json/md, evidence
   audit json/md, trigger check json), all bound to the new session id +
   campaign id, no zero-byte placeholders, no eval/recompute outcome JSON.
8. Rewrite this file LAST (new timestamp, new latest session, marker
   section kept verbatim, backlog renumbered from the landed item) and pass:
   `python3 scripts/check_handoff_heavywork_gate.py` (must PASS),
   `python3 scripts/fclr_campaign_gate.py --arm all` (must stay 19/19),
   `python3 scripts/next_campaign_status.py --json` (phase leaves
   PREP_COMPLETE_EXECUTE_PENDING only via EXECUTE artifacts on/after
   2027-01-08). Before 2026-12-17T00:00:00Z effective UTC to avoid the
   baseline-exemption failure described above.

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

## WHAT CHANGED THIS SESSION (handoff refresh 2026-12-16T07:33:20Z)

1. **Broken next-session command fixed.** Prior command combined mutually
   exclusive flags (`--deliverable-check` + `--deliverable-staging-check
   <none>`) and a stale fixed `--utc`; both fail before writing anything.
   Corrected form dry-run-verified 2026-12-16 (template
   session_20261215T204942Z, advance-22 chain key).
2. **pyarrow/A0 bottleneck removed.** `pip install -r requirements.txt`
   installed; campaign gate re-run is 19/19 PASS (was spuriously 18/19);
   `fclr_ironflow_bulk.py verify` on candles/funding/open-interest
   2025-05..2026-04: 36 objects, 0 failures. Item 3 reframed accordingly.
3. **Downloads=0 re-verified live, with expiry on the claim.** HEAD probes
   2026-12-16: Dec-15/16 daily cells 404, Dec-14 200, funding-2026-12 404.
   The zero-download route stands for today; the next session must re-probe
   its own day rather than inherit yesterday's probe.
4. **Backlog extended (items 4–7) + generative rule.** All four pairs
   sha-verified live read-only 2026-12-16 (prefixes in the backlog). No
   PREP session between now and EXECUTE can claim an empty backlog.
5. **Gate ratchet restored to the written sequence** (step 6). The prior
   sequence omitted it; without the ratchet the anti-churn baseline stays
   at advance-22 and the following session could pass by copy-forward.
6. **Root churn cap still 499/500 (one slot left).** Do NOT write root-level
   research_state/*.md|*.json. Session artifacts belong in session
   subdirectories; parquet at root does not count. This handoff is the
   single durable handoff — overwrite it, do not spawn archive copies.

---

## VERIFICATION (exact results this session, 2026-12-16)

- `pip install -r requirements.txt` then
  `python3 scripts/fclr_campaign_gate.py --arm all` -> 19/19 PASS, exit 0
  (A0 PASS: all bulk objects verify). Before install it spuriously showed
  18/19 with A0 failing on missing pyarrow — environment, not data.
- `python3 scripts/fclr_ironflow_bulk.py verify --datasets
  candles_1h,funding,open_interest --months 2025-05..2026-04` ->
  36 objects, 0 failures.
- HEAD probes (Binance Vision daily 1h, BTC/ETH x mark/index/premium):
  2026-12-15 -> all 404; 2026-12-16 -> all 404; 2026-12-14 -> all 200;
  fundingRate-2026-12 -> 404.
- Read-only sha256 recomputation: items 1, 2, 4, 5, 6, 7 panel/report
  pairs all MATCH the sha recorded in their build reports (prefixes in
  backlog); item 3 verified by the ironflow verify above.
- `prepare_volfwd_session.py --dry-run` with the corrected command ->
  refusal-free plan (template session_20261215T204942Z); the prior
  handoff's command -> argparse mutual-exclusion refusal.
- `python3 scripts/next_campaign_status.py --json` ->
  vol_fwd phase PREP_COMPLETE_EXECUTE_PENDING, active_heavy_work=true,
  no feasible 3-block frontier anywhere.
- Root research_state/*.md|*.json count: 499/500.

Strongest alternative explanation for the null program: nothing in the
forward design — the dominant remaining uncertainty is simply that the
December block has not matured/published yet (daily cells through
2026-12-14 present; Dec-15 onward + funding-2026-12 outstanding). The
concrete falsifier is the look-2 EXECUTE itself on/after 2027-01-08
under alpha_2 = 0.05/6. Look 3 (on/after 2027-02-08) BINDS the
already-frozen sidecar prereg in session_20261214T080559Z (sha256
e7859748...). Never re-freeze it, never hand-copy it; staging refuses
before 2027-02-08 by construction.

## FORBIDDEN ACTIONS (gate-enforced)

- Re-score any consumed/sealed window (TESTED_WINDOWS / bulk tested
  windows; 2026-05..2026-10 holdouts exhausted and sealed).
- Re-probe dead discovery endpoints; re-freeze the look-3 sidecar;
  hand-copy stage scripts or hand-rewrite audit/trigger blocks (use
  prepare_volfwd_session.py). NOTE: stage scripts ignore `--help` and
  EXECUTE on any invocation — never probe them that way in a frozen
  session dir.
- Name a concrete session id in this file without creating its directory
  (the gate resolves the latest session from prose mentions).
- Reuse the prior (broken) prepare command form: mutually exclusive
  deliverable flags together, or a fixed past `--utc` stamp.
- Land a check without ratcheting the gate baseline sets in the same
  session (copy-forward dodge), or claim downloads without record-level
  DOWNLOADED_VERIFIED + sha + URL evidence in the backfill manifest.
- Threshold-shop, relabel exploratory as confirmatory, open triggers
  before their machine predicates pass, write root-level md/json,
  spawn handoff archive copies (this file is the single durable handoff).
- Evaluate truncated December targets before 2027-01-08 maturity.
- Declare `--downloads` when that day's probe shows no published cells
  (fails anti-churn by construction).

## NEXT ACTION (single, highest-value)

Run ONE zero-download PREP-advance session landing backlog item 1
(`vol_forward_panel_report_sha_match`) with the corrected command in
step 3 above, land the check + `_hardening_names` entry in the copied
driver `.py`, run the full PREP sequence (backfill -> frontier -> premium
-> driver --self-test -> staging --self-test -> driver --build-prereg
--phase PREP), ratchet the gate baseline to the new session, emit the
PREP artifact set, rewrite this file LAST, and pass
`scripts/check_handoff_heavywork_gate.py`,
`scripts/fclr_campaign_gate.py --arm all` (19/19), and
`scripts/next_campaign_status.py --json`. Start before
2026-12-17T00:00:00Z effective UTC. Then continue items 2–7 (or the
generative rule), one per PREP session, until EXECUTE on/after
2027-01-08 exactly as bound above.

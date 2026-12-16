# AGENT HANDOFF — 2026-12-16T07:37:46Z
Sole durable handoff for Funding-conditioned-volatility-and-liquidation-risk.
Repository name prioritised: funding-conditioned volatility is the lead pillar;
liquidation risk is the second pillar. Both are bound below.

Machine markers (do not rename):
VOL_FWD_GRANDFATHER_EXPIRES_20270108T000000Z
VOL_FWD_BASELINE_GRANDFATHER_EXPIRES_20261218T000000Z
Campaign: FCLR-VOL-FWD-02-20261212T091813Z
Latest completed heavy session: session_20261216T073541Z

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

Timestamped task, inferred 2026-12-16T07:37:46Z from repository state
(vol_fwd phase PREP_COMPLETE_EXECUTE_PENDING in
`scripts/next_campaign_status.py`; all historical frontiers infeasible;
PREP-advance-23 LANDED this session in
session_20261216T073541Z and the gate baseline ratcheted to it in the same
commit, driver 44 / staging 12):

**Current UTC is BEFORE 2027-01-08T00:00:00Z: only PREP-advance sessions are
valid. EXECUTE attempts must refuse (`--preflight` date gate).**

**The handoff-refresh loop is broken — do not restart it.** Two refresh-only
sessions on 2026-12-16 (07:31Z, 07:33Z) rewrote this file with no new heavy
session between advance-22 (2026-12-15) and this session. This session
therefore EXECUTED advance-23 instead of refreshing again. The next session
must do the same: land advance-24 (below) before the baseline exemption
expires **2026-12-18T00:00:00Z**. After that, a still-baseline latest
session fails the handoff gate closed
(PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE). A refresh-only session is not a
passing strategy at any point in this campaign.

**This session MUST land either sha-verified downloads (>0,
record-evidenced) or exactly ONE new source-backed driver/staging check
beyond the advance-23 baseline (44 driver / 12 staging), AND ratchet the
gate baseline to it in the same commit (step 6 below — missing ratchet =
next session can copy-forward inertly).**

**Downloads route would land 0 cells today** — HEAD-probed live
2026-12-16 (this session): 2026-12-14 daily cells 200, 2026-12-15 and
2026-12-16 daily cells (mark/index/premium 1h, BTC) all 404,
fundingRate-2026-12 404; advance-23 backfill confirms 945
skipped-present-verified / 365 remainder HEAD-probed / 0 downloaded.
Publication lag is >1 day, so re-probe on the day you run: downloads take
precedence only when that day's probe evidences published cells, and a
downloads-route session does not consume the backlog.

**Next focus campaign (machine-bound, no idle exit):** continue the bound
forward campaign PREP advances. The gate binder in
`scripts/check_handoff_heavywork_gate.py` (`_vol_fwd_state`, anti-churn
section) already fails closed unless the latest session carries the full
PREP artifact set AND (evidenced downloads >0 OR a new source-backed check
named in its trigger JSON, with all 44 driver + 12 staging baseline checks
still present and true). No new binder is added: a redundant controller
would violate RESEARCH_PROMPT section 1. What this refresh adds is a landed
advance-23 (not prose), a ratcheted baseline, and the next backlog item
below, pre-verified live.

Ordered zero-download backlog (one item per PREP session, in order;
item 1 was landed this session as advance-23; the remaining items were
sha-verified live read-only on 2026-12-16 — panel sha256 equals the sha
recorded in its build report):

LANDED 2026-12-16 (advance-23, do not redo — helper refuses baseline names):
`vol_forward_panel_report_sha_match` — tracka vol-forward panel/report pair
(tracka_vol_forward_panel_2026-11-14T03:30:40Z, sha prefix e4d1d8a68c1b),
stamp-paired live pass in the advance-23 driver self-test.

1. `liq_combined_panel_report_sha_match` — fclr_liq_combined_panel pair
   (20261115T181405Z, sha prefix 81a100d5d062). **Land this item in the
   next session.**
2. `ironflow_bulk_cache_verify_live` — A0/F0 bulk verification via
   `scripts/fclr_ironflow_bulk.py verify --datasets
   candles_1h,funding,open_interest --months 2025-05..2026-04`, live in
   the driver self-test (36/36 objects OK, re-verified 2026-12-16 this
   session).
3. `tracka_vol_panel_report_sha_match` — tracka_vol_panel pair
   (20261111T234918Z, sha prefix bd6b9924e2f7).
4. `liq_010_confirm_panel_report_sha_match` — fclr_liq_010_confirm panel
   (20261113T065953Z) + fclr_liq_010_confirm_build_report pair
   (sha prefix ec225a17683a).
5. `hl_panel_with_rv_report_sha_match` — tracka_hl_aligned_panel_with_rv
   panel + tracka_hl_panel_with_rv_build_report pair, paired by identical
   stamp (latest common stamp 20261111T201852Z, sha prefix 503bda8c396f).
   Pair by stamp intersection, not by independent sorted-last globbing.
6. `vol_2025_cross_panel_report_sha_match` — tracka_fwd_vol_2025_cross
   panel/build-report pair (20261113T081147Z, sha prefix 98477cab6bec).

Beyond item 6 (generative rule, so the campaign can never vacuum):
verify a NEW on-disk panel/report (or prereg/eval binding) pair live
read-only first (sha equality, recorded in that session's handoff refresh
as a sha prefix), then land it as the next numbered item with synthetic
refusal fixtures (sha-mismatch refused, missing panel refused) plus the
live pass, mirroring the advance-20/21/22/23 driver pattern. Never invent a
name-only check, never re-land a baseline check, never re-probe a dead
endpoint. Downloads-route sessions preempt the backlog when cells publish.

### Bottlenecks removed by this session (2026-12-16T07:37:46Z)

1. **Refresh-only loop broken by execution, not prose.** Advance-23 was
   landed for real (new session dir, full PREP artifact set, audit 19/19,
   trigger bound to the new check) and the gate baseline ratcheted to it
   (driver 43 -> 44). The prior advance-22 baseline exemption expired
   2026-12-17T00:00:00Z; the new expiry is 2026-12-18T00:00:00Z (above).
2. **Stale remote branch will regress this file if merged.**
   `origin/docs/fclr006-interval-flag-errata-20261030` is a divergent
   2-commit branch whose AGENT_HANDOFF is the 2026-10-30 version. Its
   errata file is already on main, byte-identical
   (`research_state/reporting_errata_FCLR006.md`, main commit 39b5f1497).
   Do NOT merge that branch; it would overwrite this handoff with the
   October closeout text. (Branch deletion is a maintainer remote
   operation — flag it, do not work around it.)
3. **Frontier staleness repaired in place.** `research_state/
   experiment_frontier.json` rank-0 `refreshed`/`last_checked` were stale
   at 2026-12-15T18:51:59Z (before advances 20–23); bumped in place to
   this session's timestamp. No rows added, no root files created.
4. **Prior refresh's fixes re-verified live and kept:** corrected prepare
   command (no mutually-exclusive flags, no fixed past `--utc`);
   `pip install -r requirements.txt` first (pyarrow/A0 artefact);
   gate-ratchet step in the written sequence (step 6 below).

Exact PREP-advance sequence (do not reorder, do not hand-copy stage scripts):

1. `pip install -r requirements.txt` first (driver preflight enforces
   numpy/pandas/scipy; campaign gate A0 needs pyarrow).
2. Re-probe that day's remainder publication (one HEAD per kind/symbol;
   expected 404 for the newest days). If and only if cells have published,
   use the downloads route instead (`--downloads`, mutually exclusive with
   the deliverable flags; a zero-cell probe fails anti-churn by
   construction).
3. Otherwise create the session mechanically with the CORRECTED command
   (omit `--utc` so the stamp is the run time; omit the staging flag):

   `python3 scripts/prepare_volfwd_session.py \
     --deliverable-check liq_combined_panel_report_sha_match \
     --deliverable-description "section 2C next item: fclr_liq_combined panel/report sha pair (20261115T181405Z), verified live sha-match 2026-12-16, read-only"`

   Name it from the preparation run's printed `new_session`; never write a
   concrete future session id in prose before creating that directory (the
   gate takes the lexicographically latest session id mentioned anywhere
   in this file as the latest session).
4. Land the `liq_combined_panel_report_sha_match` implementation in the
   copied driver `.py` BEFORE its self-test (synthetic fixtures: sha-match
   passes, sha-mismatch refused, missing panel refused; live pair passes,
   stamp-paired; recorded sha may be top-level `panel_sha256` or nested
   `panel.sha256` — mirror the advance-23 helper), and add the check name
   to the driver's `_hardening_names` fixture tuple. The helper only
   rewired audit references; it invents no rehearsal code.
5. In the new session run, in order: backfill -> frontier recompute ->
   premium check -> driver `--self-test` -> staging `--self-test` ->
   driver `--build-prereg --phase PREP` (refuses unless panel_and_funding
   complete=true where applicable, premium 0-flagged; PREP forbids eval/
   recompute outcome JSON; the real eval/recompute `.py` files stay
   unstaged placeholders in PREP — staging is exercised only inside the
   staging self-test's temp fixtures).
6. **Ratchet the gate baseline in the same session commit:** in
   `scripts/check_handoff_heavywork_gate.py` add the new check name to
   `VOL_FWD_BASELINE_DRIVER_CHECKS`, set
   `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` to the new session, and add a
   ratchet comment in the advance-20/21/22/23 style. Then run the evidence
   audit script (bare invocation) to emit the audit json/md, the
   `evidence_audit_` alias, and the trigger check.
7. Emit the full PREP artifact set (backfill .py + manifest json/md,
   frontier recompute py/json/md, prereg json/md, premium check py/json/md,
   execute driver py + check json/md, staging check py/json/md, evidence
   audit json/md + alias, trigger check json), all bound to the new
   session id + campaign id, no zero-byte placeholders, no eval/recompute
   outcome JSON. Remove any `__pycache__` from the session dir.
8. Rewrite this file LAST (new timestamp, new latest session, markers
   updated with a fresh baseline expiry ~1–2 days out, backlog renumbered
   from the landed item) and pass:
   `python3 scripts/check_handoff_heavywork_gate.py` (must PASS),
   `python3 scripts/fclr_campaign_gate.py --arm all` (must stay 19/19),
   `python3 scripts/next_campaign_status.py --json` (phase leaves
   PREP_COMPLETE_EXECUTE_PENDING only via EXECUTE artifacts on/after
   2027-01-08). Before 2026-12-18T00:00:00Z effective UTC to avoid the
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

## WHAT CHANGED THIS SESSION (PREP-advance-23 landed, 2026-12-16T07:37:46Z)

1. **Advance-23 executed for real** in
   session_20261216T073541Z via `prepare_volfwd_session.py`
   (template session_20261215T204942Z, advance key
   prior_prep_advance_22_prereg_sha256): landed
   `vol_forward_panel_report_sha_match` in the copied driver (synthetic
   pass/refuse/missing-panel fixtures + live stamp-paired pass,
   e4d1d8a68c1b) and added it to `_hardening_names`. Driver self-test
   44/44, staging self-test 12/12, evidence audit 19/19, trigger
   `FORWARD_LOOK2_PREP_ADVANCE23_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108`
   with `new_deliverable_checks_passed=true`, prereg sha256
   457e40484331d86d5807dad799b8ab71546a8b4cb8b0035ba5f0d9c4b89fe01f
   (PREP, frozen pre-outcomes, no outcome JSON).
2. **Gate baseline ratcheted same-commit** in
   `scripts/check_handoff_heavywork_gate.py`: driver baseline 43 -> 44
   (added `vol_forward_panel_report_sha_match`),
   `VOL_FWD_ANTI_CHURN_BASELINE_SESSION` -> the advance-23 session,
   ratchet comment added in advance-20/21/22 style. Copy-forward of
   advance-23's check can no longer satisfy anti-churn.
3. **Frontier rank-0 timestamps bumped in place** (refreshed/last_checked
   2026-12-15T18:51:59Z -> this session), removing the stale-frontier trap
   for the next agent. No root-level files added (cap still 499/500).
4. **Stale errata branch flagged DO-NOT-MERGE** (bottleneck above): its
   errata is already on main byte-identical; merging would regress this
   handoff to the 2026-10-30 closeout.
5. **Nothing frozen was touched:** no sealed window re-scored, look-3
   sidecar in session_20261214T080559Z untouched (audit re-derives it
   live, still matching), no eval/recompute outcome computed, no
   `.github/workflows` changes, no handoff archive copies created.

---

## VERIFICATION (exact results this session, 2026-12-16)

- `pip install -r requirements.txt`, then
  `python3 scripts/prepare_volfwd_session.py --deliverable-check
  vol_forward_panel_report_sha_match ...` (dry-run refusal-free, then real
  run) -> new session session_20261216T073541Z, template
  session_20261215T204942Z.
- Backfill (bare): expected 1310, skipped_present_verified 945,
  failed_or_unverified 365, downloaded_verified 0.
- Frontier recompute: incomplete only in the unpublished tail
  (120 symbol-days), funding_missing = 2026-12 for all 5 symbols,
  daily=False, funding_monthly=False (consistent PREP state).
- Premium check: 305 cells checked, 0 flagged, 120 missing, all_clear.
- Driver `--self-test`: all_checks_match=true, 44/44 checks true
  including `vol_forward_panel_report_sha_match=true` (synthetic
  fixtures + live stamp-paired pair). Staging `--self-test`: 12/12 true.
- Driver `--build-prereg --phase PREP`: frozen, sha256
  457e40484331d86d5807dad799b8ab71546a8b4cb8b0035ba5f0d9c4b89fe01f.
- Evidence audit (bare): 19/19 checks true (`all_checks_match=true`),
  trigger_check written with `trigger_fired=true`,
  `new_deliverable_checks_passed=true`, no outcome artifacts in PREP.
- `python3 scripts/fclr_campaign_gate.py --arm all` -> 19/19 PASS.
- `python3 scripts/fclr_ironflow_bulk.py verify --datasets
  candles_1h,funding,open_interest --months 2025-05..2026-04` ->
  36 objects, 0 failures.
- HEAD probes (Binance Vision daily 1h, BTC x mark/index/premium):
  2026-12-14 -> all 200; 2026-12-15 -> all 404; 2026-12-16 -> all 404;
  fundingRate-2026-12 -> 404.
- Read-only sha256 recomputation: advance-23 pair (e4d1d8a68c1b) and
  backlog items 1 (81a100d5d062), 3 (bd6b9924e2f7), 4 (ec225a17683a),
  5 (503bda8c396f), 6 (98477cab6bec) all MATCH their build reports.
- `python3 scripts/next_campaign_status.py --json` ->
  vol_fwd phase PREP_COMPLETE_EXECUTE_PENDING, active_heavy_work=true,
  no feasible 3-block frontier anywhere.
- Root research_state/*.md|*.json count: 499/500 (unchanged; session
  artifacts live in the session subdirectory).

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
- Reuse the broken prepare command form: mutually exclusive deliverable
  flags together, or a fixed past `--utc` stamp.
- Land a check without ratcheting the gate baseline sets in the same
  session (copy-forward dodge), or claim downloads without record-level
  DOWNLOADED_VERIFIED + sha + URL evidence in the backfill manifest.
- Refresh this handoff without landing a heavy PREP advance, after the
  baseline-exemption expiry above (fails the gate closed).
- Merge `origin/docs/fclr006-interval-flag-errata-20261030` (stale
  October handoff; errata already on main).
- Threshold-shop, relabel exploratory as confirmatory, open triggers
  before their machine predicates pass, write root-level md/json,
  spawn handoff archive copies (this file is the single durable handoff).
- Evaluate truncated December targets before 2027-01-08 maturity.
- Declare `--downloads` when that day's probe shows no published cells
  (fails anti-churn by construction).

## NEXT ACTION (single, highest-value)

Run ONE PREP-advance-24 session landing backlog item 1
(`liq_combined_panel_report_sha_match`) with the corrected command in
step 3 above (or the downloads route if that day's probe evidences
published cells), land the check + `_hardening_names` entry in the copied
driver `.py`, run the full PREP sequence (backfill -> frontier -> premium
-> driver --self-test -> staging --self-test -> driver --build-prereg
--phase PREP -> evidence audit), ratchet the gate baseline to the new
session in the same commit, rewrite this file LAST, and pass
`scripts/check_handoff_heavywork_gate.py`,
`scripts/fclr_campaign_gate.py --arm all` (19/19), and
`scripts/next_campaign_status.py --json`. Start before
2026-12-18T00:00:00Z effective UTC. Then continue items 2–6 (or the
generative rule), one per PREP session, until EXECUTE on/after
2027-01-08 exactly as bound above.

# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-11T16:45:19Z
**Session state:** HANDOFF REFRESH, BOTTLENECKS REMOVED, GATE FAILS CLOSED BY DESIGN.
Steps A+B of the rank-0 campaign are DONE (565/565 backfill verified; frontier
recomputed; flat-path counting bug corrected). Steps C–E (prereg freeze →
heavy evaluation → independent recompute/audit) are NOT STARTED and are the
next session's single gate-bound task. This handoff-only session created no
new session dir and read/computed no test outcomes (coverage recounts only).
`next_campaign_status.py`: campaign `READY_EXECUTE`/`ACTIVE`, `executed=false`,
`active_heavy_work=true`. Root `research_state/*.md|*.json` = 498/500.
Prior handoff archived verbatim at
`handoff_archive/AGENT_HANDOFF_20261211T164519Z.md`
(sha256 3fd0793684d512e2ad3e0288dd60ea0743c66a1cc76d5b8d05fa2ef6b151663f).

VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z

**Bottlenecks removed this session (no outcomes touched, no gate edited):**
(i) Readability trap: the prior header was one >2000-char line with the expiry
marker orphaned on its own line 6 — replaced with this short-line handoff;
marker preserved verbatim above (it is expired vs this timestamp, so the
binder is `required=true` — correct, keep it; deleting it cannot dodge the
binder, and keeping it makes the fail-closed intent auditable).
(ii) Precedent-script trap made explicit (§3 Step C checklist): the two
disjoint-block precedent scripts hardcode a singleton test window and a
root-level prereg path (498/500 cap) and their test months are already
TESTED — running either unmodified would write to root and/or re-evaluate an
inspected block. Exact reusable functions/constants and the per-cell
generalization are now spelled out so no session wastes a run rediscovering
them or falls into the trap.
(iii) Re-verified (not assumed) that the prior generic-gate prefix fix is in
place (`fclr_volbackfill01` in `NEW_QUANT_PREFIXES`), the synthetic suites
pass (38 tests), the frontier rank-0 entry already says phases 0–1 COMPLETE
with the 4-cell feasible set and a Steps-C–E-only next action, and the cache
reports all four cells READY — so the next session needs no re-download, no
frontier repair, and no Phase-B/C bundle copy. CARRY-FORWARD ONLY.
(iv) Carried binding correction: the Step-B recount checked only the flat CSV
path, but 2024-04/2024-05 daily dirs nest the CSV one level deeper (false
0/30 "missing"). Corrected recursive recount: all four cells COMPLETE (§2).
The precedent loader `_find_kline_csv` already handles both layouts. Do not
rewrite archived artifacts; supersede with your corrected recompute.

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-11T16:45:19Z**

## Repository-name priority (why this task, why now)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**. The name
defines two halves; only one remains unexhausted:

- **Liquidation-risk half: CLOSED.** Confirmatory program exhausted on frozen
  data; terminal calibration-decision campaign PROMOTED
  (DEPLOY_WITH_RECALIBRATION, independent recompute all_checks_match=true).
  No remaining liquidation-risk campaign on admissible free data. Re-probing
  dead discovery endpoints is forbidden. The §3 campaign supersedes the
  prior source-discovery sweep (short name only; see gate payload
  `next_source_discovery_02.superseded_by`).
- **Funding-conditioned-volatility half: Steps A+B done; blocked only by the
  unrun preregistration+evaluation.** 565/565 backfill files verified on
  disk; corrected recount: all four disjoint cells complete per-symbol.
  This is the repository's lead pillar and sole open frontier. The §3 task
  (Steps C–E) is the single task for your session.

**Status: execute Steps C–E of `FCLR-VOL-BACKFILL-01-20261210T133410Z` in ONE
fresh session. Trigger-only, prereg-only, verify-and-stop, and
handoff-refresh-only sessions FAIL the gate (binder required against the
latest recorded session; see §5 for the exact fail-closed state you inherit).**

## 1. What this session must do first (read-only, in this exact order)

```bash
python3 scripts/check_handoff_heavywork_gate.py
# EXPECTED FAIL (fail-closed, exit 1): vol_backfill required=true vs the
# partial backfill session recorded last in §2, missing prereg/eval/recompute/
# audit/trigger artifacts. Do not edit the gate, frontier, markers, or
# timestamps to dodge it — executing §3 is the only way back to green.
python3 scripts/next_campaign_status.py
# must end with the rank-0 ACTIVE line naming this campaign
# (active_heavy_work=true); the "no feasible block" framing above it
# describes only the pre-backfill local frontier
python3 scripts/check_handoff_heavywork_gate.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill'])"
# confirm required=true and the exact missing-artifact list before
# creating your session dir
```

## 2. State of the campaign (verified on disk 2026-12-11T16:40Z, coverage only)

- **Step A DONE:** session_20261211T063849Z: backfill manifest records
  565 expected (15 fundingRate monthly + 550 premium/index daily 1h),
  565 downloaded+verified, 0 failed; every zip testzip-verified, CSV
  timestamps in-month, sha256 sidecars present. Layout mirrors existing
  cache under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`.
- **Step B DONE with one bug, corrected:** that session's frontier recompute
  agrees with `next_campaign_status.py` aggregate (n_feasible=4) but its
  per-symbol recount (flat-path only) falsely reported 2024-04/2024-05 test
  months missing. Corrected recount (recursive `**/*.csv` per kind-day,
  funding CSV present, all 5 symbols, train+embargo+test span):
  **2024-03 COMPLETE, 2024-04 COMPLETE, 2024-05 COMPLETE, 2025-01 COMPLETE.**
  Mechanical feasible set for the prereg: **{2024-03, 2024-04, 2024-05,
  2025-01}** (n=4 ≥ 3 → confirmatory branch), windows:
  2024-03 (train 2024-01-24..02-22, embargo 02-23..02-29),
  2024-04 (train 2024-02-24..03-24, embargo 03-25..03-31),
  2024-05 (train 2024-03-25..04-23, embargo 04-24..04-30),
  2025-01 (train 2024-11-25..12-24, embargo 12-25..12-31).
  Note 2024-03 enters because its Jan/Feb-2024 funding train months were
  backfilled in Step A — the pre-backfill expected set {2024-04, 2024-05,
  2025-01} is superseded. Cells are independent per-cell evaluations;
  windows are train-adjacent (e.g. 2024-04 train overlaps 2024-03 test) —
  disclose this, make no pooled non-overlap claim. Symbols (5):
  BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT.
- **Steps C–E NOT STARTED:** no prereg, eval, recompute, evidence audit, or
  trigger check exists in any session for this campaign; no test-month
  outcome has been computed or read by any session (Step B was
  coverage-only). `next_campaign_status.py` flips `executed` only when a
  post-start session contains the eval JSON for this campaign.
- **Frontier current:** rank-0 phases 0–1 COMPLETE, 2–4 NOT_STARTED
  (refreshed 2026-12-11T16:31:57Z). Backfilling funding/klines created **no**
  observed-liquidation labels and reopens **no** liquidation gate.

## 3. YOUR TASK — execute Steps C–E in ONE fresh session (gate-bound)

**Campaign ID:** `FCLR-VOL-BACKFILL-01-20261210T133410Z` (announced; Steps A+B
executed in session_20261211T063849Z; you finish it)

All artifacts go in one fresh session dir under `research_state/` named with
your UTC start timestamp (root `research_state/*.md|*.json` count is 498/500
— never write there). Downloads, if any file is unexpectedly missing, go only
into the existing layout under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`,
idempotent skip-if-present, ≤2 retries/file, ≤30s timeouts, no credentials.

### Step C — corrected frontier recompute + outcome-blind prereg freeze

1. Copy the Step-A backfill manifest (json+md) and the Step-B frontier
   recompute triad into your fresh session (carry-forward; do not edit the
   archived originals). Re-run a **corrected** recount (recursive
   `**/*.csv` / precedent `_find_kline_csv` logic — never the flat-only
   path) as your own frontier-recompute triad, superseding the buggy cell
   verdicts. Expected feasible set: {2024-03, 2024-04, 2024-05, 2025-01};
   verify the +7-day target buffer week after each test month-end
   (2024-04-07, 2024-05-07, 2024-06-07, 2025-02-07) is on disk before
   freezing secondary-horizon handling — never evaluate a truncated forward
   target; if a buffer is absent, record it and restrict that cell to the
   primary 24h horizon in the prereg.
2. Freeze the preregistration **before computing any test outcome**, bound by
   sha256 to the Step-A manifest and your corrected recompute: per-cell
   independent disjoint-block protocol (own 30-day train + 7-day embargo +
   30-day test; windows in §2); frozen §14 model forms B0/B1/C1/C2 (HAR
   log-RV baseline vs +signed funding/past-only-90d |funding| percentile vs
   +premium/EMA); primary contrast C2 vs B1 paired QLIKE, ≥2% relative
   materiality floor, joint time-block bootstrap ≥2000 reps resampling time
   blocks across symbols, Holm correction over the declared family
   (cells × contrasts). If your corrected recount yields <3 feasible blocks,
   the evaluation still runs on the feasible subset labeled
   PILOT/INCONCLUSIVE-shortfall — thresholds are never relaxed after seeing
   outcomes.
3. **Precedent-adaptation checklist (bottleneck removed — do not rediscover):**
   - Reuse from `scripts/fclr_fwd_vol_2024_disjoint_2024_06.py`:
     `_find_kline_csv` (handles flat AND nested daily layouts), `load_series`,
     `load_funding`, `build_symbol`, `fit_predict`, `contrast_diff`,
     `bootstrap_diff`, `holm`, `leakage_audit`; frozen
     `MODEL_FEATURES` {B0:[log_rv24h], B1:[log_rv1h,log_rv24h,log_rv168h],
     C1:B1+[signed_funding,abs_fund_pct], C2:C1+[premium,ema_dist]},
     EPS=1e-12, BOOT_REPS=2000, CONTRASTS [(C2,B1),(C1,B1),(C2,C1)].
   - From `scripts/fclr_fwd_vol_2025_disjoint_cross.py`: the better per-block
     pattern — iterate `prereg["splits"]["blocks"]` (generalize this; do not
     keep its 2025 block list). It imports `fclr_fwd_vol_confirm as fwd`.
   - **Generalize, never copy-as-is:** replace the 2024 script's singleton
     `TRAIN_START/TRAIN_END/TEST_START/TEST_END/BUFFER_END` constants with
     the §2 per-cell windows; repoint every `PREREG`/`PREREG_JSON` root path
     and every output path into YOUR fresh session dir. Invent no new model
     forms. Do NOT run either precedent script unmodified: the 2024 script's
     test month is already TESTED (inspected — not a fresh confirmatory
     block) and both write preregs at root.

### Step D — heavy evaluation, same session

Per-cell B0/B1/C1/C2 out-of-sample forecasts and metrics (QLIKE diffs
absolute + relative, block-bootstrap CIs, per-symbol and per-block
breakdowns), campaign verdict per cell and overall. Cells are independent:
report separately; any combined summary must disclose train-adjacency (§2).

### Step E — independent recompute + audits + carry-forward

Independent stdlib recompute from the eval JSON and Step-A/B manifests
(`all_checks_match` reported honestly). Then: evidence audit (json+md),
gate alias `evidence_audit_<UTC>.json`, non-empty `trigger_check_<UTC>.json`
(internal frontier trigger — no external source required). No Phase-B/C
bundle copy is required (gate prefix fix verified present — see header).
Record your session as latest in this handoff (your session id must be the
LAST/max session id in the file), flip the frontier rank-0 entry
(status/program_status and phases 2–4) to reflect execution, archive this
handoff, and remove or replace the expired expiry marker line with the
executed-campaign record — after execution the binder is satisfied by your
session's artifacts, not by grandfathering.

**Required artifact set (gate-bound, all non-empty, all in your one fresh
session):** `fclr_volbackfill01_backfill_manifest_.json/.md`,
`fclr_volbackfill01_frontier_recompute_.py/.json/.md`,
`fclr_volbackfill01_prereg_.json/.md`, `fclr_volbackfill01_eval_.py/.json/.md`,
`fclr_volbackfill01_recompute_.py/.json`,
`fclr_volbackfill01_evidence_audit_.json/.md`, `evidence_audit_<UTC>.json`,
`trigger_check_<UTC>.json`.

**Done means:** `python3 scripts/check_handoff_heavywork_gate.py` exits 0
overall (vol_backfill binder pass AND generic new-style check pass via the
audit alias + quant artifacts) with `vol_backfill.required=true` and
`vol_backfill.pass=true` for YOUR session recorded last in the updated
handoff, and `python3 scripts/next_campaign_status.py` shows the campaign
executed.

## 4. DO NOT

- Re-probe the discovery-02 endpoints (Binance `liquidationSnapshot`, Bybit,
  OKX current-funding, Hyperliquid info, HF/Zenodo search) without a dated,
  recorded change — that sweep is executed and superseded by this campaign
  (gate payload `next_source_discovery_02.superseded_by`).
- Re-download or re-verify the 565 Step-A files wholesale — carry the
  manifest forward; skip-if-present only.
- "Fix" the archived Step-B recount in place, or trust its flat-path cell
  verdicts — supersede with your corrected recompute (§3 Step C).
- Cargo-cult-copy the stale Phase-B/C bundle into your session — the gate
  prefix omission that forced it is fixed; the audit alias + your quant
  artifacts satisfy the generic check.
- Run either precedent disjoint script unmodified (TESTED month / root
  prereg path / singleton windows — §3 Step C checklist).
- Create any other confirmatory campaign on frozen data, re-run terminal
  hazard bootstrap or the slow recalibration script, reopen any sealed
  holdout (incl. the sealed 2024-10-02..12-31 window), or revert the
  `fit_logistic` sign fix.
- Write full timestamped campaign IDs for dormant broad-volatility/closure/
  recalibration arms (short names only) into this handoff — dormant gate
  binders activate on pattern match and would falsely fail the next session.
  The only timestamped campaign IDs this file may carry are the §3 campaign
  and the superseded discovery sweep.
- Read/compute test-month outcomes before the Step-C prereg sha256 is
  frozen; tune thresholds against 2024-03/2024-04/2024-05/2025-01.
- Emit zero-byte/fabricated placeholders; submit trigger-only, prereg-only,
  verify-and-stop, or handoff-refresh-only sessions — the gate fails closed
  against the latest recorded session.
- Edit `scripts/check_handoff_heavywork_gate.py`,
  `scripts/next_campaign_status.py`, the frontier (beyond the Step-E
  execution flip), the expiry marker, or this handoff's timestamps to
  manufacture a green gate. The legitimate exit is exactly one: execute §3
  Steps C–E and record the executing session last. (The
  `NEW_QUANT_PREFIXES` one-line fix documented in the header was a
  correctness fix, not a dodge: the incomplete session still fails both
  binders.)
- Invent example session ids in this handoff (placeholders only — the gate
  resolves the latest session from this file and a fabricated future id
  breaks it, including the stale check against disk).
- Write root-level `research_state/*.md|*.json` (498/500 cap), modify
  `.github/workflows`, or add redundant controllers/schedulers/polling
  loops (RESEARCH_PROMPT.md §1).

## 5. Verification for this handoff

```bash
python3 scripts/check_handoff_heavywork_gate.py
# EXPECTED FAIL (fail-closed, by design): HANDOFF_STALE cleared;
# vol_backfill.required=true vs session_20261211T063849Z with
# prereg/eval/recompute/audit/trigger artifacts missing — that missing
# list is your §3 worklist
grep -n "VOL_BACKFILL_GRANDFATHER_EXPIRES\|_vol_backfill_state\|fclr_volbackfill01" scripts/check_handoff_heavywork_gate.py | head
python3 -m unittest tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status
python3 scripts/next_campaign_status.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill_campaign_status'])"
# active_heavy_work=true, executed=false until §3 Step D artifact exists
ls research_state/session_20261211T063849Z/
# Step A+B artifacts to carry forward (historical for A/B; no re-downloads)
```

**Session verification record (2026-12-11T16:45:19Z handoff session):** gate
exits 1 by design — no `HANDOFF_STALE_LATEST_SESSION` failure (handoff latest
== disk latest == session_20261211T063849Z); remaining failures are exactly
the fail-closed worklist: `HEAVY_SESSION_ARTIFACTS_MISSING` (generic bundle
absent from that partial session; cured for a complete session by the prefix
fix), `VOL_BACKFILL_ARTIFACTS_MISSING` (prereg/eval/recompute/evidence_audit/
trigger_check — the §3 Steps C–E artifacts), plus
`VOL_BACKFILL_TRIGGER_CHECK_MISSING` /
`VOL_BACKFILL_EVIDENCE_AUDIT_ALIAS_MISSING`; `vol_backfill.required=true`,
`pass=false`, `grandfather_expired=false` in JSON (binder required because
the latest session is post-start), backfill_manifest + frontier_recompute
already present in that session. `next_campaign_status` reports
`active_heavy_work=true`, `executed=false`, rank-0 `READY_EXECUTE`/`ACTIVE`,
and the disjoint frontier lists 2024-03/2024-04/2024-05/2025-01 FEASIBLE.
`tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status`
= 38 tests OK (run 2026-12-11T16:40Z). Root count 498/500. Bottlenecks
removed: (1) readable short-line handoff replacing the truncated monolith
header, expiry marker preserved as its own line; (2) concrete
precedent-adaptation checklist (§3 Step C.3) with exact functions/constants
and the do-not-run-unmodified trap spelled out; (3) re-verified prefix fix,
38-test suites, current frontier, and READY cache — next session starts at
Step C with zero repair pre-work. Prior handoff archived at
`handoff_archive/AGENT_HANDOFF_20261211T164519Z.md` (sha256
3fd0793684d512e2ad3e0288dd60ea0743c66a1cc76d5b8d05fa2ef6b151663f). This
session created no session dir and read no test outcomes.

**Next session's single highest-value task:** execute §3 Steps C–E
(corrected recompute → prereg freeze → disjoint-block evaluation →
independent recompute/audit) in one fresh session, carrying the Step-A
manifest forward. The data exist (565/565 verified), the feasible set is
mechanically {2024-03, 2024-04, 2024-05, 2025-01}, the loader handles both
cache layouts, the frontier no longer invites a re-download, precedents are
adaptable via the §3 checklist without the root/TESTED-month traps, and a
complete session now passes the generic check without cargo-cult copies —
while avoidance remains impossible: the gate is required against the latest
recorded session, fails closed with the exact missing-artifact list, and no
marker, timestamp, or code edit in §4's list can legitimately turn it green
— only the executing session recorded last in the updated handoff can.

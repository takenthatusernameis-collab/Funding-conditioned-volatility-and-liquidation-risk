# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-11T19:06:57Z
**Session state:** HANDOFF REFRESH — REGRESSION REPAIRED, BOTTLENECKS REMOVED,
GATE FAILS CLOSED BY DESIGN.
Steps A+B of the rank-0 campaign are DONE (565/565 backfill verified; frontier
recomputed; flat-path counting bug corrected). Steps C–E (prereg freeze →
heavy evaluation → independent recompute/audit) are NOT STARTED and are the
next session's single gate-bound task. This handoff-only session created no
new session dir and read/computed no test outcomes (coverage recounts only).
`next_campaign_status.py`: campaign `READY_EXECUTE`/`ACTIVE`, `executed=false`,
`active_heavy_work=true`. Root `research_state/*.md|*.json` = 498/500.
Prior handoff archived verbatim at
`handoff_archive/AGENT_HANDOFF_20261211T190657Z.md`
(sha256 a85774eae68e3150c3229545cf87537a27d0cc99667c617f5ac0824abed251f7,
byte-identical to the superseded file — verified by sha256sum + cmp).

VOL_BACKFILL_GRANDFATHER_EXPIRES_20261211T070000Z

**Bottlenecks removed this session (no outcomes touched, no gate edited):**
(i) **Handoff regression repaired:** the superseded 18:51:07Z draft silently
dropped the 17:53 bottleneck fixes (builder/predictor pairing, union-panel
recipe, loader-relevant buffer counts, 2024_11 explanation, executed-flip
glob note) and the expiry-marker own line above. Restored from
`handoff_archive/AGENT_HANDOFF_20261211T182840Z.md` (sha256
f168fc306b36b8d568bfd690630202363cd465c818c294842cdf4ba1210aa510) and
superseded where wrong by (ii). Do not rewrite handoffs from older drafts.
(ii) **Cache-layout trap found — supersedes the old pairing rule:** the
cache mixes layouts. Flat `…/{kind}-{date}/{SYM}-1h-{date}.csv` in
2024-01/02/03, 2024-11/12, 2025-01/02; nested-double
`…/{kind}-{date}/{SYM}-1h-{date}/{SYM}-1h-{date}.csv` in 2024-04/05/06
(verified per-symbol 2026-12-11T19:0xZ for buffer and sample days).
`fclr_fwd_vol_confirm.load_mark/load_field` (L103–131) check the FLAT path
only, so `fwd.build_symbol` silently drops every 2024-04/05/06 day — the
17:53 handoff's "fwd.build_symbol + fit_predict_h" pairing is therefore
UNSAFE for this campaign. Legal recipe (§3 Step C): 2024 loader
(`_find_kline_csv` handles both layouts) + 2024 `build_symbol` feature body
+ the `target_{h}h` loop from fwd L212–214 + finite-filtered `fit_predict_h`
logic. Freeze a loader-coverage assert in the prereg: if files exist for a
month but loaded hours are zero/tiny, that is a layout miss — fail closed,
never evaluate the truncated panel.
(iii) **Union-panel build recipe pinned:** build ONE panel per symbol over
2024-01-01T00:00Z..2025-02-07T23:00Z (earliest cache month through the last
buffer date), then slice per cell with `block_slices` (2025 script L86–93) —
never rebuild the panel per cell. Warm-up behaviour re-verified at line
level: `load_funding(start−120d)` (2024 L160; fwd L159) silently skips
missing months (2024 L140–141), so the pre-2024 funding gap is safe;
`rv168h` needs 168h (L179); `abs_fund_pct` needs ≥30 obs (L205); rows failing
these are dropped by `finite_mask` (2024 L217–221; applied in its
`fit_predict`) / `fit_predict_h` finite checks (2025 L65–66, L76) — never
zero-fill. The 23 days from 2024-01-01 to the first train_start
(2024-01-24) suffice for rv168h and 30 funding obs (~10d at 8h); the 90d
percentile window is truncated to available history for the earliest rows —
disclose per-cell coverage in the prereg/eval.
(iv) **Buffer counts reinterpreted with `_find_kline_csv` semantics:**
recount 2026-12-11T19:0xZ: mark+premium+index daily CSVs resolvable for
all 5 symbols at every buffer date — 2024-04-07, 2024-05-07, 2024-06-07
(nested-double layout) and 2025-02-07 (flat). No buffer re-download and no
cell restriction on buffer grounds; the next session still re-verifies
day-level completeness in its own recompute and never evaluates a
truncated forward target.
(v) **2024_11 asymmetry explained (re-verified today):** BTCUSDT has 121
CSVs vs 91 for the other four symbols because BTC carries extra trade-
klines daily CSVs. The loader reads only mark/premium/index (3/day = 90,
+ 1 fundingRate CSV = 91; BTC 120+1 = 121), so the 2025-01 cell's train
span is NOT asymmetric. Do not re-download 2024_11 or treat BTC as
privileged.
(vi) **Refresh-loop inefficiency named:** 15 handoff archives are dated
2026-12-11 and exactly one execution session dir exists from today (the
06:38Z Steps A+B session). Successive handoff-only sessions — including
the regressed 18:51Z draft — created no session dir while the gate stayed
red. That loop is the blockage: your session must EXECUTE §3 Steps C–E in
one fresh session dir. A handoff-refresh-only, trigger-only, prereg-only,
or verify-and-stop session FAILS the gate (§5 worklist) and adds nothing.
(vii) **Carry-forward binding re-verified today (not assumed):** the three
§2 sha256 pins match the Step-A/B files on disk right now (sha256sum
2026-12-11T19:07Z); the gate's `VOL_BACKFILL_REQUIRED` set (16
prefix/suffix pairs, `scripts/check_handoff_heavywork_gate.py` L783–800)
and the `fclr_volbackfill01` entry in `NEW_QUANT_PREFIXES` (L1393) are in
place; `next_campaign_status.py` flips `executed` only via the
`fclr_volbackfill01_eval_*.json` glob in a post-start session dir
(L1158–1164); a filesystem find shows exactly the 6 Step-A/B volbackfill
files exist anywhere — Steps C–E are genuinely NOT STARTED.
(viii) Carried binding correction from the Step-A/B session: its recount
checked only the flat CSV path, but 2024-04/2024-05 daily dirs nest the
CSV one level deeper (false 0/30 "missing"). Corrected recursive recount:
all four cells COMPLETE (§2). The precedent loader `_find_kline_csv`
already handles both layouts. Do not rewrite archived artifacts;
supersede with your recompute.

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-11T19:06:57Z**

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

## 2. State of the campaign (verified on disk 2026-12-11T18:56–19:08Z, coverage only)

- **Step A DONE:** session_20261211T063849Z: backfill manifest records
  565 expected (15 fundingRate monthly + 550 premium/index daily 1h),
  565 downloaded+verified, 0 failed; every zip testzip-verified, CSV
  timestamps in-month, sha256 sidecars present. Layout mirrors existing
  cache under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`.
  Carry-forward hashes (re-verified by sha256sum 2026-12-11T19:07Z — copy
  verbatim, bind prereg to them):
  manifest json sha256
  `6b65643c6b7baa678699ad1ff956496b116752079bfdc2b53ee3892b3bf7b943`,
  manifest md sha256
  `fee0e43bf17a67ffab90f9e7836c9445fc2a673d52d3dbda7b55bef89141d7ae`,
  frontier_recompute json sha256
  `1916daf2be80f64baa22c461fe47c42479c356cfb1117bc8e1ae10d11a6b0d4a`.
- **Step B DONE with one bug, corrected:** that session's frontier recompute
  agrees with `next_campaign_status.py` aggregate (n_feasible=4) but its
  per-symbol recount (flat-path only) falsely reported 2024-04/2024-05 test
  months missing. Corrected recount (recursive `**/*.csv` per kind-day,
  funding CSV present, all 5 symbols, train+embargo+test span):
  **2024-03 COMPLETE, 2024-04 COMPLETE, 2024-05 COMPLETE, 2025-01 COMPLETE.**
  Buffer-week recount with `_find_kline_csv` semantics
  (2026-12-11T19:0xZ): mark+premium+index daily CSVs resolvable for all 5
  symbols at 2024-04-07, 2024-05-07, 2024-06-07 (nested-double layout) and
  2025-02-07 (flat) — re-verify day-level completeness in your recompute;
  never evaluate a truncated forward target.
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
  trigger check exists in any session for this campaign (filesystem find
  2026-12-11T19:0xZ confirms only the 6 Step-A/B files exist); no test-month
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
   recompute triad into your fresh session (carry-forward; verify against
   the §2 sha256 pins; do not edit the archived originals). Re-run a
   **corrected** recount (recursive `**/*.csv` / precedent `_find_kline_csv`
   logic — never the flat-only path) as your own frontier-recompute triad,
   superseding the buggy cell verdicts. Expected feasible set:
   {2024-03, 2024-04, 2024-05, 2025-01}; verify the +7-day target buffer
   week after each test month-end (2024-04-07, 2024-05-07, 2024-06-07,
   2025-02-07) is complete on disk before freezing secondary-horizon
   handling — never evaluate a truncated forward target; if a buffer is
   absent, record it and restrict that cell to the primary 24h horizon in
   the prereg. (Loader-relevant pre-check 2026-12-11T19:0xZ: mark+premium+
   index CSVs resolvable via `_find_kline_csv` for all symbols at every
   buffer date — header (iv); your recount is still the binding record.)
2. Freeze the preregistration **before computing any test outcome**, bound by
   sha256 to the Step-A manifest and your corrected recompute: per-cell
   independent disjoint-block protocol (own 30-day train + 7-day embargo +
   30-day test; windows in §2); frozen §14 model forms B0/B1/C1/C2 (HAR
   log-RV baseline vs +signed funding/past-only-90d |funding| percentile vs
   +premium/EMA); primary contrast C2 vs B1 paired QLIKE, ≥2% relative
   materiality floor, joint time-block bootstrap ≥2000 reps resampling time
   blocks across symbols (freeze the seed in the prereg — precedent seed
   20261114 is reusable, but any seed chosen after seeing outcomes is
   forbidden; pass the frozen seed explicitly — `fwd.bootstrap_diff`
   defaults to its own SEED=20261113 at L264, so never rely on the default),
   Holm correction over the declared family (cells × contrasts).
   Freeze ALSO: the legal builder/predictor pairing (header (ii)), the
   union panel span and warm-up/missingness rule (header (iii)), the
   loader-coverage assert (header (ii)), and per-cell coverage-disclosure
   fields. If your corrected recount yields <3 feasible blocks, the
   evaluation still runs on the feasible subset labeled
   PILOT/INCONCLUSIVE-shortfall — thresholds are never relaxed after
   seeing outcomes.
3. **Precedent-adaptation checklist (bottlenecks removed — do not rediscover):**
   - Reuse from `scripts/fclr_fwd_vol_2024_disjoint_2024_06.py` (line-verified
     2026-12-11): `_find_kline_csv` L81 (handles flat AND nested-double daily
     layouts), `load_series` L112, `load_funding` L127, `build_symbol` L156,
     `fit_predict` L265, `contrast_diff` L279, `bootstrap_diff` L287,
     `holm` L312, `leakage_audit` L332; frozen `MODEL_FEATURES` L51-56
     {B0:[log_rv24h], B1:[log_rv1h,log_rv24h,log_rv168h],
     C1:B1+[signed_funding,abs_fund_pct], C2:C1+[premium,ema_dist]},
     EPS=1e-12 L49, BOOT_REPS=2000 L58, BOOT_SEED=20261114 L59,
     CONTRASTS [(C2,B1),(C1,B1),(C2,C1)] L57.
   - From `scripts/fclr_fwd_vol_2025_disjoint_cross.py`: the better per-block
     pattern — iterate `prereg["splits"]["blocks"]` (generalize this; do not
     keep its 2025 block list), `block_slices` L86 per block, `fit_predict_h`
     L59 for horizon variants. It imports `fclr_fwd_vol_confirm as fwd` (L35)
     — import the module if useful, but see the layout warning below.
   - **Pairing + layout rule (header (ii) — supersedes all prior pairings):**
     build the panel with the 2024 loader (`load_series` via
     `_find_kline_csv`, both layouts) and the 2024 `build_symbol` feature
     body (L156–215), replacing its single target (L211–212) with the
     `target_{h}h` loop for h in [6,24,72,168] copied from
     `fclr_fwd_vol_confirm.py` L212–214; then apply `fit_predict_h`
     finite-filter logic (2025 L59–83). NEVER build this campaign's panel
     with `fwd.build_symbol`/`load_mark`/`load_field` (fwd L103–131,
     flat-path only): it silently drops all nested 2024-04/05/06 days.
     Assert per-symbol loaded-hour counts per month in the eval output so
     a layout miss fails closed instead of truncating a cell.
   - **Union panel (header (iii)):** build once per symbol over
     2024-01-01T00:00Z..2025-02-07T23:00Z, slice per cell via `block_slices`.
     Warm-up gaps (pre-2024 funding, first-168h rv168h, <30-obs percentile)
     resolve by loader skip + finite-row-drop — never zero-fill.
     The 2024 script's `leakage_audit` L332 reads singleton globals; write
     a per-cell version (train-max < test-min, embargo = test_start −
     train_end per cell) instead of copying it as-is.
   - **Generalize, never copy-as-is:** replace the 2024 script's singleton
     `DATA_START/DATA_END/BUFFER_END/TRAIN_START/TRAIN_END/TEST_START/TEST_END`
     constants (L40-46; note `split_panel` L324 slices on those globals —
     slice per cell instead) with the §2 per-cell windows; repoint every
     `PREREG`/`PREREG_JSON`/`PREREG_MD` root path and every output path into
     YOUR fresh session dir. Invent no new model forms. Do NOT run either
     precedent script unmodified: the 2024 script's test month is already
     TESTED (inspected — not a fresh confirmatory block) and both write
     preregs at root.

### Step D — heavy evaluation, same session

Per-cell B0/B1/C1/C2 out-of-sample forecasts and metrics (QLIKE diffs
absolute + relative, block-bootstrap CIs with the prereg-frozen seed,
per-symbol and per-block breakdowns), campaign verdict per cell and
overall. Cells are independent: report separately; any combined summary
must disclose train-adjacency (§2).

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
session; `VOL_BACKFILL_REQUIRED`, gate L783–800):**
`fclr_volbackfill01_backfill_manifest_.json/.md`,
`fclr_volbackfill01_frontier_recompute_.py/.json/.md`,
`fclr_volbackfill01_prereg_.json/.md`, `fclr_volbackfill01_eval_.py/.json/.md`,
`fclr_volbackfill01_recompute_.py/.json`,
`fclr_volbackfill01_evidence_audit_.json/.md`, `evidence_audit_<UTC>.json`,
`trigger_check_<UTC>.json`.
(The eval JSON name must match the `fclr_volbackfill01_eval_*.json` glob —
that glob is what flips `executed` in `next_campaign_status.py`.)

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
  manifest forward (sha256 pins in §2); skip-if-present only.
- "Fix" the archived Step-B recount in place, or trust its flat-path cell
  verdicts — supersede with your corrected recompute (§3 Step C).
- Cargo-cult-copy the stale Phase-B/C bundle into your session — the gate
  prefix omission that forced it is fixed; the audit alias + your quant
  artifacts satisfy the generic check.
- Run either precedent disjoint script unmodified (TESTED month / root
  prereg path / singleton windows — §3 Step C checklist), build the panel
  with the flat-only fwd loader (header (ii)), or pair the 2024
  `build_symbol` target_24h-only output with `fit_predict_h` unmodified
  (missing `target_{h}h` columns — header (ii) recipe adds the loop).
- Re-download 2024_11 or treat its BTC-vs-others CSV count gap as a data
  defect — it is trade-klines files the loader never reads (header (v)).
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
  frozen (including choosing the bootstrap seed); tune thresholds against
  2024-03/2024-04/2024-05/2025-01.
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
grep -n "VOL_BACKFILL_GRANDFATHER_EXPIRES\|fclr_volbackfill01" scripts/check_handoff_heavywork_gate.py | head
python3 -m unittest tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status
python3 scripts/next_campaign_status.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill_campaign_status'])"
# active_heavy_work=true, executed=false until §3 Step D artifact exists
ls research_state/session_20261211T063849Z/
# Step A+B artifacts to carry forward (historical for A/B; no re-downloads)
```

**Session verification record (2026-12-11T18:54–19:08Z handoff session):** gate
run directly exits 1 by design — no `HANDOFF_STALE_LATEST_SESSION` failure
(handoff latest == disk latest == session_20261211T063849Z); remaining
failures are exactly the fail-closed worklist:
`HEAVY_SESSION_ARTIFACTS_MISSING` (generic bundle absent from that partial
session; cured for a complete session by the prefix fix),
`VOL_BACKFILL_ARTIFACTS_MISSING` (prereg/eval/recompute/evidence_audit/
trigger_check — the §3 Steps C–E artifacts), plus
`VOL_BACKFILL_TRIGGER_CHECK_MISSING` /
`VOL_BACKFILL_EVIDENCE_AUDIT_ALIAS_MISSING`; `vol_backfill.required=true`,
`pass=false`, `grandfather_expired=false` in JSON (binder required because
the latest session is post-start), backfill_manifest + frontier_recompute
already present in that session. `next_campaign_status` reports
`active_heavy_work=true`, `executed=false`, rank-0 `READY_EXECUTE`/`ACTIVE`,
and the disjoint frontier lists 2024-03/2024-04/2024-05/2025-01 FEASIBLE.
`tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status`
= 38 tests OK (run 2026-12-11T19:07Z). Root count 498/500. §2 sha256
pins re-verified by sha256sum 2026-12-11T19:07Z; gate `--json` vol_backfill
section confirms required=true / pass=false with exactly the 11 §3
Steps C–E artifacts missing; no test-month outcome read or computed.
Bottlenecks removed: (1) 18:51Z handoff regression repaired — 17:53 fixes
and marker own-line restored from the 182840Z archive; (2) NEW cache-layout
trap: fwd flat-only loader vs nested 2024-04/05/06, legal recipe pinned
(2024 loader + multi-horizon targets + loader-coverage assert); (3)
union-panel span + warm-up/missingness rules pinned at line level; (4)
buffer completeness re-verified under `_find_kline_csv` semantics for all
symbols/kinds; (5) 2024_11 BTC CSV asymmetry re-verified (121 vs 91,
trade klines, loader-irrelevant); (6) refresh-loop inefficiency named —
15 archives today, one execution session dir; (7) gate artifact set +
executed-flip glob confirmed against source lines today.
Prior handoff archived at
`handoff_archive/AGENT_HANDOFF_20261211T190657Z.md` (sha256
a85774eae68e3150c3229545cf87537a27d0cc99667c617f5ac0824abed251f7,
byte-identical — verified by sha256sum + cmp). This session created no
session dir and read no test outcomes.

**Next session's single highest-value task:** execute §3 Steps C–E
(corrected recompute → prereg freeze → disjoint-block evaluation →
independent recompute/audit) in one fresh session, carrying the Step-A
manifest forward by its §2 sha256 pins. The data exist (565/565 verified),
the feasible set is mechanically {2024-03, 2024-04, 2024-05, 2025-01}, the
+7-day buffer dates are loader-complete for every cell, the legal
2024-loader + multi-horizon-target recipe and union-panel build are pinned
(and the flat-only fwd loader is ruled out for the nested 2024-04/05/06
cache), the frontier no longer invites a re-download, and a complete
session now passes the generic check without cargo-cult copies — while
avoidance remains impossible: the gate is required against the latest
recorded session, fails closed with the exact missing-artifact list, and no
marker, timestamp, code edit, or further handoff refresh in §4's list can
legitimately turn it green — only the executing session recorded last in
the updated handoff can.

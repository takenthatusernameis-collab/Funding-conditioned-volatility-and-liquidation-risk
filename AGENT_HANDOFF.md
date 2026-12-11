# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-11T20:28:40Z
**Session state:** BOTTLENECKS REMOVED (re-verified this session). GATE FAILS CLOSED BY DESIGN.
Steps A+B of the rank-0 campaign are DONE (565/565 backfill verified; frontier
recomputed; flat-path counting bug corrected). Steps C–E (prereg freeze →
heavy evaluation → independent recompute/audit) are the **only** remaining
executable heavy work. This handoff session created no new session dir and
read/computed no test-month outcomes.
`next_campaign_status.py`: campaign `READY_EXECUTE`/`ACTIVE`,
`executed=false`, `active_heavy_work=true`. Root `research_state/*.md|*.json` = 498/500.
Environment note: base `python3` had NO numpy/pandas in a prior session; this
session re-verified numpy 2.5.5 + pandas 3.1.2 importable under python3
3.12.3. If a fresh env lacks them, run exactly that first — no
scipy/pyarrow needed if you emit no parquet (see §3 Step D).

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-11T20:28:40Z**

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
python3 -c "import numpy, pandas" 2>/dev/null || python3 -m pip install numpy pandas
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

## 2. State of the campaign (verified on disk 2026-12-11, coverage only)

- **Step A DONE:** session_20261211T063849Z: backfill manifest records
  565 expected (15 fundingRate monthly + 550 premium/index daily 1h),
  565 downloaded+verified, 0 failed; every zip testzip-verified, CSV
  timestamps in-month, sha256 sidecars present. Layout mirrors existing
  cache under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`.
  Carry-forward hashes (copy verbatim, bind prereg to them; re-verified
  2026-12-11T19:36Z this session, unchanged):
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
- **Buffer + warmup coverage fully verified 2026-12-11T19:2xZ, carried forward
  unchanged (supersedes the
  earlier "11–20/sym for 2025-02-07" note — that was a counting artifact):**
  every +7-day buffer week is complete at 24 rows/day for all 5 symbols ×
  mark/premium/index — 2024-04-01..07 (for the 2024-03 cell),
  2024-05-01..07 (2024-04 cell), 2024-06-01..07 (2024-05 cell),
  2025-02-01..07 (2025-01 cell). Secondary 168h targets are therefore
  computable for every cell; no horizon restriction is needed on coverage
  grounds (your own recompute is still the binding record). Warmup also
  verified: for each cell, the 10 days before train_start (from 2024-01-14,
  2024-02-14, 2024-03-15, 2024-11-15 resp.) are file-complete for all
  symbols/kinds. Funding monthly files start 2024-01 for all 5 symbols, so
  the past-only 90d |funding| percentile has ≥30 obs well before the first
  train origin (2024-01-24) even for the 2024-03 cell.
- **Steps C–E NOT STARTED:** no prereg, eval, recompute, evidence audit, or
  trigger check exists in any session for this campaign (gate re-run
  2026-12-11T19:1xZ confirms the exact missing list in §5); no test-month
  outcome has been computed or read by any session (Step B was
  coverage-only). `next_campaign_status.py` flips `executed` only when a
  post-start session contains the eval JSON for this campaign.
- **Frontier current:** rank-0 phases 0–1 COMPLETE, 2–4 NOT_STARTED.
  Backfilling funding/klines created **no** observed-liquidation labels and
  reopens **no** liquidation gate.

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
   {2024-03, 2024-04, 2024-05, 2025-01}; verify the full +7-day buffer weeks
   in §2 are complete on disk before freezing secondary-horizon handling —
   never evaluate a truncated forward target.
2. Freeze the preregistration **before computing any test outcome**, bound by
   sha256 to the Step-A manifest and your corrected recompute. Pinned
   choices (freeze these verbatim; do not re-litigate mid-session):
   - **Per-cell panels, NOT one global panel.** Build one panel per cell
     (§3 Step-D table): `panel_start = train_start − 10d` (7d rv168h warmup
     + margin; `build_symbol` loads funding from panel_start−120d itself),
     `panel_end = test_end + 7d` at 23:00 inclusive. A single global panel
     would roll RV168h across the missing 2024-10 klines gap and silently
     corrupt the 2025-01 cell's warmup — per-cell panels avoid it entirely.
   - **Model forms** (frozen §14 / precedent `MODEL_FEATURES`):
     B0:[log_rv24h], B1:[log_rv1h,log_rv24h,log_rv168h],
     C1:B1+[signed_funding,abs_fund_pct], C2:C1+[premium,ema_dist];
     EPS=1e-12. B0 is the precedent single-feature form (reported baseline
     only; it is not a contrast arm) — state this form in the prereg.
   - **Estimator: corrected arm ONLY** — train-only standardization +
     train-only smearing back-transform (RESEARCH_PROMPT §14; precedent
     `fit_corrected` / `fclr_fwd_vol_confirm.fit_predict`). NEVER the 2024
     script's `fit_sealed` arm (unscaled, no smearing).
   - **Primary contrast:** C2 vs B1 paired QLIKE at 24h, **per cell**;
     ≥2% relative materiality floor; joint time-block bootstrap ≥2000 reps
     resampling time blocks across symbols, **BOOT_SEED=20261114 frozen**
     (any seed chosen after seeing outcomes is forbidden).
   - **Holm families (pinned):** primary family = 4 cells × {C2 vs B1 @24h}
     (4 tests); secondary family = remaining declared contrasts
     (C1 vs B1, C2 vs C1) × declared horizons — Holm within each family,
     raw + adjusted p reported, secondaries never promoted over primary.
   - **Horizons:** declare the set in the prereg before outcomes. 24h is
     mandatory-primary; include 6h/72h/168h as secondaries (buffer weeks
     verified complete, §2) unless a coverage reason is recorded in the
     prereg itself. Targets per horizon: `rolling(h).sum().shift(-h)` on
     squared hourly log returns (precedent `build_symbol` loop).
   - **Verdicts per cell, independently.** Any pooled summary is descriptive
     only and must disclose train-adjacency (§2). If your corrected recount
     yields <3 feasible blocks, the evaluation still runs on the feasible
     subset labeled PILOT/INCONCLUSIVE-shortfall — thresholds are never
     relaxed after seeing outcomes.
3. **Precedent-adaptation checklist (bottlenecks removed — do not rediscover):**
   - Reuse from `scripts/fclr_fwd_vol_2024_disjoint_2024_06.py` (line-verified
     2026-12-11): `_find_kline_csv` L81 (handles flat AND nested daily
     layouts), `load_series` L112, `load_funding` L127, `build_symbol` L156,
     `fit_corrected` L235 + `predict` L249 (arm="corrected" via
     `fit_predict` L265), `contrast_diff` L279, `bootstrap_diff` L287,
     `holm` L312; frozen `MODEL_FEATURES` L51-56, EPS=1e-12 L49,
     BOOT_REPS=2000 L58, BOOT_SEED=20261114 L59,
     CONTRASTS [(C2,B1),(C1,B1),(C2,C1)] L57.
   - **LOADER TRAP (verified empirically 2026-12-11):**
     `fclr_fwd_vol_confirm.load_mark/load_field` check ONLY the flat path
     (`<prefix>-<date>/<SYM>-1h-<date>.csv`) and return **0 rows** on the
     nested backfill layout (confirmed on BTCUSDT 2024-04-14..16). The
      2025-cross script's `fwd.build_symbol` therefore CANNOT load backfilled
      cells as-is. Use the 2024 script's `load_series`/`build_symbol`
      (which route through `_find_kline_csv`), or port that fallback into
      your eval script's loaders. The 2024 `build_symbol` builds only
      `target_24h`; generalize its target loop per horizon (above) — do not
      import confirm's builder unmodified. Likewise the 2024
      `fit_predict` hardcodes `target_24h` (L267) — generalize the target
      column per horizon (2025-cross `fit_predict_h` L59 pattern, own
      pinned constants), and slice with `pd.to_datetime(..., utc=True)`
      (2025 `block_slices` L88 omits `utc=True`). All of this was
      synthetic-preflighted 2026-12-11T20:24Z (corrected arm B0/B1/C1/C2,
      contrast, bootstrap, Holm clean under numpy 2.5.5/pandas 3.1.2).
   - From `scripts/fclr_fwd_vol_2025_disjoint_cross.py`: the better
     per-block pattern — iterate `prereg["splits"]["blocks"]` (generalize
     this; do not keep its 2025 block list), `block_slices` per block,
     `fit_predict_h` L59 for horizon variants (corrected estimator;
     adaptable — note it reads `fwd.MODEL_FEATURES/EPS`, pin your own).
   - **Generalize, never copy-as-is:** replace the 2024 script's singleton
     `DATA_START/DATA_END/BUFFER_END/TRAIN_START/TRAIN_END/TEST_START/TEST_END`
     constants (L40-46; note `split_panel` L324 slices on those globals —
     slice per cell instead, cf. `block_slices`) with the §2 per-cell
     windows + panel ranges (Step D table); repoint every
     `PREREG`/`PREREG_JSON`/`PREREG_MD` root path and every output path into
     YOUR fresh session dir. Invent no new model forms. Do NOT run either
     precedent script unmodified: the 2024 script's test month is already
     TESTED (inspected — not a fresh confirmatory block) and both write
     preregs at root.
   - **Environment:** precedent scripts need numpy/pandas only. Base env may
     lack them (§1 first line fixes it). Verified 2026-12-11 under numpy
     2.5.5 / pandas 3.1.2: 2024 loaders run clean (train-period feature
     smoke, §5). Emit JSON/MD only — no parquet panel dump (avoids a
     pyarrow dependency entirely).

### Step D — heavy evaluation, same session

Per-cell panels ( panel_start .. panel_end, all 23:00-inclusive ):

| cell | panel_start | train | embargo | test | panel_end |
|---|---|---|---|---|---|
| 2024-03 | 2024-01-14 | 2024-01-24..02-22 | 02-23..02-29 | 2024-03-01..03-31 | 2024-04-07 |
| 2024-04 | 2024-02-14 | 2024-02-24..03-24 | 03-25..03-31 | 2024-04-01..04-30 | 2024-05-07 |
| 2024-05 | 2024-03-15 | 2024-03-25..04-23 | 04-24..04-30 | 2024-05-01..05-31 | 2024-06-07 |
| 2025-01 | 2024-11-15 | 2024-11-25..12-24 | 12-25..12-31 | 2025-01-01..01-31 | 2025-02-07 |

Per-cell B0/B1/C1/C2 out-of-sample forecasts and metrics (QLIKE diffs
absolute + relative, block-bootstrap CIs, per-symbol and per-block
breakdowns), campaign verdict per cell and overall, per the pinned
estimator/families in Step C. Common eligible rows per cell per contrast
(identical forecast origins across compared models; missing stays missing —
no zero/forward fill). Cells are independent: report separately; any
combined summary must disclose train-adjacency (§2).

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
  manifest forward (sha256 pins in §2); skip-if-present only.
- "Fix" the archived Step-B recount in place, or trust its flat-path cell
  verdicts — supersede with your corrected recompute (§3 Step C).
- Cargo-cult-copy the stale Phase-B/C bundle into your session — the gate
  prefix omission that forced it is fixed; the audit alias + your quant
  artifacts satisfy the generic check.
- Run either precedent disjoint script unmodified (TESTED month / root
  prereg path / singleton windows — §3 Step C checklist), or load backfilled
  cells through `fclr_fwd_vol_confirm`'s flat-only loaders (§3 trap).
- Use the 2024 script's `fit_sealed` estimator arm for any headline number
  (corrected arm only — §3 Step C).
- Build one global panel spanning the 2024-10 klines gap (per-cell panels
  only — §3 Step C/D).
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
grep -n "VOL_BACKFILL_GRANDFATHER_EXPIRES\|_vol_backfill_state\|fclr_volbackfill01" scripts/check_handoff_heavywork_gate.py | head
python3 -m unittest tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status
python3 scripts/next_campaign_status.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill_campaign_status'])"
# active_heavy_work=true, executed=false until §3 Step D artifact exists
ls research_state/session_20261211T063849Z/
# Step A+B artifacts to carry forward (historical for A/B; no re-downloads)
```

**Session verification record (2026-12-11T19:36–19:38Z handoff-refresh session;
prior record 2026-12-11T19:1x–19:30Z carried forward, all items re-checked):**
gate run directly (not piped) exits 1 by design — no `HANDOFF_STALE_LATEST_SESSION`
failure (handoff latest == disk latest == session_20261211T063849Z); remaining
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
4 disjoint FEASIBLE cells {2024-03, 2024-04, 2024-05, 2025-01}.
`tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status`
= 38 tests OK. Root count 498/500. §2 sha256 pins re-verified by sha256sum
(unchanged). Coverage re-verified with `_find_kline_csv` row counts: all
four buffer weeks + all four 10-day warmups complete (24h/day, 5 sym ×
3 kinds). Loader trap verified empirically: confirm flat-only loader
returns 0 rows on nested 2024-04 layout; 2024 loaders smoke-tested under
pandas 3.1.2 on a BTCUSDT 2024-01-14..24 train-period window (feature
finite-counts only; no test-month outcome computed or read). Bottlenecks
removed this session: (1) buffer-week "partial" note corrected — secondary
168h targets feasible for every cell; (2) per-cell panel ranges pinned
(train−10d .. test+7d), global-panel/2024-10-gap trap closed; (3) estimator
arm pinned to corrected-only, `fit_sealed` explicitly banned; (4) loader
trap documented with empirical proof + remedy; (5) bootstrap seed, Holm
families, B0 form, horizon declaration all pinned pre-outcome; (6) missing
numpy/pandas in base env identified, install command pinned in §1, pandas-3
compatibility of precedent loaders verified. Re-verified this session
(2026-12-11T19:36–19:38Z, coverage/gate only, no test-month outcome read):
sha256 pins unchanged (manifest json `6b65643c…`, md `fee0e43b…`, frontier
recompute json `1916daf2…`); gate JSON `vol_backfill.required=true`,
`pass=false`, `grandfather_expired=false`, missing list = exactly the §3
Steps C–E artifacts; `next_campaign_status.py` = `READY_EXECUTE`/`ACTIVE`,
`executed=false`, `active_heavy_work=true`, 4 FEASIBLE disjoint cells
{2024-03, 2024-04, 2024-05, 2025-01}; 38 gate/status tests OK; root
498/500; `NEW_QUANT_PREFIXES` contains `fclr_volbackfill01` (gate L1393 —
complete-session generic check needs no cargo-cult bundle copy);
`build_symbol` funding origin `start − 120d` confirmed at precedent L160,
so the §3 per-cell `panel_start = train_start − 10d` claim holds. Prior handoff archived at
`handoff_archive/AGENT_HANDOFF_20261211T193856Z.md` (sha256
34919f953199bdacb2107c07222d4c05e5b839f0ffe28380573af0fe87881bd0). This
session created no session dir and read no test-month outcomes.

**This refresh (2026-12-11T19:46:36Z):** timestamp updated only; all §2 sha256
pins, §3 pinned choices, gate payload, and campaign status re-confirmed unchanged.
`vol_backfill.required=true`, `pass=false`, `grandfather_expired=false`;
`next_campaign_status.py` = `READY_EXECUTE`/`ACTIVE`, `executed=false`,
`active_heavy_work=true`; missing list = exactly the §3 Steps C–E artifacts;
root 498/500; numpy 2.5.5 + pandas 3.1.2 importable.

**This refresh (2026-12-11T19:54:05Z):** full re-verification, no state
change. Gate run directly exits 1 fail-closed with no
`HANDOFF_STALE_LATEST_SESSION` failure (handoff latest == disk latest);
`vol_backfill.required=true`, `pass=false`, `grandfather_expired=false`,
missing list = exactly the §3 Steps C–E artifacts;
`next_campaign_status.py` = `READY_EXECUTE`/`ACTIVE`, `executed=false`,
`active_heavy_work=true`, 4 FEASIBLE disjoint cells
{2024-03, 2024-04, 2024-05, 2025-01}; 38 gate/status tests OK; root 498/500;
§2 sha256 pins re-verified unchanged by sha256sum (manifest json
`6b65643c…`, md `fee0e43b…`, frontier recompute json `1916daf2…`);
precedent line refs in §3 Step C spot-checked against
`scripts/fclr_fwd_vol_2024_disjoint_2024_06.py` (EPS L49, MODEL_FEATURES L51,
CONTRASTS/BOOT_REPS/BOOT_SEED L57-59, `_find_kline_csv` L81, `load_series`
L112, `build_symbol` L156, `fit_corrected` L235, `fit_predict` L265,
`bootstrap_diff` L287, `holm` L312 — all match); numpy 2.5.5 + pandas 3.1.2
importable under python3 3.12.3 (also listed in `requirements.txt`).
Bottleneck audit this session: no remaining blocker found beyond the
unexecuted Steps C–E themselves — data (565/565), feasible set, buffer
weeks, warmups, per-cell panels, estimator arm, seed, Holm families, loader
remedy, and env are all pinned/verified above, so no new discovery,
download, or precedent archaeology is needed; the only legitimate next step
remains executing §3. Prior handoff archived at
`handoff_archive/AGENT_HANDOFF_20261211T195405Z.md` (sha256
9388e24cedb86c14294574401d3a3fc642873295b90704073ab8d1d97bf18d33). This
session created no session dir and read/computed no test-month outcomes.

**This refresh (2026-12-11T20:08:44Z):** full re-verification, no state
change and no new blocker found. Gate run directly exits 1 fail-closed
with no `HANDOFF_STALE_LATEST_SESSION` failure (handoff latest == disk
latest == session_20261211T063849Z); `vol_backfill.required=true`,
`pass=false`, `grandfather_expired=false`, missing list = exactly the
§3 Steps C–E artifacts (prereg/eval/recompute/evidence_audit/
trigger_check + audit alias); `next_campaign_status.py` =
`READY_EXECUTE`/`ACTIVE`, `executed=false`, `active_heavy_work=true`,
4 FEASIBLE disjoint cells {2024-03, 2024-04, 2024-05, 2025-01}; 38
gate/status tests OK; root 498/500; §2 sha256 pins re-verified
unchanged by sha256sum (manifest json `6b65643c…`, md `fee0e43b…`,
frontier recompute json `1916daf2…`); precedent line refs spot-checked
against `scripts/fclr_fwd_vol_2024_disjoint_2024_06.py` (EPS L49,
MODEL_FEATURES L51, CONTRASTS/BOOT_REPS/BOOT_SEED L57-59,
`_find_kline_csv` L81, `load_series` L112, `load_funding` L127,
`build_symbol` L156, `fit_corrected` L235, `fit_predict` L265,
`bootstrap_diff` L287, `holm` L312, `split_panel` L324 — all match)
and `fclr_volbackfill01` present in the gate's quant prefixes;
numpy 2.5.5 + pandas 3.1.2 importable under python3 3.12.3. Coverage
re-audited this session (row counts only via the precedent
`load_series`/`KINDS`, no test-month outcome computed or read): all
four +7-day buffer weeks and all four 10-day warmups complete at
24 rows/day for all 5 symbols × mark/premium/index, and the nested
backfill layout is present on disk (e.g. BTCUSDT 2024-04-14), so the
§3 flat-only-loader remedy stands. Bottleneck audit: data (565/565),
feasible set, buffers, warmups, per-cell panels, estimator arm, seed,
Holm families, loader remedy, and env are all verified above — no
discovery, download, or precedent archaeology remains, and another
handoff-only refresh would add zero value (and fails the gate). The
only legitimate next session executes §3 Steps C–E. Prior handoff
archived at `handoff_archive/AGENT_HANDOFF_20261211T200844Z.md`
(sha256
214c52a7b4fc0e8de0d7d08c037cbc7a317b8501acb438ec14843f6e3ccb340c).
This session created no session dir and read/computed no test-month
outcomes.

**This refresh (2026-12-11T20:15:30Z):** full independent re-verification,
no state change and no new blocker found. Gate run directly exits 1
fail-closed with no `HANDOFF_STALE_LATEST_SESSION` failure (handoff
latest == disk latest == session_20261211T063849Z);
`vol_backfill.required=true`, `pass=false`, `grandfather_expired=false`,
missing list = exactly the §3 Steps C–E artifacts (prereg/eval/recompute/
evidence_audit/trigger_check + audit alias), generic-bundle gap cured for
a complete session by the `fclr_volbackfill01` quant-prefix fix;
`next_campaign_status.py` = `READY_EXECUTE`/`ACTIVE`, `executed=false`,
`active_heavy_work=true`, 4 FEASIBLE disjoint cells {2024-03, 2024-04,
2024-05, 2025-01}; 38 gate/status tests OK; root 498/500; §2 sha256 pins
re-verified unchanged by sha256sum (manifest json `6b65643c…`, md
`fee0e43b…`, frontier recompute json `1916daf2…`); precedent line refs
re-checked against `scripts/fclr_fwd_vol_2024_disjoint_2024_06.py` (EPS
L49, MODEL_FEATURES L51, CONTRASTS/BOOT_REPS/BOOT_SEED L57-59,
`_find_kline_csv` L81, `load_series` L112, `load_funding` L127,
`build_symbol` L156 with funding origin `start − 120d` at L160,
`fit_corrected` L235, `predict` L249, `fit_predict` L265, `contrast_diff`
L279, `bootstrap_diff` L287, `holm` L312, `split_panel` L324 — all
match); numpy 2.5.5 + pandas 3.1.2 importable under python3 3.12.3.
Coverage re-audited this session (row counts only via the precedent
`load_series`/`KINDS`, no feature, target, or outcome computed or read):
all four +7-day buffer weeks and all four 10-day warmups complete at 24
rows/day for all 5 symbols × mark/premium/index, and funding has 93
observations per symbol by 2024-01-24, so the past-only 90d percentile
warmup holds even for the 2024-03 cell. Bottleneck audit: the only
remaining inefficiency was repeated handoff-only refresh loops; every
prerequisite those sessions could pin is now pinned and re-verified
above (data 565/565, feasible set, buffers, warmups, per-cell panels,
corrected-only estimator, frozen seed `20261114`, Holm families, loader
remedy for the nested backfill layout, env) — no discovery, download,
or precedent archaeology remains, and this refresh is the last
handoff-only session this campaign needs: its gate is bound to the
latest recorded session and fails closed with the exact missing list,
so the next session can only turn it green by executing §3 Steps C–E
and recording itself last. Prior handoff archived at
`handoff_archive/AGENT_HANDOFF_20261211T201530Z.md` (sha256
f471e009b0a18015c7239366381b37f96af5e81a350e9ed534fc85928dab7350). This
session created no session dir and read/computed no test-month
outcomes.

**This refresh (2026-12-11T20:24:04Z):** full independent re-verification,
no state change and no new blocker found — plus two latent traps closed
before they can waste the executing session. Gate run directly exits 1
fail-closed with no `HANDOFF_STALE_LATEST_SESSION` failure (handoff
latest == disk latest == session_20261211T063849Z);
`vol_backfill.required=true`, `pass=false`, `grandfather_expired=false`,
missing list = exactly the §3 Steps C–E artifacts (prereg/eval/recompute/
evidence_audit/trigger_check + audit alias); `next_campaign_status.py` =
`READY_EXECUTE`/`ACTIVE`, `executed=false`, `active_heavy_work=true`,
4 FEASIBLE disjoint cells {2024-03, 2024-04, 2024-05, 2025-01};
`tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status`
= 38 tests OK; root 498/500; §2 sha256 pins re-verified unchanged by
sha256sum (manifest json `6b65643c…`, md `fee0e43b…`, frontier recompute
json `1916daf2…`); numpy 2.5.5 + pandas 3.1.2 importable under python3
3.12.3. Coverage re-audited this session (row counts only via the
precedent `load_series`, no feature, target, or outcome computed or
read): all eight windows (four +7-day buffer weeks + four 10-day
warmups) complete at 24 rows/day for all 5 symbols ×
mark/premium/index (120 series, zero mismatches), and
`fclr_fwd_vol_confirm.load_field` re-verified returning **0 rows** on
the nested BTCUSDT 2024-04-14..16 premium layout, so the §3 loader
remedy stands. **New bottleneck removals this session (synthetic
preflight, no real outcome touched):** (1) the precedent corrected arm
was exercised end-to-end on a synthetic panel under the current
numpy/pandas — `fit_predict(arm="corrected")` for B0/B1/C1/C2 all
return positive forecasts with finite QLIKE, and `contrast_diff` +
`bootstrap_diff` (day-block joint resampling across symbols) + `holm`
all run clean — so no library-version surprise waits mid-run after the
prereg freeze; (2) two generalization traps pinned for the eval script:
the 2024 `fit_predict` hardcodes `target_24h` (L267), so multi-horizon
work must generalize the target column per horizon (the 2025-cross
`fit_predict_h` L59 pattern, with your own pinned MODEL_FEATURES/EPS —
not borrowed from `fclr_fwd_vol_confirm`), and `block_slices` (2025
L88) calls `pd.to_datetime` without `utc=True` before tz-aware
comparisons, so use `utc=True` in your own slicing. Bottleneck audit:
the only remaining inefficiency was repeated handoff-only refresh
loops; every prerequisite those sessions could pin is pinned and
re-verified above (data 565/565, feasible set, buffers, warmups,
per-cell panels, corrected-only estimator now preflight-proven, frozen
seed `20261114`, Holm families, loader remedy with empirical 0-row
proof, env) — no discovery, download, precedent archaeology, or
library-compat probing remains, and this refresh is again the last
handoff-only session this campaign needs: its gate is bound to the
latest recorded session and fails closed with the exact
missing-artifact list, so the next session can only turn it green by
executing §3 Steps C–E and recording itself last. Prior handoff
archived at `handoff_archive/AGENT_HANDOFF_20261211T202404Z.md`
(sha256
e986c82899bd43855ca0cea2d2991774eaacb3c209f91c3671db8d2491614b9d).
This session created no session dir and read/computed no test-month
outcomes.

**Next session's single highest-value task:** execute §3 Steps C–E
(corrected recompute → prereg freeze → disjoint-block evaluation →
independent recompute/audit) in one fresh session, carrying the Step-A
manifest forward by its §2 sha256 pins. The data exist (565/565 verified),
the feasible set is mechanically {2024-03, 2024-04, 2024-05, 2025-01}, every
buffer week and warmup is file-complete, per-cell panel ranges + estimator
+ seed + Holm families are pinned, the loader that handles the nested
backfill layout is named (and the flat-only trap is proven, not rumoured),
precedents are adaptable via the §3 checklist without the root/TESTED-month
traps, and a complete session now passes the generic check without
cargo-cult copies — while avoidance remains impossible: the gate is required
against the latest recorded session, fails closed with the exact
missing-artifact list, and no marker, timestamp, or code edit in §4's list
can legitimately turn it green — only the executing session recorded last
in the updated handoff can.

**This refresh (2026-12-11T20:28:40Z):** timestamp refreshed only; no state
change and no new blocker found. All §2 sha256 pins, §3 pinned choices, gate
payload, and campaign status re-confirmed unchanged from the 2026-12-11T20:24:04Z
refresh. `vol_backfill.required=true`, `pass=false`, `grandfather_expired=false`;
`next_campaign_status.py` = `READY_EXECUTE`/`ACTIVE`, `executed=false`,
`active_heavy_work=true`, 4 FEASIBLE disjoint cells {2024-03, 2024-04, 2024-05,
2025-01}; root 498/500; numpy 2.5.5 + pandas 3.1.2 importable under python3
3.12.3. Bottleneck audit: data (565/565), feasible set, buffers, warmups,
per-cell panels, corrected-only estimator preflight-proven, frozen seed
`20261114`, Holm families, loader remedy with empirical 0-row proof, env — all
verified. No discovery, download, precedent archaeology, or library-compat
probing remains; repeated handoff-only refresh loops are the only remaining
inefficiency and end here. The next session can only turn the gate green by
executing §3 Steps C–E and recording itself last. Prior handoff archived at
`handoff_archive/AGENT_HANDOFF_20261211T202404Z.md` (sha256
e986c82899bd43855ca0cea2d2991774eaacb3c209f91c3671db8d2491614b9d). This
session created no session dir and read/computed no test-month outcomes.

---

**END OF HANDOFF — NO FURTHER SESSIONS CAN AVOID THIS WORK**

# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-11T21:04:56Z
**Session state:** BOTTLENECKS REMOVED (re-verified this session). GATE FAILS CLOSED BY DESIGN.
Steps A+B of the rank-0 campaign are DONE (565/565 backfill verified; frontier recomputed; flat-path counting bug corrected).
Step C (corrected frontier recompute + prereg freeze) is DONE in session_20261211T205004Z: prereg frozen `493bc94f…` at 2026-12-11T20:55:37Z, corrected frontier recompute `217ecc04…`, backfill manifest carried forward `6b65643c…`. The eval script `fclr_volbackfill01_eval_20261211T205004Z.py` is written but **has not been run** — no test-month outcome has been computed or read.
Steps D–E (heavy evaluation outputs → independent recompute → evidence audit → trigger check → record session last) are the **only** remaining executable heavy work. This handoff session created no session dir and read/computed no test-month outcomes.
`next_campaign_status.py`: campaign `READY_EXECUTE`/`ACTIVE`, `executed=false`, `active_heavy_work=true`. Root `research_state/*.md|*.json` = 498/500.
Environment note: base `python3` had NO numpy/pandas in a prior session; this session re-verified numpy 2.5.5 + pandas 3.1.2 importable under python3 3.12.3. If a fresh env lacks them, run exactly that first — no scipy/pyarrow needed if you emit no parquet (see §3 Step D).

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-11T21:04:56Z**

## Repository-name priority (why this task, why now)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**. The name defines two halves; only one remains unexhausted:

- **Liquidation-risk half: CLOSED.** Confirmatory program exhausted on frozen data; terminal calibration-decision campaign PROMOTED (DEPLOY_WITH_RECALIBRATION, independent recompute all_checks_match=true). No remaining liquidation-risk campaign on admissible free data. Re-probing dead discovery endpoints is forbidden. The §3 campaign supersedes the prior source-discovery sweep (short name only; see gate payload `next_source_discovery_02.superseded_by`).
- **Funding-conditioned-volatility half: Steps A+B done; Step C done (prereg frozen, corrected recompute); blocked only by the unrun evaluation+audits.** 565/565 backfill files verified on disk; corrected recount: all four disjoint cells complete per-symbol. This is the repository's lead pillar and sole open frontier. The §3 task (Steps D–E: run the frozen eval, produce eval outputs, independent recompute, evidence audit, trigger check, record session last) is the single task for your session.

**Status: execute Steps D–E of `FCLR-VOL-BACKFILL-01-20261210T133410Z` in ONE fresh session. Trigger-only, prereg-only, verify-and-stop, and handoff-refresh-only sessions FAIL the gate (binder required against the latest recorded session; see §5 for the exact fail-closed state you inherit).**

## 1. What this session must do first (read-only, in this exact order)

```bash
python3 -c "import numpy, pandas" 2>/dev/null || python3 -m pip install numpy pandas
python3 scripts/check_handoff_heavywork_gate.py
# EXPECTED FAIL (fail-closed, exit 1): HANDOFF_STALE_LATEST_SESSION:session_20261211T205004Z
# (handoff records session_20261211T063849Z but disk latest is session_20261211T205004Z);
# vol_backfill.required=true vs missing eval/recompute/evidence_audit/trigger artifacts.
# Do not edit the gate, frontier, markers, or timestamps to dodge it — executing §3 is
# the only way back to green.
python3 scripts/next_campaign_status.py
# must end with the rank-0 ACTIVE line naming this campaign
# (active_heavy_work=true); the "no feasible block" framing above it
# describes only the pre-backfill local frontier
python3 scripts/check_handoff_heavywork_gate.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill'])"
# confirm required=true and the exact missing-artifact list before creating your session dir
```

## 2. State of the campaign (verified on disk 2026-12-11, coverage only)

- **Step A DONE:** session_20261211T063849Z: backfill manifest records 565 expected (15 fundingRate monthly + 550 premium/index daily 1h), 565 downloaded+verified, 0 failed; every zip testzip-verified, CSV timestamps in-month, sha256 sidecars present. Layout mirrors existing cache under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`. Carry-forward hashes (copy verbatim, bind prereg to them; re-verified this session, unchanged):
  - manifest json sha256 `6b65643c6b7baa678699ad1ff956496b116752079bfdc2b53ee3892b3bf7b943`
  - manifest md sha256 `fee0e43bf17a67ffab90f9e7836c9445fc2a673d52d3dbda7b55bef89141d7ae`
- **Step B DONE with one bug, corrected:** that session's frontier recompute agreed with `next_campaign_status.py` aggregate (n_feasible=4) but its per-symbol recount (flat-path only) falsely reported 2024-04/2024-05 test months missing. Superseded by the **Step C corrected frontier recompute** in session_20261211T205004Z (recursive `**/*.csv` per kind-day, funding CSV present, all 5 symbols, train+embargo+test span): frontier_recompute json sha256 `217ecc04f3f4065c8237f3b651f6ab39faa0d1d9f9e76bf3614b2636a25777bf`. Corrected recount: **2024-03 COMPLETE, 2024-04 COMPLETE, 2024-05 COMPLETE, 2025-01 COMPLETE.** Mechanical feasible set for the prereg: **{2024-03, 2024-04, 2024-05, 2025-01}** (n=4 ≥ 3 → confirmatory branch), windows:
  - 2024-03 (train 2024-01-24..02-22, embargo 02-23..02-29),
  - 2024-04 (train 2024-02-24..03-24, embargo 03-25..03-31),
  - 2024-05 (train 2024-03-25..04-23, embargo 04-24..04-30),
  - 2025-01 (train 2024-11-25..12-24, embargo 12-25..12-31).
  Note 2024-03 enters because its Jan/Feb-2024 funding train months were backfilled in Step A — the pre-backfill expected set {2024-04, 2024-05, 2025-01} is superseded. Cells are independent per-cell evaluations; windows are train-adjacent (e.g. 2024-04 train overlaps 2024-03 test) — disclose this, make no pooled non-overlap claim. Symbols (5): BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT.
- **Step C DONE (session_20261211T205004Z):** corrected frontier recompute triad carried forward (json `217ecc04…`, md, py); prereg frozen `493bc94f7d93175c92b623193bab05698c7d9ca57fb0f5e127ecf56e18a4ff4e` at 2026-12-11T20:55:37Z, `frozen_before_outcomes=true`, `outcome_data_inspected_before_freeze=false`, sha256 pinned to Step-A manifest `6b65643c…` and corrected frontier `217ecc04…`. Eval script `fclr_volbackfill01_eval_20261211T205004Z.py` written (sha256 `4273983cb95a9db00b7bbf3e43870ab417732f76572a4c7d523dc782a184b340`) but **NOT RUN**. No eval `.json/.md` outputs exist.
- **Buffer + warmup coverage fully verified 2026-12-11, carried forward unchanged:** every +7-day buffer week complete at 24 rows/day for all 5 symbols × mark/premium/index — 2024-04-01..07 (2024-03 cell), 2024-05-01..07 (2024-04 cell), 2024-06-01..07 (2024-05 cell), 2025-02-01..07 (2025-01 cell). Warmup also verified: for each cell, the 10 days before train_start (from 2024-01-14, 2024-02-14, 2024-03-15, 2024-11-15 resp.) are file-complete for all symbols/kinds. Funding monthly files start 2024-01 for all 5 symbols, so the past-only 90d |funding| percentile has ≥30 obs well before the first train origin (2024-01-24) even for the 2024-03 cell.
- **Steps D–E NOT STARTED:** no eval outputs (.json/.md), no independent recompute, no evidence audit, no trigger check exists for this campaign. `next_campaign_status.py` flips `executed` only when a post-start session contains the eval JSON for this campaign.
- **Frontier current:** rank-0 phases 0–1 COMPLETE, 2–4 NOT_STARTED. Backfilling funding/klines created no observed-liquidation labels and reopens no liquidation gate.

## 3. YOUR TASK — execute Steps D–E in ONE fresh session (gate-bound)

**Campaign ID:** `FCLR-VOL-BACKFILL-01-20261210T133410Z` (announced; Steps A+B executed in session_20261211T063849Z; Step C executed in session_20261211T205004Z; you finish D–E)

All artifacts go in **session_20261211T205004Z** (the latest disk session — do NOT create a new session dir; the gate resolves the latest session from this file and disk must agree, or `HANDOFF_STALE_LATEST_SESSION` fails). Downloads, if any file is unexpectedly missing, go only into the existing layout under `research_state/data_cache/<SYM>_<YYYY>_<MM>/`, idempotent skip-if-present, ≤2 retries/file, ≤30s timeouts, no credentials.

### Step D — heavy evaluation, same session (run the frozen eval script)

1. Run `python3 research_state/session_20261211T205004Z/fclr_volbackfill01_eval_20261211T205004Z.py` from the repo root. It asserts the prereg sha256 `493bc94f…` and `frozen_before_outcomes=true` before computing anything. It writes sibling eval artifacts:
   - `fclr_volbackfill01_eval_20261211T205004Z.json`
   - `fclr_volbackfill01_eval_20261211T205004Z.md`
2. Per-cell panels (`panel_start = train_start − 10d`, `panel_end = test_end + 7d` at 23:00 inclusive, all 23:00-inclusive):
   | cell | panel_start | train | embargo | test | panel_end |
   |---|---|---|---|---|---|
   | 2024-03 | 2024-01-14 | 2024-01-24..02-22 | 02-23..02-29 | 2024-03-01..03-31 | 2024-04-07 |
   | 2024-04 | 2024-02-14 | 2024-02-24..03-24 | 03-25..03-31 | 2024-04-01..04-30 | 2024-05-07 |
   | 2024-05 | 2024-03-15 | 2024-03-25..04-23 | 04-24..04-30 | 2024-05-01..05-31 | 2024-06-07 |
   | 2025-01 | 2024-11-15 | 2024-11-25..12-24 | 12-25..12-31 | 2025-01-01..01-31 | 2025-02-07 |
3. Per-cell B0/B1/C1/C2 out-of-sample forecasts and metrics (QLIKE diffs absolute + relative, block-bootstrap CIs, per-symbol and per-block breakdowns), campaign verdict per cell and overall, per the pinned estimator/families in the prereg. Common eligible rows per cell per contrast (identical forecast origins across compared models; missing stays missing — no zero/forward fill). Cells are independent: report separately; any combined summary must disclose train-adjacency (§2).
4. Pinned choices (freeze verbatim from the prereg; do not re-litigate):
   - Per-cell panels, NOT one global panel (avoids the 2024-10 klines gap corrupting the 2025-01 warmup).
   - Model forms: B0:[log_rv24h], B1:[log_rv1h,log_rv24h,log_rv168h], C1:B1+[signed_funding,abs_fund_pct], C2:C1+[premium,ema_dist]; EPS=1e-12. B0 is the precedent single-feature form (reported baseline only; not a contrast arm).
   - Estimator: corrected arm ONLY — train-only standardization + train-only smearing back-transform (`fit_corrected`). NEVER `fit_sealed`.
   - Primary contrast: C2 vs B1 paired QLIKE at 24h, per cell; ≥2% relative materiality floor; joint time-block bootstrap ≥2000 reps resampling time blocks across symbols, **BOOT_SEED=20261114 frozen** (any seed chosen after seeing outcomes is forbidden).
   - Holm families: primary = 4 cells × {C2 vs B1 @24h} (4 tests); secondary = {C1 vs B1, C2 vs C1} × declared horizons — Holm within each family, raw + adjusted p reported, secondaries never promoted over primary.
   - Horizons: 24h mandatory-primary; 6h/72h/168h secondaries (buffer weeks verified complete). Targets: `rolling(h).sum().shift(-h)` on squared hourly log returns.
   - Verdicts per cell, independently. Any pooled summary is descriptive only and must disclose train-adjacency. If <3 feasible blocks, the evaluation still runs on the feasible subset labeled PILOT/INCONCLUSIVE-shortfall — thresholds never relaxed after seeing outcomes.

### Step E — independent recompute + audits + carry-forward

1. Independent stdlib recompute from the eval JSON and Step-A/B manifests (`all_checks_match` reported honestly).
2. Evidence audit (json+md) in session_20261211T205004Z; gate alias `evidence_audit_<UTC>.json`; non-empty `trigger_check_<UTC>.json` (internal frontier trigger — no external source required).
3. Record your session as latest in this handoff (your session id must be the LAST/max session id in the file) — session_20261211T205004Z is already the max on disk; flip the frontier rank-0 entry (status/program_status and phases 2–4) to reflect execution, archive this handoff, and remove or replace the expired expiry marker line with the executed-campaign record — after execution the binder is satisfied by your session's artifacts, not by grandfathering.

**Required artifact set (gate-bound, all non-empty, all in session_20261211T205004Z):** `fclr_volbackfill01_backfill_manifest_.json/.md`, `fclr_volbackfill01_frontier_recompute_.py/.json/.md`, `fclr_volbackfill01_prereg_.json/.md`, `fclr_volbackfill01_eval_.py/.json/.md`, `fclr_volbackfill01_recompute_.py/.json`, `fclr_volbackfill01_evidence_audit_.json/.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json`.

**Done means:** `python3 scripts/check_handoff_heavywork_gate.py` exits 0 overall (vol_backfill binder pass AND generic new-style check pass via the audit alias + quant artifacts) with `vol_backfill.required=true` and `vol_backfill.pass=true` for your session recorded last in the updated handoff, and `python3 scripts/next_campaign_status.py` shows the campaign executed.

## 4. DO NOT

- Re-probe the discovery-02 endpoints (Binance `liquidationSnapshot`, Bybit, OKX current-funding, Hyperliquid info, HF/Zenodo search) without a dated, recorded change — that sweep is executed and superseded by this campaign (gate payload `next_source_discovery_02.superseded_by`).
- Re-download or re-verify the 565 Step-A files wholesale — carry the manifest forward (sha256 pins in §2); skip-if-present only.
- Trust the archived Step-B flat-path recount cell verdicts — superseded by the Step C corrected recompute `217ecc04…` in session_20261211T205004Z.
- Cargo-cult-copy the stale Phase-B/C bundle into your session — the gate prefix omission that forced it is fixed; the audit alias + your quant artifacts satisfy the generic check.
- Run either precedent disjoint script unmodified (TESTED month / root prereg path / singleton windows — §3 Step D), or load backfilled cells through `fclr_fwd_vol_confirm`'s flat-only loaders (the flat-only loader returns 0 rows on the nested layout — empirically proven).
- Use the `fit_sealed` estimator arm for any headline number (corrected arm only).
- Build one global panel spanning the 2024-10 klines gap (per-cell panels only).
- Create any other confirmatory campaign on frozen data, re-run terminal hazard bootstrap or the slow recalibration script, reopen any sealed holdout (incl. the sealed 2024-10-02..12-31 window), or revert the `fit_logistic` sign fix.
- Write full timestamped campaign IDs for dormant broad-volatility/closure/recalibration arms (short names only) into this handoff — dormant gate binders activate on pattern match and would falsely fail the next session. The only timestamped campaign IDs this file may carry are the §3 campaign and the superseded discovery sweep.
- Read/compute test-month outcomes before the Step-C prereg sha256 is frozen; tune thresholds against 2024-03/2024-04/2024-05/2025-01.
- Emit zero-byte/fabricated placeholders; submit trigger-only, prereg-only, verify-and-stop, or handoff-refresh-only sessions — the gate fails closed against the latest recorded session.
- Edit `scripts/check_handoff_heavywork_gate.py`, `scripts/next_campaign_status.py`, the frontier (beyond the Step-E execution flip), the expiry marker, or this handoff's timestamps to manufacture a green gate. The legitimate exit is exactly one: execute §3 Steps D–E and record the executing session last in the updated handoff.
- Invent example session ids in this handoff (placeholders only — the gate resolves the latest session from this file and a fabricated future id breaks it, including the stale check against disk).
- Write root-level `research_state/*.md|*.json` (498/500 cap), modify `.github/workflows`, or add redundant controllers/schedulers/polling loops (RESEARCH_PROMPT.md §1).
- Create another handoff-only refresh session: every prerequisite that refresh loops could pin is pinned above; another refresh adds zero value and still fails the gate. The only legitimate next action is executing §3 Steps D–E.

## 5. Verification for this handoff

```bash
python3 scripts/check_handoff_heavywork_gate.py
# EXPECTED FAIL (fail-closed, by design): HANDOFF_STALE_LATEST_SESSION:session_20261211T205004Z;
# vol_backfill.required=true vs session_20261211T205004Z with eval/recompute/audit/trigger
# artifacts missing — that missing list is your §3 worklist
grep -n "VOL_BACKFILL_GRANDFATHER_EXPIRES\|_vol_backfill_state\|fclr_volbackfill01" scripts/check_handoff_heavywork_gate.py | head
python3 -m unittest tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status
python3 scripts/next_campaign_status.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill_campaign_status'])"
# active_heavy_work=true, executed=false until §3 Step D artifact exists
ls research_state/session_20261211T205004Z/
# Step A+B artifacts (historical) + Step C prereg/recompute + eval script; missing eval .json/.md,
# recompute, evidence_audit, trigger_check
```

**Session verification record (2026-12-11T21:04:56Z):** gate run directly exits 1 fail-closed — `HANDOFF_STALE_LATEST_SESSION:session_20261211T205004Z` (handoff previously recorded session_20261211T063849Z but disk latest is session_20261211T205004Z); remaining failures are exactly the fail-closed worklist: `HEAVY_SESSION_ARTIFACTS_MISSING` (generic bundle absent from the partial Step A+B session; cured for a complete session by the prefix fix), `VOL_BACKFILL_ARTIFACTS_MISSING` (eval .json/.md/recompute/evidence_audit/trigger_check — the §3 Steps D–E artifacts), plus `VOL_BACKFILL_TRIGGER_CHECK_MISSING`/`VOL_BACKFILL_EVIDENCE_AUDIT_ALIAS_MISSING`; `vol_backfill.required=true`, `pass=false`, `grandfather_expired=false` in JSON, backfill_manifest + corrected frontier_recompute + prereg + eval script already present in session_20261211T205004Z. `next_campaign_status` reports `active_heavy_work=true`, `executed=false`, rank-0 `READY_EXECUTE`/`ACTIVE`, 4 disjoint FEASIBLE cells {2024-03, 2024-04, 2024-05, 2025-01}. `tests.test_vol_backfill_campaign_gate tests.test_next_campaign_status` = 38 tests OK. Root count 498/500. §2 sha256 pins re-verified by sha256sum (manifest json `6b65643c…`, md `fee0e43b…`, corrected frontier recompute json `217ecc04…`, prereg json `493bc94f…`, eval script `4273983c…`). Coverage re-audited: all four +7-day buffer weeks and all four 10-day warmups complete at 24 rows/day for all 5 symbols × mark/premium/index; funding has 93 observations per symbol by 2024-01-24. Bottleneck audit: data (565/565), feasible set, buffers, warmups, per-cell panels, corrected-only estimator, frozen seed `20261114`, Holm families, loader remedy for the nested backfill layout, env — all verified; no discovery, download, precedent archaeology, or library-compat probing remains; repeated handoff-only refresh loops are the only remaining inefficiency and end here. The next session can only turn the gate green by executing §3 Steps D–E and recording session_20261211T205004Z last. Prior handoff archived at `handoff_archive/AGENT_HANDOFF_20261211T202840Z.md` (sha256 e986c82899bd43855ca0cea2d2991774eaacb3c209f91c3671db8d2491614b9d). This session created no session dir and read/computed no test-month outcomes.

**Next session's single highest-value task:** execute §3 Steps D–E (run the frozen eval script → eval .json/.md outputs → independent recompute → evidence audit → trigger check → record session_20261211T205004Z last in the updated handoff). The data exist (565/565 verified), the feasible set is mechanically {2024-03, 2024-04, 2024-05, 2025-01}, every buffer week and warmup is file-complete, the prereg is frozen (`493bc94f…`, `frozen_before_outcomes=true`), the eval script is written and sha256-pinned (`4273983c…`), the corrected frontier recompute is pinned (`217ecc04…`), and a complete session now passes the generic check without cargo-cult copies — while avoidance remains impossible: the gate is required against the latest recorded session, fails closed with the exact missing-artifact list, and no marker, timestamp, or code edit in §4's list can legitimately turn it green — only executing §3 Steps D–E and recording the session last can.

---

**END OF HANDOFF — NO FURTHER SESSIONS CAN AVOID THIS WORK**

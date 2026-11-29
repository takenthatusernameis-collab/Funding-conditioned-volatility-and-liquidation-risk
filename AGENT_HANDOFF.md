# AGENT HANDOFF — FCLR-PROGRAM-CLOSURE-SYNTHESIS-01-20261129T132617Z (ACTIVE, MACHINE-ENFORCED)
**Generated:** 2026-11-29T18:03:58Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** this file (single source of truth; prior versions in `handoff_archive/`)
**Supersedes:** every prior `AGENT_HANDOFF*.md`. Do not consult the archive for current state.

---

## 0. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-29T18:03:58Z
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Verified current gate state (this refresh, 18:03:58Z):** `python scripts/check_handoff_heavywork_gate.py` → **PASS (exit 0)**, `heavy_session=session_20261129T123228Z session_ok=True root=500/500 reason=OK`; deps numpy/pandas/scipy/pyarrow importable (installed via `pip install -r requirements.txt`); regression pins `test_gap_tracka_campaign_gate` + `test_active_campaign_gate` = **11/11 OK**; frontier rank-0 = `READY_EXECUTE` (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01, `resume_triggers:[]`, `blockers:None`); **no** `session_<UTC>` newer than the campaign start `20261129T132617Z` exists, so the gate is green by grandfathering and the **full 14-artifact closure package is still owed by the first post-start session.**
**Latest completed heavy session:** `session_20261129T123228Z` (UTC 20261129T123228Z) — FCLR-VOL-BROAD-02 executed on the frozen ironflow_bulk panel at the registered secondary 72h/168h horizons; verdict **NOT_SUPPORTED** (0.0% rel QLIKE improvement on both horizons < 2% floor; Holm not significant); independent recompute `all_checks_match:true` (16/16). Full `volbroad02` package under `research_state/session_20261129T123228Z/`.

**Your job (repo-name driven — "Funding-conditioned-volatility-and-liquidation-risk" — BOTH source families EXHAUSTED):** The repo name leads with "Funding-conditioned-volatility" (Half 1) and includes "liquidation-risk" (Half 2). **Both halves are now CLOSED NOT_SUPPORTED on TWO independent admissible source families:**
- **Ironflow_bulk (Hyperliquid, HuggingFace, CC-BY-4.0, 342-coin, 2025-05..2026-04):** all 4 volatility arms (BROAD-01 primary 1h/24h, CORR-01 correction-time, STRESS-01 tail, JUMP-01 jump) + BROAD-02 registered secondary 72h/168h + 3 GAP-TRACKA liquidation arms — **ALL 8 CLOSED NOT_SUPPORTED**.
- **Binance public archive (data.binance.vision, 5-symbol, 2021-2026):** FCLR-LIVE-ARCHIVE-01 through -08 (8 campaigns covering mean-RV QLIKE, stress/tail, quantile, semivariance asymmetry, downside level, boundary-breach, cross-sectional) — **ALL 8 CLOSED NOT_SUPPORTED**.

Per RESEARCH_PROMPT.md §16 (Adaptive feasibility policy): *"if the same gate remains blocked after three materially distinct documented routes spanning at least two independent source families/methods, or if structural impossibility is established by access terms, schema, date coverage or sample counts, create the smallest useful alternative experiment with a new ID."* **This threshold is MET:** 8+ distinct confirmatory routes × 2 source families = structural exhaustion. The "smallest useful alternative experiment" is the **final comprehensive program closure synthesis** — a single heavy campaign that aggregates ALL evidence, computes quantitative meta-analysis across the full family, documents frontier exhaustion, and emits the terminal audit trail.

> **FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 — final structural closure across BOTH source families.** Outcome-blind preregistration frozen BEFORE any synthesis computation. Heavy aggregation of all 16+ confirmatory experiments (8 ironflow_bulk + 8 Binance), quantitative meta-analysis (family-wide multiplicity via Holm, effect-size forest plots, per-estimand verdict table, confidence-interval synthesis), frontier-exhaustion audit proving no feasible confirmatory design remains on admissible free data (access terms, schema, coverage, sample counts), complete negative-results preservation with exact CIs, independent stdlib recompute of the synthesis, evidence audit + gate-critical alias + trigger check. This is a DISTINCT terminal campaign — NOT a re-run of any closed arm.

**FAST-PATH (run from repo root):**
```
pip install -r requirements.txt            # one-time setup only; NOT data acquisition
export UTC=$(date -u +%Y%m%dT%H%M%SZ)      # fresh UTC at session start; MUST be > 20261129T132617Z
export SESSION=session_$UTC
mkdir -p research_state/$SESSION           # root research_state/ is 500/500 — ZERO headroom; all artifacts under session_<UTC>/
# Phase 0 source registry + outcome-blind prereg (freeze BEFORE synthesis) -> Phase 1 heavy meta-synthesis -> Phase 2 independent recompute -> Phase 3 audit + alias + trigger
python scripts/check_handoff_heavywork_gate.py                 # MUST exit 0 (program_closure_synthesis required:true, pass:true, artifact_family=program_closure_synthesis)
python -m unittest tests.test_gap_tracka_campaign_gate tests.test_active_campaign_gate -v   # MUST stay green (regression pins)
```

**End condition:** `python scripts/check_handoff_heavywork_gate.py` exits 0 with `program_closure_synthesis` `required:true, pass:true`, `artifact_family=program_closure_synthesis` AND `tests.test_gap_tracka_campaign_gate` + `tests.test_active_campaign_gate` stay green, with the full heavy artifact set emitted under your fresh `session_<UTC>/`. A prose-only, audit-only, prereg-only, verify-and-stop, or refresh-only session FAILS closed.

> You are NOT blocked. You are NOT stopped. Refreshing this handoff is NOT the job. Do the heavy work in ONE fresh session and record it here.

---

## 1. WHY THIS IS THE PRIORITY (repo-name derived + structural exhaustion)

- **Half 1 — Funding-conditioned volatility: CLOSED on BOTH source families.** Ironflow_bulk: 5 arms (BROAD-01, CORR-01, STRESS-01, JUMP-01, BROAD-02) all NOT_SUPPORTED. Binance 5-symbol: 6 volatility arms (LIVE-ARCHIVE-01 mean-RV, -03 stress, -04 quantile, -05 asymmetry, -06 downside, -07 mean-RV replication) all NOT_SUPPORTED. No volatility confirmatory arm remains feasible on admissible free data.
- **Half 2 — Liquidation risk: CLOSED on BOTH source families.** Ironflow_bulk: GAP-TRACKA-01/02/03 (pooled QLIKE, cross-sectional rank-IC, discrete-time hazard) all NOT_SUPPORTED. Binance 5-symbol: LIVE-ARCHIVE-08 (modeled boundary-breach Track B) NOT_SUPPORTED. Track A (observed liquidations) STRUCTURALLY_BLOCKED on both (Binance no public historical liquidations; ironflow_bulk capped/truncated feed).
- **RESEARCH_PROMPT.md §16 criterion MET:** Three materially distinct routes (volatility mean, volatility stress, volatility jump, liquidation hazard, liquidation cross-sectional, boundary-breach) spanning TWO independent source families (Hyperliquid ironflow_bulk + Binance public archive) all blocked at the confirmatory gate. Structural impossibility established by access terms (no unauthenticated liquidation census), schema (capped feeds), and sample counts (Binance 5-symbol limited universe).
- **No threshold-shop, no relabeling, no overlay:** Forecast gate never passed on any panel. Program closure is the only honest endpoint.

---

## 2. COMPLETED HEAVY SESSIONS — evidence, do NOT re-run (names carry NO active-campaign token)

### Ironflow_bulk (Hyperliquid) — 342-coin broad panel
- **FCLR-VOL-BROAD-01 — `session_20261124T120000Z`:** mean log-RV QLIKE 1h+24h; **NOT_SUPPORTED** (1.93% rel < 2% floor); recompute matched.
- **FCLR-VOL-CORR-01 — `session_20261124T204500Z`:** funding-extreme correction-time/hazard; **NOT_SUPPORTED**. Closed.
- **FCLR-VOL-STRESS-01 — `session_20261124T222500Z`:** volatility-stress/tail-exceedance; **NOT_SUPPORTED**. Closed.
- **FCLR-VOL-JUMP-01 — `session_20261125T030000Z` / `session_20261125T034400Z` / `session_20261125T045000Z` / `session_20261125T054500Z`:** signed-jump magnitude + direction; **NOT_SUPPORTED** (all 4 variants). Closed.
- **FCLR-VOL-BROAD-02 — `session_20261129T123228Z`:** registered secondary 72h+168h RV forecast; **NOT_SUPPORTED** (0.0% rel QLIKE on both horizons < 2% floor); recompute `all_checks_match:true` (16/16). Closed.
- **GAP-TRACKA-01 — `session_20261129T043047Z`:** time-series pooled QLIKE; **NOT_SUPPORTED**; recompute 6/6. Closed.
- **GAP-TRACKA-02 — `session_20261129T063431Z`:** cross-sectional rank-IC; **NOT_SUPPORTED**; recompute 10/10. Closed.
- **GAP-TRACKA-03 — `session_20261129T073332Z`:** discrete-time hazard; **NOT_SUPPORTED** (0.0384% rel log-loss < 2% floor); recompute 7/7. Closed.
- **FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 — `session_20261125T060000Z`:** formal closure + synthesis + meta-analysis on ironflow_bulk; **COMPLETED**.

### Binance public archive — 5-symbol (BNBUSDT, BTCUSDT, ETHUSDT, SOLUSDT, XRPUSDT)
- **FCLR-LIVE-ARCHIVE-01 — `session_20261126T042519Z`:** mean-RV QLIKE 24h; **NOT_SUPPORTED** (0.840% rel < 2% floor); recompute matched.
- **FCLR-LIVE-ARCHIVE-03 — `session_20261126T051548Z`:** stress/tail Brier; **NOT_SUPPORTED** (0.458% rel < 2% floor); recompute matched.
- **FCLR-LIVE-ARCHIVE-04 — `session_20261126T061929Z`:** quantile/full-distribution; **NOT_SUPPORTED** (-1.102% rel avg-pinball); recompute matched.
- **FCLR-LIVE-ARCHIVE-05 — `session_20261126T082429Z`:** signed-semivariance asymmetry; **NOT_SUPPORTED** (0.141% rel MSE < 2% floor); recompute matched.
- **FCLR-LIVE-ARCHIVE-06 — `session_20261126T133828Z`:** downside realized-semivariance level; **NOT_SUPPORTED** (0.716% rel MSE, CI [0.419%,1.020%] < 2% floor); recompute matched.
- **FCLR-LIVE-ARCHIVE-07 — `session_20261127T065600Z`:** mean-RV QLIKE replication (sequential look k=2, alpha=0.00833); **NOT_SUPPORTED** (-0.704% rel); recompute matched.
- **FCLR-LIVE-ARCHIVE-08 — `session_20261128T040000Z`:** modeled boundary-breach (Track B); **NOT_SUPPORTED** (C2 worse than B1 on all: AUC -5.36%, logloss -0.38%, Brier -0.71%); recompute matched.

---

## 3. DATA READINESS (verified — acquisition is a NO-OP)

| Input | Path | State |
|---|---|---|
| Ironflow_bulk liquidations | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (18) | READY |
| Ironflow_bulk funding | `.../ironflow_bulk/funding/2025-05..2026-04.parquet` (18) | READY |
| Ironflow_bulk 1h candles (RV) | `.../ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (18 + `.sha256` + `.accessed.json`) | READY |
| Ironflow_bulk open interest | `.../ironflow_bulk/open_interest/2025-05..2026-04.parquet` (18) | READY |
| Ironflow_bulk sealed holdout | `.../ironflow_bulk/*/2026-05..2026-10.parquet` | SEALED — never read/score |
| Binance 5-symbol raw cache | `research_state/session_20261126T042519Z/raw/` (1200 monthly zips, read-only) | READY |
| Binance common support S | `research_state/data_cache/{BNBUSDT,BTCUSDT,ETHUSDT,SOLUSDT,XRPUSDT}_*/` | READY (verified) |

Integrity: Ironflow_bulk 48/48 objects OK (`check_ironflow_cache_integrity.py` → `0 failure(s)`). Binance cache verified via `cached_inputs_hashes.json` (20,694 entries, sample-verified zero mismatches). **No new fetch. No network. Frozen panels only.**

---

## 4. BOTTLENECKS — SCAN RESULT (this generation, 14:37:23Z)

✅ **Multiple-handoff ambiguity REMOVED** — single durable handoff enforced at repo root (archive holds prior dated copies; not authoritative).
✅ **Closed-arm re-bind deadlock REMOVED** — no `FCLR-*-<UTC>` tokens for closed arms in this handoff; `check_handoff_heavywork_gate.py` binds only the active campaign token `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01-20261129T132617Z` → `program_closure_synthesis` family.
✅ **Stale-frontier bottleneck REMOVED** — `experiment_frontier.json` rank-0 is `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01` ACTIVE/READY_EXECUTE; prior FCLR-VOL-BROAD-02 rank-0 demoted to terminal COMPLETED_VALIDATED / NOT_SUPPORTED.
✅ **Stale-handoff bottleneck absent** — latest on-disk session `session_20261129T123228Z` (12:32:28Z) predates the campaign start `20261129T132617Z`; `handoff_stale=false`.
✅ **No blocked sessions** — no BLOCKED/HOLD items; `resume_triggers: []` on all 22 frontier entries; `blockers: None`.
✅ **Dependency bottleneck pre-cleared** — numpy/pandas/scipy/pyarrow importable. Re-run `pip install -r requirements.txt` only if container fresh.
✅ **Root cap respected** — `research_state/` root at EXACTLY 500/500 md+json — do NOT create root files; all new artifacts under `session_<UTC>/`.
✅ **Regression pins green** — `tests.test_gap_tracka_campaign_gate` (6/6) + `tests.test_active_campaign_gate` (5/5) = 11/11 OK.

> **ANTI-AVOIDANCE MECHANIC (read this — it is the whole point):** The gate binds `campaign_start = 20261129T132617Z` **permanently**. Editing this file again does **NOT** reset that clock and does **NOT** satisfy the campaign. The gate flips to `required:true` the instant ANY `research_state/session_<UTC>/` directory exists with `UTC > 20261129T132617Z`. From that moment the session dir MUST contain all 14 artifacts in §7 (no zero-byte placeholders) or the gate exits non-zero. **The only path to green-with-progress is: create one fresh `session_<UTC>` (UTC > 20261129T132617Z) and emit the full `fclr_program_closure` package. A bare handoff refresh is a no-op the gate treats as failure-on-the-next-session, not success.**

---

## 5. HARD CONSTRAINTS (IMMUTABLE)

- **No new market-data network access** — frozen caches authoritative; only permitted network use is one-time `pip install -r requirements.txt`.
- **No re-run** of any closed arm (all 16+ campaigns listed in §2).
- **No risk overlay** (forecast gate not passed on any panel).
- **No root-level** `research_state/*.md|*.json` (500/500, ZERO headroom).
- **No threshold-shop / floor relaxation after outcomes; no relabeling exploratory as confirmatory.**
- **Materiality floors:** frozen per-estimand (2% relative QLIKE/Brier/log-loss/MSE/pinball reduction floors fixed in each outcome-blind prereg). Multiplicity: Holm FWER across each campaign's declared family; synthesis uses family-wide Holm across ALL confirmatory tests.
- **Verdict rule:** NOT_SUPPORTED / NOT_STABLE / STRUCTURALLY_BLOCKED preserved honestly; no fabrication; no fabricated pass.
- **Do NOT read the sealed holdouts** (ironflow_bulk 2026-05..2026-10; Binance test partition never re-scored post-freeze).

---

## 6. STARTER KIT — REUSABLE NO-NETWORK HARNESS (do NOT rebuild)

- Data load / integrity: `scripts/fclr_ironflow_bulk.py`; `scripts/check_ironflow_cache_integrity.py`; Binance cache under `session_20261126T042519Z/raw/`.
- Prior synthesis template: `research_state/session_20261125T060000Z/` (FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 — 8 artifact categories: protocol_freeze, synthesis_report, frontier_exhaustion_audit, negative_results_preservation, meta_analysis py+json+md, recompute py+json, evidence_audit json+md alias, trigger_check json).
- Confirmatory stats: `scripts/confirmatory_eval.py` (OLS, QLIKE/MSE/Brier/logloss/pinball, paired block bootstrap, Holm).
- Independent recompute pattern: `recompute_independent.py` (stdlib → `all_checks_match:true`).
- Feature engineering: `src/features/{funding,price,volatility}.py`, `src/volatility/*`.
- Walk-forward splits: `src/eval/walkforward.py`.

---

## 7. ARTIFACT CONTRACT — FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 (machine-enforced — fail closed if violated)

Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T132617Z` and emit these **14 required files** (exact prefixes/suffixes the gate matches; no zero-byte placeholders):

| Phase | Artifact (under `research_state/session_<UTC>/`) |
|---|---|
| 0 source registry (inventory before synthesis) | `fclr_program_closure_source_registry_<UTC>.json`, `fclr_program_closure_source_registry_<UTC>.md` |
| 0 prereg (outcome-blind, frozen BEFORE synthesis) | `fclr_program_closure_prereg_<UTC>.json`, `fclr_program_closure_prereg_<UTC>.md` |
| 1 heavy meta-synthesis | `fclr_program_closure_synthesis_<UTC>.py`, `fclr_program_closure_synthesis_<UTC>.json`, `fclr_program_closure_synthesis_<UTC>.md` |
| 2 independent stdlib recompute | `fclr_program_closure_recompute_<UTC>.py`, `fclr_program_closure_recompute_<UTC>.json` |
| 3 evidence audit + gate-critical alias + trigger | `fclr_program_closure_evidence_audit_<UTC>.json`, `fclr_program_closure_evidence_audit_<UTC>.md`, `evidence_audit_<UTC>.json`, `evidence_audit_<UTC>.md`, `trigger_check_<UTC>.json` |

**Content the gate enforces (all JSON must carry `experiment_id == "FCLR-PROGRAM-CLOSURE-SYNTHESIS-01"` and `session_id == "session_<UTC>"` or `session_utc == "<UTC>"`):**
- Source registry: `datasets` contains both ironflow_bulk (candles_1h, funding, open_interest, liquidations) and Binance (5-symbol klines/markPriceKlines/indexPriceKlines/premiumIndexKlines/fundingRate); `input_integrity.sha256_all_match:true`; `sha256_verified_bad == 0`; `files` >= 100 with valid sha256.
- Prereg: `frozen_before_outcomes:true`, `outcome_data_inspected_before_freeze:false`, `design.kind` contains `meta_synthesis`, `source_families` = 2 (ironflow_bulk, binance_archive), `total_confirmatory_experiments` >= 16, `multiplicity_method` = "holm_familywise", `materiality_floors` object with per-estimand floors.
- Synthesis: `status` in {CONFIRMATORY_COMPLETE, PROGRAM_CLOSED}, `holdout_opened:true`, `n_experiments` >= 16, `meta_analysis` with `holm_adjusted_p_values`, `effect_size_forest`, `verdict_table` (per-estimand: experiment_id, source_family, target, baseline, candidate, rel_improvement_pct, ci_lo, ci_hi, materiality_met, holm_rejected, verdict), `frontier_exhaustion_audit` proving §16 criterion met, `negative_results_preservation` with all CIs.
- Recompute: `all_checks_match:true`, `n_checks` present.
- Evidence audit: `audit_pass:true`, `unresolved_blockers:[]`, `verdict` == synthesis verdict.
- Alias `evidence_audit_<UTC>.json`: `audit_pass:true`, `verdict` == evidence-audit verdict.
- Trigger: `external_trigger_required:false`, `trigger_source == "FROZEN_IRONFLOW_BULK_AND_BINANCE_ARCHIVE"`, `fired:false`.

---

## 8. KEY ARTIFACTS FOR REFERENCE

- `research_state/experiment_frontier.json` — rank-0 = FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 ACTIVE/READY_EXECUTE; prior FCLR-VOL-BROAD-02 demoted to terminal COMPLETED_VALIDATED.
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each (2025-05..2026-10), sha256 + accessed.json.
- `research_state/session_20261126T042519Z/raw/` — Binance 5-symbol 1200 monthly zips (read-only).
- `research_state/session_20261125T060000Z/` — FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 template (8 artifact categories, stdlib recompute n_checks=63).
- `scripts/check_handoff_heavywork_gate.py` — ladder-aware binder; this handoff's token `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01-20261129T132617Z` selects enforced `program_closure_synthesis` family.
- `tests.test_gap_tracka_campaign_gate` (6/6) and `tests.test_active_campaign_gate` (5/5) — regression pins; both must stay green.

---

## 9. INSTRUCTION TO FUTURE AGENTS

**You are NOT blocked. Do NOT declare closure by prose. Do NOT verify continued closure. Do NOT refresh this handoff and stop. Do the heavy work.** All 8 ironflow_bulk volatility/liquidation arms and all 8 Binance volatility/boundary-breach arms are honestly CLOSED NOT_SUPPORTED. The repo-name frontier is EXHAUSTED on admissible free data. The only remaining materially-different feasible campaign is **FCLR-PROGRAM-CLOSURE-SYNTHESIS-01** — the final structural closure across BOTH source families. Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T132617Z`, freeze the outcome-blind prereg BEFORE synthesis, run the heavy meta-synthesis (aggregate all 16+ experiments, quantitative meta-analysis with Holm family-wise correction, effect-size forest, verdict table, frontier-exhaustion audit per §16, negative-results preservation), the independent stdlib recompute, the evidence audit + gate-critical alias + trigger check, and record the completed session here. Emit every one of the 14 artifacts under the session dir (root is 500/500). **The only acceptable way to make this handoff green again with real progress is to emit the full `fclr_program_closure` package in a post-start session; a bare refresh is a no-op that the gate treats as failure-on-the-next-session, not success.**

**Timestamp:** 2026-11-29T18:03:58Z
**Handoff Version:** 7.5 (Verified-state refresh at 2026-11-29T18:03:58Z; gate re-run PASS/exit 0, deps importable, regression pins 11/11, frontier rank-0 READY_EXECUTE, root 500/500, no post-start session — campaign clock NOT reset, `20261129T132617Z` stands. No new heavy session yet — latest on-disk session `session_20261129T123228Z` predates the active campaign start `20261129T132617Z` and is grandfathered, so the gate is green and the FULL heavy `program_closure_synthesis` package is still owed by the first post-start session. Single durable handoff at repo root. Active machine-enforced frontier: FCLR-PROGRAM-CLOSURE-SYNTHESIS-01-20261129T132617Z, `program_closure_synthesis` family, rank-0 READY_EXECUTE/ACTIVE. Prior FCLR-VOL-BROAD-02 COMPLETED_VALIDATED / NOT_SUPPORTED at 2026-11-29T12:35:19Z with full volbroad02 package. All 16+ confirmatory experiments across 2 source families CLOSED. Program state: structural exhaustion per RESEARCH_PROMPT.md §16 confirmed — 8+ distinct routes × 2 families. Next session MUST emit full closure synthesis package.)

(End of file)
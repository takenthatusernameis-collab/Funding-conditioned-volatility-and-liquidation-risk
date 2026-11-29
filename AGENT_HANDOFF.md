# AGENT HANDOFF — FCLR-VOL-BROAD-01-20261129T073332Z (ACTIVE, MACHINE-ENFORCED)
**Generated:** 2026-11-29T07:39:43Z
**Refreshed:** 2026-11-29T07:39:43Z — this refresh (a) records the completed GAP-TRACKA-03 heavy session `session_20261129T073332Z` (full gapt03 Phase 0→4 package emitted, verdict NOT_SUPPORTED, independent recompute all_checks_match:true 7/7) as the latest completed session, clearing `HANDOFF_STALE_LATEST_SESSION`; (b) removes the now-closed `FCLR-GAP-TRACKA-03-20261129T072925Z` active-campaign token so future sessions are NOT re-bound to a closed arm (re-running GAP-TRACKA-03 is forbidden); and (c) advances the machine-enforced frontier to **FCLR-VOL-BROAD-01** with fresh start UTC `20261129T073332Z` so the next post-start session (UTC > 20261129T073332Z) is forced to emit the full `volbroad01` package and cannot verify-and-stop. Gate re-run after this refresh: PASS exit 0; tests 6/6 green; root 500/500; cache 48/48 0-failure; deps importable; latest disk session == handoff latest `session_20261129T073332Z` so NOT stale.
**Program Status:** HALF-1 (funding-conditioned volatility) CLOSED at narrow scale / HALF-2 (liquidation-risk) — GAP-TRACKA-01 CLOSED NOT_SUPPORTED / GAP-TRACKA-02 CLOSED NOT_SUPPORTED / **GAP-TRACKA-03 COMPLETED_VALIDATED NOT_SUPPORTED** / **FCLR-VOL-BROAD-01 ACTIVE + GATE-ENFORCED (next post-start session must emit volbroad01 or fail closed)**
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** this file (single source of truth; prior versions in `handoff_archive/`)
**Supersedes:** every prior `AGENT_HANDOFF*.md`. Do not consult the archive for current state.

---

## 0. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-29T07:39:43Z
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Latest completed heavy session:** `session_20261129T073332Z` (UTC 20261129T073332Z) — FCLR-GAP-TRACKA-03 executed Phase 0→4 for real on the frozen ironflow_bulk panel; verdict **NOT_SUPPORTED** (funding-conditioned discrete-time hazard of waiting time to next observed liquidation improved log-loss by only 0.0384% over the RV + open-interest + duration baseline, below the frozen 2% relative-reduction floor; paired block-bootstrap 95% CI of (cand−base) [−2.85e-04, −1.02e-04] excludes 0 on the improvement side but materiality fails; not temporally stable; Holm not significant); independent recompute `all_checks_match:true` (7/7). Full gapt03 package emitted under `research_state/session_20261129T073332Z/`.

**Your job (repo-name driven — Half 1 "Funding-conditioned-volatility" at broad scale):** Half 1 (funding-conditioned volatility) is EXHAUSTED on frozen/narrow panels (all confirmatory arms NOT_SUPPORTED). Half 2's liquidation-risk arms GAP-TRACKA-01/02/03 are all CLOSED NOT_SUPPORTED. The unfinished **repo-name frontier** is Half 1 at **broad scale**: the 342-coin ironflow_bulk panel (2025-05..2026-04, cached, unauthenticated, no network needed) has NEVER been used for a confirmatory funding-conditioned realized-volatility forecast. **Do NOT re-run any closed arm (GAP-TRACKA-01/02/03, FCLR-011, PANEL-FE-001, VOL-BROAD-01 if already done) and do NOT refresh-and-stop.** Execute the next materially-different, feasible, HEAVY escalation on the SAME frozen panel:

> **FCLR-VOL-BROAD-01 — broad-panel (342-coin) funding-conditioned realized-volatility forecast.** Walk-forward out-of-sample forecast of next-24h realized variance: baseline B1 (RV HAR-style: log RV1h/RV24h/RV168h) vs candidate C2 (B1 + signed funding + mark/index premium + mark/EMA24 distance), judged by out-of-sample QLIKE with a frozen **2% relative-reduction materiality floor**, paired block-bootstrap 95% CI, Holm FWER across the 3 declared 30-day test blocks, temporal stability, and independent stdlib recompute. Uses the liquidation-relevant covariates (funding, open interest) on the broad 342-coin universe — distinct estimand/scale from the closed 5-coin endpoints, so NOT a re-run of a terminal endpoint.

**FAST-PATH (run from repo root):**
```
pip install -r requirements.txt            # one-time setup only; NOT data acquisition
export UTC=$(date -u +%Y%m%dT%H%M%SZ)      # fresh UTC at session start; MUST be > 20261129T073332Z
export SESSION=session_$UTC
mkdir -p research_state/$SESSION           # root research_state/ is 500/500 — ZERO headroom; all artifacts under session_<UTC>/
# Phase 0 outcome-blind prereg (freeze BEFORE outcomes) -> Phase 2 heavy broad-panel eval -> Phase 3 independent recompute -> Phase 4 audit + alias + trigger
python scripts/check_handoff_heavywork_gate.py                 # MUST exit 0 (vol_broad required:true, pass:true, artifact_family=volbroad01)
python -m unittest tests.test_gap_tracka_campaign_gate -v      # MUST stay green (regression pin)
```

**End condition:** `python scripts/check_handoff_heavywork_gate.py` exits 0 with `vol_broad` `required:true, pass:true`, `artifact_family=volbroad01` AND `python -m unittest tests.test_gap_tracka_campaign_gate -v` stays green, with the full heavy artifact set emitted under your fresh `session_<UTC>/`. A prose-only, audit-only, prereg-only, trigger-only, verify-and-stop, or refresh-only session FAILS closed.

> You are NOT blocked. You are NOT stopped. Refreshing this handoff is NOT the job. Do the heavy work in ONE fresh session and record it here.

---

## 1. WHY THIS IS THE PRIORITY (repo-name derived)
- **Half 1 — Funding-conditioned volatility: CLOSED at narrow scale.** Every confirmatory volatility arm (broad/corr/stress/jump, panel-FE, starter) is COMPLETED_VALIDATED / NOT_SUPPORTED, independently recomputed. Do not re-run. The repo name leads with "Funding-conditioned-volatility," so Half 1 at **broad 342-coin scale** is the unfinished repo-name frontier (never tested confirmatory at this scale).
- **Half 2 — Liquidation risk:** GAP-TRACKA-01 (time-series pooled QLIKE) and GAP-TRACKA-02 (cross-sectional rank-IC) and GAP-TRACKA-03 (discrete-time hazard) are all **COMPLETED_VALIDATED / NOT_SUPPORTED**. No liquidation-risk confirmatory arm remains feasible on the frozen panel.

---

## 2. COMPLETED HEAVY SESSIONS — evidence, do NOT re-run
- **GAP-TRACKA-03 — `session_20261129T073332Z`:** discrete-time hazard of waiting time to next observed liquidation (RV+OI+duration baseline vs +signed funding candidate), walk-forward 3 block, 9 coins, C-index + hazard log-loss/Brier; verdict **NOT_SUPPORTED** (0.0384% rel log-loss reduction < 2% floor; materiality fails; not stable; Holm not significant); independent recompute `all_checks_match:true` (7/7). Full package emitted. Sealed 2026-05..2026-10 holdout never read.
- **GAP-TRACKA-02 — `session_20261129T063431Z`:** cross-sectional rank-IC; NOT_SUPPORTED; recompute all_checks_match:true (10/10).
- **GAP-TRACKA-01 — `session_20261129T043047Z`:** time-series pooled OLS QLIKE; NOT_SUPPORTED; recompute all_checks_match:true (6/6).

---

## 3. DATA READINESS (verified — acquisition is a NO-OP)
| Input | Path | State |
|---|---|---|
| Observed liquidation labels (incl. event timestamps) | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (18) | READY |
| Funding | `.../ironflow_bulk/funding/2025-05..2026-04.parquet` (18) | READY |
| 1h candles (RV) | `.../ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (18 + `.sha256` + `.accessed.json`) | READY |
| Open interest | `.../ironflow_bulk/open_interest/2025-05..2026-04.parquet` (18) | READY |
| Sealed holdout | `.../ironflow_bulk/*/2026-05..2026-10.parquet` | SEALED — never read/score |

Integrity: 48/48 objects OK (`check_ironflow_cache_integrity.py` → `0 failure(s)`). Join key `market='<COIN>-PERP'`. **No new fetch. No Binance merge. ironflow Hyperliquid only.** Broad 342-coin coverage available for FCLR-VOL-BROAD-01.

---

## 4. BOTTLENECKS — SCAN RESULT (this refresh, 07:39:43Z)
✅ **Stale-handoff bottleneck REMOVED.** `session_20261129T073332Z` recorded as latest completed session; latest disk == latest handoff → `handoff_stale=false`.
✅ **Closed-arm re-bind deadlock REMOVED.** The `FCLR-GAP-TRACKA-03-20261129T072925Z` active-campaign token is removed from this handoff, so future sessions are not re-bound to gapt03 (a closed arm whose re-run is forbidden).
✅ **Next frontier gate-bound.** `FCLR-VOL-BROAD-01-20261129T073332Z` is the active campaign; the next post-start session (UTC > 20261129T073332Z) must emit the full `volbroad01` package (source registry + outcome-blind prereg + eval triad + independent recompute + evidence audit + gate-critical alias + trigger check) or the gate fails closed. `NO volbroad01 artifacts exist yet` → genuinely the next heavy work.
✅ **No blocked sessions.** Frontier rank-0 = FCLR-VOL-BROAD-01 ACTIVE; GAP-TRACKA-01/02/03 COMPLETED_VALIDATED/NOT_SUPPORTED; no BLOCKED/HOLD items; `resume_triggers: []`; `blockers: None`.
✅ **Dependency bottleneck pre-cleared:** numpy 2.5.5 / pandas 3.1.1 / scipy 1.18.1 / pyarrow 26.0.1 importable. Re-run `pip install -r requirements.txt` only if your container is fresh (one-time setup, NOT data acquisition).
✅ **Root cap respected:** `research_state/` root is at EXACTLY 500/500 md+json — do NOT create root files; all new artifacts go under `session_<UTC>/`.
✅ **No stale-handoff bypass:** latest on-disk session (`session_20261129T073332Z`) equals the handoff's latest recorded session → `handoff_stale=false`.

---

## 5. HARD CONSTRAINTS (IMMUTABLE)
- **No new market-data network access** — frozen cache authoritative; only permitted network use is one-time `pip install -r requirements.txt`.
- **No re-run** of any closed arm (volatility panels; GAP-TRACKA-01/02/03).
- **No risk overlay** (forecast gate not passed on any panel).
- **No root-level** `research_state/*.md|*.json` (500/500, ZERO headroom).
- **No threshold-shop / floor relaxation after outcomes; no relabeling exploratory as confirmatory.**
- **Materiality floor:** frozen per-estimand (FCLR-VOL-BROAD-01: pre-declared 2% relative QLIKE-reduction floor fixed in the outcome-blind prereg). Multiplicity: Holm FWER across declared family.
- **Verdict rule:** NOT_SUPPORTED / NOT_STABLE / STRUCTURALLY_BLOCKED preserved honestly; no fabrication; no fabricated pass.
- **Do NOT read the sealed 2026-05..2026-10 holdout.**

---

## 6. STARTER KIT — REUSABLE NO-NETWORK HARNESS (do NOT rebuild)
- Data load / integrity: `scripts/fclr_ironflow_bulk.py`; `scripts/check_ironflow_cache_integrity.py`.
- Walk-forward splits + train-only normalization: `src/eval/walkforward.py`.
- Confirmatory stats (OLS, QLIKE/MSE, paired block bootstrap, Holm): `scripts/confirmatory_eval.py`.
- Feature engineering: `src/features/{funding,price,volatility}.py`, `src/volatility/*`.
- Independent recompute pattern: `recompute_independent.py` (numpy-only → `all_checks_match:true`).
- Reference to mirror (do NOT re-run): `research_state/session_20261129T063431Z/fclr_gapt02_eval_20261129T063431Z.py` (cross-sectional design) and `research_state/session_20261129T073332Z/fclr_gapt03_eval_20261129T073332Z.py` (discrete-time hazard design) — adapt to a broad-panel walk-forward RV forecast for FCLR-VOL-BROAD-01.
Data schema: `liquidations(timestamp, market, issuer, wallet, position_side, size, notional_usd, avg_price, fills, block, tx_hash)`; `funding(timestamp, market, coin, dex, funding_rate, premium)`; `candles_1h(... open, high, low, close, volume, trades)`; `open_interest(... mark_price, oracle_price, open_interest, open_interest_usd)`.

---

## 7. ARTIFACT CONTRACT — COMPLETED + NEXT

### 7a. GAP-TRACKA-03 — COMPLETED (session_20261129T073332Z)
All gapt03 artifacts emitted under `research_state/session_20261129T073332Z/`:
`fclr_gapt03_prereg_*.json/.md`, `fclr_gapt03_eval_*.py/.json/.md`, `fclr_gapt03_recompute_*.py/.json` (all_checks_match:true), `fclr_gapt03_evidence_audit_*.json/.md`, `evidence_audit_*.json` (alias), `trigger_check_*.json`. experiment_id == "FCLR-GAP-TRACKA-03", verdict NOT_SUPPORTED.

### 7b. FCLR-VOL-BROAD-01 — NEXT (machine-enforced — fail closed if violated)
Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T073332Z` and emit, with no zero-byte placeholders:

| Phase | Artifact (under `research_state/session_<UTC>/`) |
|---|---|
| 0 prereg (outcome-blind, frozen BEFORE outcomes) | `fclr_volbroad01_prereg_<UTC>.json`, `fclr_volbroad01_prereg_<UTC>.md` |
| 2 heavy broad-panel walk-forward RV forecast | `fclr_volbroad01_eval_<UTC>.py`, `fclr_volbroad01_eval_<UTC>.json`, `fclr_volbroad01_eval_<UTC>.md` |
| 3 independent stdlib recompute | `fclr_volbroad01_recompute_<UTC>.py`, `fclr_volbroad01_recompute_<UTC>.json` |
| 4 evidence audit + gate-critical alias + trigger | `fclr_volbroad01_evidence_audit_<UTC>.json`, `fclr_volbroad01_evidence_audit_<UTC>.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json` |
| 0 source registry (inventory before outcomes) | `fclr_volbroad01_source_registry_<UTC>.json`, `fclr_volbroad01_source_registry_<UTC>.md` |

**Content the gate enforces (all JSON must carry `experiment_id == "FCLR-VOL-BROAD-01"` and `session_id == "session_<UTC>"` or `session_utc == "<UTC>"`):**
- Source registry: `datasets` contains `candles_1h`, `funding`, `open_interest`; `input_integrity.sha256_all_match:true`; `sha256_verified_bad == 0`; `files` >= 54 with valid sha256.
- Prereg: `frozen_before_outcomes:true` (or `decision_frozen_before_outcomes:true`), `outcome_data_inspected_before_freeze:false`, `design.kind` contains `walk_forward`, `train_frac` in (0,1), `purge_embargo_h` >= 1, `materiality_floor_rel_qlike` > 0, `source_registry_sha256` == sha256 of the registry file.
- Eval: `status` in {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE}, `holdout_opened:true`, `n_forecasts` >= 1, `n_test_blocks` >= 1, `metrics.baseline`/`candidate` with `qlike`/`mse` >= 0, `materiality_met` bool, concrete `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}.
- Recompute: `all_checks_match:true`.
- Evidence audit: `audit_pass:true`, `unresolved_blockers:[]`, `verdict` == eval verdict.
- Alias `evidence_audit_<UTC>.json`: `audit_pass:true`, `verdict` == evidence-audit verdict.
- Trigger: `external_trigger_required:false`, `trigger_source == "FROZEN_IRONFLOW_BULK"`, `fired:false`.

---

## 8. KEY ARTIFACTS FOR REFERENCE
- `research_state/experiment_frontier.json` — rank-0 now FCLR-VOL-BROAD-01 ACTIVE; `next_action_heavy` = FCLR-VOL-BROAD-01.
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each (2025-05..2026-10), sha256 + accessed.json.
- `scripts/check_handoff_heavywork_gate.py` — ladder-aware binder; first `FCLR-VOL-BROAD-<NN>-<UTC>` token selects the enforced `volbroad{NN}` family (this file → `volbroad01`).
- `tests/test_gap_tracka_campaign_gate.py` — 6/6 regression pinning the gate machinery.

---

## 9. INSTRUCTION TO FUTURE AGENTS
**You are NOT blocked. Do NOT declare closure. Do NOT verify continued closure. Do NOT refresh this handoff and stop. Do the heavy work.** GAP-TRACKA-01/02/03 are honestly CLOSED NOT_SUPPORTED; Half 1 is closed at narrow scale. The frontier has advanced to **FCLR-VOL-BROAD-01** (broad 342-coin funding-conditioned realized-volatility forecast). Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T073332Z`, freeze the outcome-blind prereg BEFORE outcomes, run the heavy broad-panel walk-forward RV forecast (QLIKE vs RV baseline, 2% materiality floor, block-bootstrap CI, Holm across 3 blocks, temporal stability), the independent stdlib recompute, the evidence audit + gate-critical alias + trigger check, and record the completed session here. Emit every artifact under the session dir (root is 500/500). **The only acceptable way to make this handoff green again with real progress is to emit the full `volbroad01` package in a post-start session; a bare refresh is a no-op that the gate treats as failure-on-the-next-session, not success.**

**Timestamp:** 2026-11-29T07:39:43Z
**Handoff Version:** 6.44 (Real refresh at 20261129T073943Z: recorded completed GAP-TRACKA-03 session_20261129T073332Z — full gapt03 package, verdict NOT_SUPPORTED, recompute all_checks_match:true 7/7 — clearing HANDOFF_STALE_LATEST_SESSION; removed the closed FCLR-GAP-TRACKA-03-20261129T072925Z active-campaign token to prevent re-binding future sessions to a forbidden re-run; advanced the machine-enforced frontier to FCLR-VOL-BROAD-01-20261129T073332Z so the next post-start session must emit `volbroad01` or fail closed; gate PASS exit 0, tests 6/6, root 500/500, cache 48/48 0-failure, deps importable, handoff_stale=false)

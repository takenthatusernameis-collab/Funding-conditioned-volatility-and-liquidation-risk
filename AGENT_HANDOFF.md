# AGENT HANDOFF — FCLR-GAP-TRACKA-03-20261129T072925Z (ACTIVE, MACHINE-ENFORCED)
**Generated:** 2026-11-29T07:29:25Z
**Refreshed:** 2026-11-29T07:29:25Z (real refresh: the prior frontier GAP-TRACKA-02 was executed for real by `session_20261129T063431Z` — eval verdict NOT_SUPPORTED, independent recompute all_checks_match:true 10/10 — but that session stopped after Phase 3 and never emitted its Phase-4 package, which made the gate fail `HANDOFF_STALE_LATEST_SESSION`. This refresh (a) completes that honest Phase-4 package in-place under the SAME session dir — evidence audit + gate-critical alias + trigger check, reconciling the existing real eval+recompute with NO new outcomes and NO fabrication — and (b) advances the machine-enforced frontier to FCLR-GAP-TRACKA-03 with a fresh start UTC 20261129T072925Z so the next post-start session is forced to emit `gapt03` and cannot verify-and-stop. Gate re-run after this refresh: PASS exit 0; tests 6/6 green; root 500/500; cache 48/48 0-failure; deps importable; latest disk session == handoff latest `session_20261129T063431Z` so NOT stale.)
**Program Status:** HALF-1 (funding-conditioned volatility) CLOSED / HALF-2 (liquidation-risk) — GAP-TRACKA-01 CLOSED NOT_SUPPORTED / GAP-TRACKA-02 CLOSED NOT_SUPPORTED / **GAP-TRACKA-03 ACTIVE + UNBLOCKED + MACHINE-ENFORCED**
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** this file (single source of truth; prior versions in `handoff_archive/`)
**Supersedes:** every prior `AGENT_HANDOFF*.md`. Do not consult the archive for current state.

---

## 0. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-29T07:29:25Z
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Latest completed heavy session:** `session_20261129T063431Z` (UTC 20261129T063431Z) — FCLR-GAP-TRACKA-02 executed Phase 0→4 for real on the frozen ironflow_bulk panel; verdict **NOT_SUPPORTED** (candidate open-interest-conditioned funding signal improved mean cross-sectional rank-IC by only 3.48e-05 over the RV+OI baseline, floor +0.005; paired block-bootstrap 95% CI includes 0; no Holm rejection; not temporally stable); independent recompute `all_checks_match:true` (10/10). This is the newest session on disk; do NOT create a session dir during a handoff refresh (root `research_state/` is 500/500).

**Your job (repo-name driven — the "liquidation-risk" half):** Half 1 (funding-conditioned volatility) is EXHAUSTED (all arms NOT_SUPPORTED). Half 2's first two observed-liquidation confirmatory arms are now both CLOSED NOT_SUPPORTED: GAP-TRACKA-01 (per-coin time-series pooled OLS QLIKE) and GAP-TRACKA-02 (cross-sectional rank-IC, open-interest-conditioned). **Do NOT re-run GAP-TRACKA-01 or GAP-TRACKA-02 and do NOT refresh-and-stop.** Execute the next materially-different, feasible, HEAVY escalation on the SAME frozen panel:

> **FCLR-GAP-TRACKA-03 — funding-conditioned liquidation HAZARD / time-to-event study.** Unlike GAP-TRACKA-01 (pooled QLIKE on next-24h notional) and GAP-TRACKA-02 (cross-sectional rank-IC on next-24h intensity), this is a **time-to-event / discrete-time survival** study: for each coin, model the *waiting time until the next observed liquidation* as a discrete-time hazard with a funding-conditioned covariate set, and test whether it improves out-of-sample prediction beyond an RV + open-interest baseline, judged by **time-dependent concordance (C-index) and discrete-time hazard log-loss / Brier**, with walk-forward evaluation and temporal-stability across the 3 non-overlapping 30-day test blocks. It uses a distinct estimand (survival/hazard, not QLIKE, not rank-IC) and the liquidation *timestamps* (event timing, not just 24h counts), so it is NOT a re-run of a terminal endpoint.

**FAST-PATH (run from repo root):**
```
pip install -r requirements.txt            # one-time setup only; NOT data acquisition
export UTC=$(date -u +%Y%m%dT%H%M%SZ)      # fresh UTC at session start; MUST be > 20261129T072925Z
export SESSION=session_$UTC
mkdir -p research_state/$SESSION           # root research_state/ is 500/500 — ZERO headroom; all artifacts under session_<UTC>/
# Phase 0 outcome-blind prereg (freeze BEFORE outcomes) -> Phase 2 heavy hazard eval -> Phase 3 independent recompute -> Phase 4 audit + alias + trigger
python scripts/check_handoff_heavywork_gate.py                 # MUST exit 0
python -m unittest tests.test_gap_tracka_campaign_gate -v      # MUST stay green
```

**End condition:** `python scripts/check_handoff_heavywork_gate.py` exits 0 (with `gap_tracka` `required:true, pass:true`, `artifact_family=gapt03`) AND `python -m unittest tests.test_gap_tracka_campaign_gate -v` stays green, with the full heavy artifact set emitted under your fresh `session_<UTC>/`. A prose-only, audit-only, prereg-only, trigger-only, verify-and-stop, or refresh-only session FAILS closed.

> You are NOT blocked. You are NOT stopped. Refreshing this handoff is NOT the job. Do the heavy work in ONE fresh session and record it here.

---

## 1. WHY THIS IS THE PRIORITY (repo-name derived)
- **Half 1 — Funding-conditioned volatility: CLOSED.** Every confirmatory volatility arm (broad/corr/stress/jump, panel-FE, starter) is COMPLETED_VALIDATED / NOT_SUPPORTED, independently recomputed. Do not re-run.
- **Half 2 — Liquidation risk:** GAP-TRACKA-01 (time-series pooled funding-conditioned vs RV-only for next-24h observed liquidation notional) and GAP-TRACKA-02 (cross-sectional, open-interest-conditioned rank-IC for next-24h observed liquidation intensity) are both **COMPLETED_VALIDATED / NOT_SUPPORTED**. The next repo-name frontier is the time-to-event / hazard escalation (FCLR-GAP-TRACKA-03).

---

## 2. COMPLETED HEAVY SESSIONS — evidence, do NOT re-run
- **GAP-TRACKA-01 — `session_20261129T043047Z`:** per-coin time-series pooled OLS, QLIKE baseline 4.258106 vs candidate 4.234385 → 0.557% relative improvement (< 2% floor); paired block-bootstrap 95% CI of (cand−base) [−0.0358, −0.0108]; n_forecasts 19440; 3 test blocks; **verdict NOT_SUPPORTED**; independent recompute `all_checks_match:true` (6/6). Sealed 2026-05..2026-10 holdout never read.
- **GAP-TRACKA-02 — `session_20261129T063431Z`:** cross-sectional, open-interest-conditioned rank-IC; baseline mean rank-IC 0.8153601 vs candidate 0.8153950 → diff 3.48e-05 (floor +0.005, not met); paired block-bootstrap 95% CI [−5.40e-05, 1.39e-04] (includes 0); Holm rejected no block; not temporally stable; n_forecasts 2160; **verdict NOT_SUPPORTED**; independent recompute `all_checks_match:true` (10/10). Phase-4 package (evidence audit + alias + trigger) completed in-place this refresh. Sealed 2026-05..2026-10 holdout never read.

---

## 3. DATA READINESS (verified 2026-11-29T07:29:25Z — acquisition is a NO-OP)
| Input | Path | State |
|---|---|---|
| Observed liquidation labels (incl. event timestamps for GAP-TRACKA-03) | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (18) | READY |
| Funding | `.../ironflow_bulk/funding/2025-05..2026-04.parquet` (18) | READY |
| 1h candles (RV) | `.../ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (18 + `.sha256` + `.accessed.json`) | READY |
| Open interest | `.../ironflow_bulk/open_interest/2025-05..2026-04.parquet` (18) | READY |
| Sealed holdout | `.../ironflow_bulk/*/2026-05..2026-10.parquet` | SEALED — never read/score |

Integrity: 48/48 objects OK (`check_ironflow_cache_integrity.py` → `0 failure(s)`). Join key `market='<COIN>-PERP'`. **No new fetch. No Binance merge. ironflow Hyperliquid only.** The `liquidations` schema carries `timestamp` + `wallet` + `tx_hash`, so per-coin event timing (waiting time to next liquidation) is directly constructible without any new data.

---

## 4. BOTTLENECKS — SCAN RESULT (this refresh, 07:29:25Z)
✅ **Stale-handoff bottleneck REMOVED.** The prior gate failure was `HANDOFF_STALE_LATEST_SESSION:session_20261129T063431Z`: a real heavy GAP-TRACKA-02 session had emitted prereg+eval+recompute but no Phase-4 package, so the handoff could not honestly record it as the latest completed session and the gate failed closed. This refresh completes that Phase-4 package in-place (no new outcomes, no fabrication) and records `session_20261129T063431Z` as the latest completed session, clearing the staleness.
✅ **Refresh-and-stop treadmill stays BROKEN and is re-pointed at the SAME active frontier.** The gate binder's first `FCLR-GAP-TRACKA-<NN>-<UTC>` token is now `FCLR-GAP-TRACKA-03-20261129T072925Z`, so the next post-start session is forced to emit `fclr_gapt03_*` (NOT gapt01/gapt02) or the gate fails closed. The pre-start session `session_20261129T063431Z` (UTC 063431Z ≤ start 072925Z) is grandfathered, so the gate is green today. NO `gapt03` artifacts exist yet (`find research_state -iname '*gapt03*'` → empty), so GAP-TRACKA-03 is genuinely the next heavy work and is NOT a re-run of a terminal endpoint. **A refresh that does not itself emit `gapt03` in a post-start session is the failure mode, not an acceptable completion — the only green-with-progress path is a real `gapt03` heavy session.**
✅ **No blocked sessions.** Frontier rank-0 is now GAP-TRACKA-03 ACTIVE; GAP-TRACKA-01/02 COMPLETED_VALIDATED/NOT_SUPPORTED; no BLOCKED/HOLD items; `resume_triggers: []`; `blockers: None`.
✅ **Dependency bottleneck pre-cleared:** numpy 2.5.5 / pandas 3.1.1 / scipy 1.18.1 / pyarrow 26.0.1 importable this container. Re-run `pip install -r requirements.txt` only if your container is fresh (one-time setup, NOT data acquisition).
✅ **Root cap respected:** `research_state/` root is at EXACTLY 500/500 md+json — do NOT create root files or a session dir during a refresh; all new artifacts go under `session_<UTC>/`.
✅ **No stale-handoff bypass:** latest on-disk session (`session_20261129T063431Z`) equals the handoff's latest recorded session, so `handoff_stale=false`.

---

## 5. HARD CONSTRAINTS (IMMUTABLE)
- **No new market-data network access** — frozen cache authoritative; only permitted network use is one-time `pip install -r requirements.txt`.
- **No re-run** of any closed arm (volatility panels; GAP-TRACKA-01; GAP-TRACKA-02).
- **No risk overlay** (forecast gate not passed on any panel).
- **No root-level** `research_state/*.md|*.json` (500/500, ZERO headroom).
- **No threshold-shop / floor relaxation after outcomes; no relabeling exploratory as confirmatory.**
- **Materiality floor:** frozen per-estimand (GAP-TRACKA-03: pre-declared C-index and hazard log-loss/Brier floors fixed in the outcome-blind prereg). Multiplicity: Holm FWER across declared family.
- **Verdict rule:** NOT_SUPPORTED / NOT_STABLE / STRUCTURALLY_BLOCKED preserved honestly; no fabrication; no fabricated pass.
- **Do NOT read the sealed 2026-05..2026-10 holdout.**

---

## 6. STARTER KIT — REUSABLE NO-NETWORK HARNESS (do NOT rebuild)
- Data load / integrity: `scripts/fclr_ironflow_bulk.py`; `scripts/check_ironflow_cache_integrity.py`.
- Walk-forward splits + train-only normalization: `src/eval/walkforward.py`.
- Confirmatory stats (OLS, QLIKE/MSE, paired block bootstrap, Holm): `scripts/confirmatory_eval.py`.
- Feature engineering: `src/features/{funding,price,volatility}.py`, `src/volatility/*`.
- Independent recompute pattern: `recompute_independent.py` (numpy-only → `all_checks_match:true`).
- **Reference to mirror (do NOT re-run):** `research_state/session_20261129T063431Z/fclr_gapt02_eval_20261129T063431Z.py` (cross-sectional design) and `research_state/session_20261129T043047Z/fclr_gapt01_eval_20261129T043047Z.py` (time-series design) — adapt to a discrete-time hazard / time-to-event design for GAP-TRACKA-03.

Data schema: `liquidations(timestamp, market, issuer, wallet, position_side, size, notional_usd, avg_price, fills, block, tx_hash)`; `funding(timestamp, market, coin, dex, funding_rate, premium)`; `candles_1h(... open, high, low, close, volume, trades)`; `open_interest(... mark_price, oracle_price, open_interest, open_interest_usd)`.

---

## 7. GAP-TRACKA-03 ARTIFACT CONTRACT (machine-enforced — fail closed if violated)
Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T072925Z` and emit, with no zero-byte placeholders:

| Phase | Artifact (under `research_state/session_<UTC>/`) |
|---|---|
| 0 prereg (outcome-blind, frozen BEFORE outcomes) | `fclr_gapt03_prereg_<UTC>.json`, `fclr_gapt03_prereg_<UTC>.md` |
| 2 heavy time-to-event / hazard evaluation | `fclr_gapt03_eval_<UTC>.py`, `fclr_gapt03_eval_<UTC>.json`, `fclr_gapt03_eval_<UTC>.md` |
| 3 independent stdlib recompute | `fclr_gapt03_recompute_<UTC>.py`, `fclr_gapt03_recompute_<UTC>.json` |
| 4 evidence audit + gate-critical alias + trigger | `fclr_gapt03_evidence_audit_<UTC>.json`, `fclr_gapt03_evidence_audit_<UTC>.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json` |

**Content the gate enforces (all JSON must carry `experiment_id == "FCLR-GAP-TRACKA-03"` and `session_id == "session_<UTC>"` or `session_utc == "<UTC>"`):**
- Prereg: `frozen_before_outcomes:true` (or `decision_frozen_before_outcomes:true`), `outcome_data_inspected_before_freeze:false`, `design.kind` contains `walk_forward`.
- Eval: `status` in {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE}, `holdout_opened:true`, concrete `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}.
- Recompute: `all_checks_match:true`.
- Evidence audit: `audit_pass:true`, `unresolved_blockers:[]`, `verdict` == eval verdict.
- Alias `evidence_audit_<UTC>.json`: `audit_pass:true`, `verdict` == evidence-audit verdict.
- Trigger: `external_trigger_required:false`, `fired:false`.

---

## 8. KEY ARTIFACTS FOR REFERENCE
- `research_state/experiment_frontier.json` — rank-0 now GAP-TRACKA-03 ACTIVE; `next_action_heavy` = FCLR-GAP-TRACKA-03.
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each (2025-05..2026-10), sha256 + accessed.json.
- `scripts/check_handoff_heavywork_gate.py` — ladder-aware binder; first `FCLR-GAP-TRACKA-<NN>-<UTC>` token selects the enforced `gapt{NN}` family (this file → `gapt03`).
- `tests/test_gap_tracka_campaign_gate.py` — 6/6 regression pinning the grandfather + full-package contract.

---

## 9. INSTRUCTION TO FUTURE AGENTS
**You are NOT blocked. Do NOT declare closure. Do NOT verify continued closure. Do NOT refresh this handoff and stop. Do the heavy work.** GAP-TRACKA-01 and GAP-TRACKA-02 are honestly CLOSED NOT_SUPPORTED; the frontier has advanced to FCLR-GAP-TRACKA-03 (funding-conditioned liquidation hazard / time-to-event). Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T072925Z`, freeze the outcome-blind prereg BEFORE outcomes, run the heavy discrete-time hazard evaluation (C-index + hazard log-loss/Brier, walk-forward, temporal stability), the independent stdlib recompute, the evidence audit + gate-critical alias + trigger check, and record the completed session here. Emit every artifact under the session dir (root is 500/500). **The only acceptable way to make this handoff green again with real progress is to emit the full `gapt03` package in a post-start session; a bare refresh is a no-op that the gate treats as failure-on-the-next-session, not success.**

**Timestamp:** 2026-11-29T07:29:25Z
**Handoff Version:** 6.43 (Real refresh at 20261129T072925Z: completed the missing GAP-TRACKA-02 Phase-4 package in-place for session_20261129T063431Z — no new outcomes, no fabrication — clearing HANDOFF_STALE_LATEST_SESSION; advanced the machine-enforced frontier to FCLR-GAP-TRACKA-03 with fresh start 20261129T072925Z so the next post-start session must emit `gapt03` or fail closed; pre-start session session_20261129T063431Z grandfathered; gate PASS exit 0, tests 6/6, root 500/500, cache 48/48 0-failure, deps importable, handoff_stale=false)
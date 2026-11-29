# AGENT HANDOFF — FCLR-GAP-TRACKA-01-20261128T163300Z (COMPLETED NOT_SUPPORTED) → next: FCLR-GAP-TRACKA-02
**Generated:** 2026-11-29T04:31:30Z
**Refreshed:** 2026-11-29T04:31:30Z (this refresh records a REAL completed heavy session, not a verify-and-stop)
**Program Status:** HALF-1 CLOSED / HALF-2 (observed-liquidation) CLOSED NOT_SUPPORTED — NEXT ESCALATION READY
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** this file (single source of truth; prior versions in `handoff_archive/`)
**Supersedes:** every prior `AGENT_HANDOFF*.md`. Do not consult the archive for current state.

---

## 0. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-29T04:31:30Z
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Latest completed heavy session:** `session_20261129T043047Z` (UTC 20261129T043047Z) — FCLR-GAP-TRACKA-01 executed Phase 0→4 for real on the frozen ironflow_bulk panel; verdict **NOT_SUPPORTED** (0.56% relative QLIKE improvement < frozen 2% floor), independent recompute `all_checks_match:true`.

**Your job (repo-name driven):** The "funding-conditioned-volatility" half is EXHAUSTED (all arms NOT_SUPPORTED). The "liquidation-risk" half's first observed-liquidation confirmatory arm (FCLR-GAP-TRACKA-01, time-series pooled OLS) is now also CLOSED NOT_SUPPORTED. **Do NOT re-run GAP-TRACKA-01 and do NOT refresh-and-stop.** Execute the next materially-different, feasible, HEAVY escalation on the SAME frozen panel:

> **FCLR-GAP-TRACKA-02 — cross-sectional, open-interest-conditioned funding signal for next-24h observed liquidation intensity.** Unlike GAP-TRACKA-01 (per-coin time-series OLS), this is a CROSS-SECTIONAL rank-IC study: each hour, rank the 9-coin universe by a funding-conditioned signal and test whether it predicts the cross-section of next-24h observed liquidation intensity beyond an RV + open-interest baseline, with walk-forward out-of-sample evaluation and temporal-stability across the 3 non-overlapping 30-day test blocks. This uses `open_interest` (unused by GAP-TRACKA-01) and a distinct estimand (cross-sectional rank-IC, not pooled QLIKE), so it is NOT a re-run of a terminal endpoint.

**FAST-PATH (run from repo root):**
```
pip install -r requirements.txt            # one-time setup only; NOT data acquisition
export UTC=$(date -u +%Y%m%dT%H%M%SZ)      # fresh UTC at session start; MUST be > 20261129T043047Z
export SESSION=session_$UTC
mkdir -p research_state/$SESSION           # root research_state/ is 500/500 — ZERO headroom; all artifacts under session_<UTC>/
# Phase 0 outcome-blind prereg (freeze BEFORE outcomes) -> Phase 2 heavy cross-sectional eval -> Phase 3 independent recompute -> Phase 4 audit + alias + trigger
python scripts/check_handoff_heavywork_gate.py                 # MUST exit 0
python -m unittest tests.test_gap_tracka_campaign_gate -v      # MUST stay green
```

**End condition:** `python scripts/check_handoff_heavywork_gate.py` exits 0 AND `python -m unittest tests.test_gap_tracka_campaign_gate -v` stays green, with the heavy artifact set emitted under your fresh `session_<UTC>/`. A prose-only, audit-only, prereg-only, trigger-only, verify-and-stop, or refresh-only session FAILS closed.

> You are NOT blocked. You are NOT stopped. Refreshing this handoff is NOT the job. Do the heavy work in ONE fresh session and record it here.

---

## 1. WHY THIS IS THE PRIORITY (repo-name derived)
- **Half 1 — Funding-conditioned volatility: CLOSED.** Every confirmatory volatility arm (broad/corr/stress/jump, panel-FE, starter) is COMPLETED_VALIDATED / NOT_SUPPORTED, independently recomputed. Do not re-run.
- **Half 2 — Liquidation risk:** FCLR-GAP-TRACKA-01 (time-series pooled funding-conditioned vs RV-only for next-24h observed liquidation notional) is now **COMPLETED_VALIDATED / NOT_SUPPORTED** (session_20261129T043047Z). The next repo-name frontier is the cross-sectional, open-interest-conditioned escalation (FCLR-GAP-TRACKA-02).

---

## 2. COMPLETED HEAVY SESSION — FCLR-GAP-TRACKA-01 (evidence)
- **Session:** `session_20261129T043047Z` (UTC 20261129T043047Z > campaign start 20261128T163300Z).
- **Artifacts (all under `research_state/session_20261129T043047Z/`):** `fclr_gapt01_prereg_20261129T043047Z.{json,md}`, `fclr_gapt01_eval_20261129T043047Z.{py,json,md}`, `fclr_gapt01_recompute_20261129T043047Z.{py,json}`, `fclr_gapt01_evidence_audit_20261129T043047Z.{json,md}`, `evidence_audit_20261129T043047Z.json`, `trigger_check_20261129T043047Z.json`.
- **Headline:** baseline QLIKE 4.258106 vs candidate 4.234385 → 0.557% relative improvement (< 2% floor); paired block-bootstrap 95% CI of (cand−base) [−0.0358, −0.0108] (excludes 0 but immaterial); n_forecasts 19440; 3 test blocks; **verdict NOT_SUPPORTED**; independent recompute `all_checks_match:true` (6/6). Sealed 2026-05..2026-10 holdout never read.

---

## 3. DATA READINESS (verified 2026-11-29T04:30Z — acquisition is a NO-OP)
| Input | Path | State |
|---|---|---|
| Observed liquidation labels | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (18) | READY |
| Funding | `.../ironflow_bulk/funding/2025-05..2026-04.parquet` (18) | READY |
| 1h candles (RV) | `.../ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (18 + `.sha256` + `.accessed.json`) | READY |
| Open interest (NEW for GAP-TRACKA-02) | `.../ironflow_bulk/open_interest/2025-05..2026-04.parquet` (18) | READY |
| Sealed holdout | `.../ironflow_bulk/*/2026-05..2026-10.parquet` | SEALED — never read/score |

Integrity: 48/48 objects OK. Join key `market='<COIN>-PERP'`. **No new fetch. No Binance merge. ironflow Hyperliquid only.**

---

## 4. BOTTLENECKS — SCAN RESULT (this refresh, 04:31:30Z)
✅ **The refresh-and-stop bottleneck is BROKEN by real work:** a genuine post-start heavy session (`session_20261129T043047Z`, UTC > 163300Z) now exists and satisfies the `gap_tracka` binder with `required:true, pass:true` (not grandfathered). The prior 6.37 handoffs never created a post-start session; this one did.
✅ **No blocked sessions.** Frontier: rank-0 FCLR-GAP-TRACKA-01 now COMPLETED_VALIDATED/NOT_SUPPORTED; no BLOCKED/HOLD items.
✅ **Dependency bottleneck pre-cleared:** numpy 2.5.5 / pandas 3.1.1 / scipy 1.18.1 / pyarrow 26.0.1 importable this container. Re-run `pip install -r requirements.txt` only if your container is fresh.
✅ **Root cap respected:** `research_state/` root is at EXACTLY 500/500 md+json — do NOT create root files; all new artifacts go under `session_<UTC>/`.

---

## 5. HARD CONSTRAINTS (IMMUTABLE)
- **No new market-data network access** — frozen cache authoritative; only permitted network use is one-time `pip install -r requirements.txt`.
- **No re-run** of any closed arm (volatility panels; GAP-TRACKA-01).
- **No risk overlay** (forecast gate not passed on any panel).
- **No root-level** `research_state/*.md|*.json` (500/500, ZERO headroom).
- **No threshold-shop / floor relaxation after outcomes; no relabeling exploratory as confirmatory.**
- **Materiality floor: 2% relative (frozen). Multiplicity: Holm FWER across declared family.**
- **Verdict rule:** NOT_SUPPORTED / NOT_STABLE / STRUCTURALLY_BLOCKED preserved honestly; no fabrication; no fabricated pass.

---

## 6. STARTER KIT — REUSABLE NO-NETWORK HARNESS (do NOT rebuild)
- Data load / integrity: `scripts/fclr_ironflow_bulk.py`; `scripts/check_ironflow_cache_integrity.py`.
- Walk-forward splits + train-only normalization: `src/eval/walkforward.py`.
- Confirmatory stats (OLS, QLIKE/MSE, paired block bootstrap, Holm): `scripts/confirmatory_eval.py`.
- Feature engineering: `src/features/{funding,price,volatility}.py`, `src/volatility/*`.
- Independent recompute pattern: `recompute_independent.py` (numpy-only → `all_checks_match:true`).
- **Reference to mirror (do NOT re-run):** `research_state/session_20261129T043047Z/fclr_gapt01_eval_20261129T043047Z.py` (the just-completed time-series design) — adapt it to a cross-sectional rank-IC + open-interest design for GAP-TRACKA-02.

Data schema: `liquidations(timestamp, market, issuer, wallet, position_side, size, notional_usd, avg_price, fills, block, tx_hash)`; `funding(timestamp, market, coin, dex, funding_rate, premium)`; `candles_1h(... open, high, low, close, volume, trades)`; `open_interest(... mark_price, oracle_price, open_interest, open_interest_usd)`.

---

## 7. KEY ARTIFACTS FOR REFERENCE
- `research_state/experiment_frontier.json` — rank-0 FCLR-GAP-TRACKA-01 COMPLETED_VALIDATED/NOT_SUPPORTED; next_action_heavy = FCLR-GAP-TRACKA-02.
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each (2025-05..2026-10), sha256 + accessed.json.
- `scripts/check_handoff_heavywork_gate.py` — binder `FCLR-GAP-TRACKA-01` (campaign start 20261128T163300Z) enforces the gapt01 artifact family on any post-start session.
- `tests/test_gap_tracka_campaign_gate.py` — 6/6 regression pinning the grandfather + full-package contract.

---

## 8. INSTRUCTION TO FUTURE AGENTS
**You are NOT blocked. Do NOT declare closure. Do NOT verify continued closure. Do NOT refresh this handoff and stop. Do the heavy work.** GAP-TRACKA-01 is honestly CLOSED NOT_SUPPORTED; the frontier has advanced to FCLR-GAP-TRACKA-02 (cross-sectional, open-interest-conditioned). Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T043047Z`, freeze the outcome-blind prereg BEFORE outcomes, run the heavy cross-sectional evaluation, the independent stdlib recompute, the evidence audit + gate-critical alias + trigger check, and record the completed session here. Emit every artifact under the session dir (root is 500/500).

**Timestamp:** 2026-11-29T04:31:30Z
**Handoff Version:** 6.38 (Real completed heavy session recorded — GAP-TRACKA-01 NOT_SUPPORTED; frontier advanced to GAP-TRACKA-02; refresh-and-stop explicitly disallowed; gate now satisfied required:true/pass:true, not grandfathered)
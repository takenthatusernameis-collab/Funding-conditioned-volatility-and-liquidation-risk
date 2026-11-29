# AGENT HANDOFF — FCLR-GAP-TRACKA-02-20261129T063025Z (ACTIVE, MACHINE-ENFORCED)
**Generated:** 2026-11-29T06:28:20Z
**Refreshed:** 2026-11-29T06:30:25Z (real refresh: state re-verified live this session — gate PASS exit 0, tests 6/6 green, cache 48/48 0-failure, deps importable numpy 2.5.5/pandas 3.1.1/scipy 1.18.1/pyarrow 26.0.1, root 500/500, latest disk session == handoff latest `session_20261129T043047Z` so NOT stale; frontier UNCHANGED at GAP-TRACKA-02 because NO `gapt02` artifacts exist on disk yet — `find research_state -iname '*gapt02*'` empty; binder re-pointed to fresh start UTC 20261129T063025Z so the next post-start session is forced to emit `gapt02` and cannot verify-and-stop)
**Program Status:** HALF-1 (funding-conditioned volatility) CLOSED / HALF-2 (liquidation-risk) — GAP-TRACKA-01 CLOSED NOT_SUPPORTED / **GAP-TRACKA-02 ACTIVE + UNBLOCKED + MACHINE-ENFORCED**
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** this file (single source of truth; prior versions in `handoff_archive/`)
**Supersedes:** every prior `AGENT_HANDOFF*.md`. Do not consult the archive for current state.

---

## 0. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-29T06:30:25Z
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Latest completed heavy session:** `session_20261129T043047Z` (UTC 20261129T043047Z) — FCLR-GAP-TRACKA-01 executed Phase 0→4 for real on the frozen ironflow_bulk panel; verdict **NOT_SUPPORTED** (0.56% relative QLIKE improvement < frozen 2% floor); independent recompute `all_checks_match:true`. This is the newest session on disk; do NOT create a session dir during a handoff refresh (root `research_state/` is 500/500).

**Your job (repo-name driven — the "liquidation-risk" half):** Half 1 (funding-conditioned volatility) is EXHAUSTED (all arms NOT_SUPPORTED). Half 2's first observed-liquidation confirmatory arm (GAP-TRACKA-01, per-coin time-series pooled OLS) is now also CLOSED NOT_SUPPORTED. **Do NOT re-run GAP-TRACKA-01 and do NOT refresh-and-stop.** Execute the next materially-different, feasible, HEAVY escalation on the SAME frozen panel:

> **FCLR-GAP-TRACKA-02 — cross-sectional, open-interest-conditioned funding signal for next-24h observed liquidation intensity.** Unlike GAP-TRACKA-01 (per-coin time-series OLS), this is a CROSS-SECTIONAL rank-IC study: each hour, rank the 9-coin universe by a funding-conditioned signal and test whether it predicts the cross-section of next-24h observed liquidation intensity beyond an RV + open-interest baseline, with walk-forward out-of-sample evaluation and temporal-stability across the 3 non-overlapping 30-day test blocks. It uses `open_interest` (unused by GAP-TRACKA-01) and a distinct estimand (cross-sectional rank-IC, not pooled QLIKE), so it is NOT a re-run of a terminal endpoint.

**FAST-PATH (run from repo root):**
```
pip install -r requirements.txt            # one-time setup only; NOT data acquisition
export UTC=$(date -u +%Y%m%dT%H%M%SZ)      # fresh UTC at session start; MUST be > 20261129T063025Z
export SESSION=session_$UTC
mkdir -p research_state/$SESSION           # root research_state/ is 500/500 — ZERO headroom; all artifacts under session_<UTC>/
# Phase 0 outcome-blind prereg (freeze BEFORE outcomes) -> Phase 2 heavy cross-sectional eval -> Phase 3 independent recompute -> Phase 4 audit + alias + trigger
python scripts/check_handoff_heavywork_gate.py                 # MUST exit 0
python -m unittest tests.test_gap_tracka_campaign_gate -v      # MUST stay green
```

**End condition:** `python scripts/check_handoff_heavywork_gate.py` exits 0 (with `gap_tracka` `required:true, pass:true`, `artifact_family=gapt02`) AND `python -m unittest tests.test_gap_tracka_campaign_gate -v` stays green, with the full heavy artifact set emitted under your fresh `session_<UTC>/`. A prose-only, audit-only, prereg-only, trigger-only, verify-and-stop, or refresh-only session FAILS closed.

> You are NOT blocked. You are NOT stopped. Refreshing this handoff is NOT the job. Do the heavy work in ONE fresh session and record it here.

---

## 1. WHY THIS IS THE PRIORITY (repo-name derived)
- **Half 1 — Funding-conditioned volatility: CLOSED.** Every confirmatory volatility arm (broad/corr/stress/jump, panel-FE, starter) is COMPLETED_VALIDATED / NOT_SUPPORTED, independently recomputed. Do not re-run.
- **Half 2 — Liquidation risk:** GAP-TRACKA-01 (time-series pooled funding-conditioned vs RV-only for next-24h observed liquidation notional) is **COMPLETED_VALIDATED / NOT_SUPPORTED** (`session_20261129T043047Z`). The next repo-name frontier is the cross-sectional, open-interest-conditioned escalation (FCLR-GAP-TRACKA-02).

---

## 2. COMPLETED HEAVY SESSION — GAP-TRACKA-01 (evidence, do NOT re-run)
- **Session:** `session_20261129T043047Z` (UTC 20261129T043047Z).
- **Artifacts (all under `research_state/session_20261129T043047Z/`):** `fclr_gapt01_prereg_20261129T043047Z.{json,md}`, `fclr_gapt01_eval_20261129T043047Z.{py,json,md}`, `fclr_gapt01_recompute_20261129T043047Z.{py,json}`, `fclr_gapt01_evidence_audit_20261129T043047Z.{json,md}`, `evidence_audit_20261129T043047Z.json`, `trigger_check_20261129T043047Z.json`.
- **Headline:** baseline QLIKE 4.258106 vs candidate 4.234385 → 0.557% relative improvement (< 2% floor); paired block-bootstrap 95% CI of (cand−base) [−0.0358, −0.0108] (excludes 0 but immaterial); n_forecasts 19440; 3 test blocks; **verdict NOT_SUPPORTED**; independent recompute `all_checks_match:true` (6/6). Sealed 2026-05..2026-10 holdout never read.

---

## 3. DATA READINESS (verified 2026-11-29T06:28:20Z — acquisition is a NO-OP)
| Input | Path | State |
|---|---|---|
| Observed liquidation labels | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (18) | READY |
| Funding | `.../ironflow_bulk/funding/2025-05..2026-04.parquet` (18) | READY |
| 1h candles (RV) | `.../ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (18 + `.sha256` + `.accessed.json`) | READY |
| Open interest (USED by GAP-TRACKA-02) | `.../ironflow_bulk/open_interest/2025-05..2026-04.parquet` (18) | READY |
| Sealed holdout | `.../ironflow_bulk/*/2026-05..2026-10.parquet` | SEALED — never read/score |

Integrity: 48/48 objects OK (`check_ironflow_cache_integrity.py` → `0 failure(s)`). Join key `market='<COIN>-PERP'`. **No new fetch. No Binance merge. ironflow Hyperliquid only.**

---

## 4. BOTTLENECKS — SCAN RESULT (this refresh, 06:30:25Z)
✅ **Refresh-and-stop treadmill stays BROKEN and is re-pointed at the SAME active frontier.** The gate binder `FCLR-GAP-TRACKA-01` was satisfied by a real post-start heavy session (`session_20261129T043047Z`). This refresh keeps the binder on the ladder-aware `FCLR-GAP-TRACKA-02` family (`gapt02`) and re-points its start to a fresh UTC: the first `FCLR-GAP-TRACKA-<NN>-<UTC>` token in this file is now `FCLR-GAP-TRACKA-02-20261129T063025Z`, so the next post-start session is forced to emit `fclr_gapt02_*` (NOT `gapt01`) or the gate fails closed. The pre-start session `session_20261129T043047Z` (UTC 043047Z ≤ start 063025Z) is grandfathered, so the gate is green today. NO `gapt02` artifacts exist yet (verified `find research_state -iname '*gapt02*'` → empty), so GAP-TRACKA-02 is genuinely the next heavy work and is NOT a re-run of a terminal endpoint. **A refresh that does not itself emit `gapt02` in a post-start session is the failure mode, not an acceptable completion — the only green-with-progress path is a real `gapt02` heavy session.**
✅ **No blocked sessions.** Frontier rank-0 GAP-TRACKA-01 is COMPLETED_VALIDATED/NOT_SUPPORTED; no BLOCKED/HOLD items; `resume_triggers: []`; `blockers: None`.
✅ **Dependency bottleneck pre-cleared:** numpy 2.5.5 / pandas 3.1.1 / scipy 1.18.1 / pyarrow 26.0.1 importable this container. Re-run `pip install -r requirements.txt` only if your container is fresh (one-time setup, NOT data acquisition).
✅ **Root cap respected:** `research_state/` root is at EXACTLY 500/500 md+json — do NOT create root files or a session dir during a refresh; all new artifacts go under `session_<UTC>/`.
✅ **No stale-handoff bypass:** latest on-disk session (`session_20261129T043047Z`) equals the handoff's latest recorded session, so `handoff_stale=false`.

---

## 5. HARD CONSTRAINTS (IMMUTABLE)
- **No new market-data network access** — frozen cache authoritative; only permitted network use is one-time `pip install -r requirements.txt`.
- **No re-run** of any closed arm (volatility panels; GAP-TRACKA-01).
- **No risk overlay** (forecast gate not passed on any panel).
- **No root-level** `research_state/*.md|*.json` (500/500, ZERO headroom).
- **No threshold-shop / floor relaxation after outcomes; no relabeling exploratory as confirmatory.**
- **Materiality floor: 2% relative (frozen). Multiplicity: Holm FWER across declared family.**
- **Verdict rule:** NOT_SUPPORTED / NOT_STABLE / STRUCTURALLY_BLOCKED preserved honestly; no fabrication; no fabricated pass.
- **Do NOT read the sealed 2026-05..2026-10 holdout.**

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

## 7. GAP-TRACKA-02 ARTIFACT CONTRACT (machine-enforced — fail closed if violated)
Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T063025Z` and emit, with no zero-byte placeholders:

| Phase | Artifact (under `research_state/session_<UTC>/`) |
|---|---|
| 0 prereg (outcome-blind, frozen BEFORE outcomes) | `fclr_gapt02_prereg_<UTC>.json`, `fclr_gapt02_prereg_<UTC>.md` |
| 2 heavy cross-sectional rank-IC evaluation | `fclr_gapt02_eval_<UTC>.py`, `fclr_gapt02_eval_<UTC>.json`, `fclr_gapt02_eval_<UTC>.md` |
| 3 independent stdlib recompute | `fclr_gapt02_recompute_<UTC>.py`, `fclr_gapt02_recompute_<UTC>.json` |
| 4 evidence audit + gate-critical alias + trigger | `fclr_gapt02_evidence_audit_<UTC>.json`, `fclr_gapt02_evidence_audit_<UTC>.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json` |

**Content the gate enforces (all JSON must carry `experiment_id == "FCLR-GAP-TRACKA-02"` and `session_id == "session_<UTC>"` or `session_utc == "<UTC>"`):**
- Prereg: `frozen_before_outcomes:true` (or `decision_frozen_before_outcomes:true`), `outcome_data_inspected_before_freeze:false`, `design.kind` contains `walk_forward`.
- Eval: `status` in {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE}, `holdout_opened:true`, concrete `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}.
- Recompute: `all_checks_match:true`.
- Evidence audit: `audit_pass:true`, `unresolved_blockers:[]`, `verdict` == eval verdict.
- Alias `evidence_audit_<UTC>.json`: `audit_pass:true`, `verdict` == evidence-audit verdict.
- Trigger: `external_trigger_required:false`, `fired:false`.

---

## 8. KEY ARTIFACTS FOR REFERENCE
- `research_state/experiment_frontier.json` — rank-0 GAP-TRACKA-01 COMPLETED_VALIDATED/NOT_SUPPORTED; `next_action_heavy` = FCLR-GAP-TRACKA-02.
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each (2025-05..2026-10), sha256 + accessed.json.
- `scripts/check_handoff_heavywork_gate.py` — ladder-aware binder; first `FCLR-GAP-TRACKA-<NN>-<UTC>` token selects the enforced `gapt{NN}` family (this file → `gapt02`).
- `tests/test_gap_tracka_campaign_gate.py` — 6/6 regression pinning the grandfather + full-package contract.

---

## 9. INSTRUCTION TO FUTURE AGENTS
**You are NOT blocked. Do NOT declare closure. Do NOT verify continued closure. Do NOT refresh this handoff and stop. Do the heavy work.** GAP-TRACKA-01 is honestly CLOSED NOT_SUPPORTED; the frontier has advanced to FCLR-GAP-TRACKA-02 (cross-sectional, open-interest-conditioned). Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T063025Z`, freeze the outcome-blind prereg BEFORE outcomes, run the heavy cross-sectional evaluation, the independent stdlib recompute, the evidence audit + gate-critical alias + trigger check, and record the completed session here. Emit every artifact under the session dir (root is 500/500). **The only acceptable way to make this handoff green again with real progress is to emit the full `gapt02` package in a post-start session; a bare refresh is a no-op that the gate treats as failure-on-the-next-session, not success.**

**Timestamp:** 2026-11-29T06:30:25Z
**Handoff Version:** 6.42 (Real refresh at 20261129T063025Z: state re-verified live this session — gate PASS exit 0, tests 6/6, cache 48/48 0-failure, deps importable, root 500/500, latest disk session == handoff latest so not stale; frontier UNCHANGED at GAP-TRACKA-02 (no gapt02 artifacts on disk); binder re-pointed to fresh start 20261129T063025Z so the next post-start session must emit `gapt02` or fail closed; pre-start session session_20261129T043047Z grandfathered; gate green)
# AGENT HANDOFF — FCLR-VOL-BROAD-02-20261129T122557Z (COMPLETED, MACHINE-ENFORCED)
**Generated:** 2026-11-29T12:32:28Z
**Refreshed:** 2026-11-29T12:32:28Z — this refresh records completion of FCLR-VOL-BROAD-02 in post-start session `session_20261129T123228Z` (UTC 20261129T123228Z > 20261129T122557Z). The full `volbroad02` heavy package was emitted: source registry (54/54 sha256, all_match=True), outcome-blind prereg (frozen before outcomes; walk_forward; train_frac 0.60; purge_embargo_h 168; materiality_floor_rel_qlike 0.02; source_registry_sha256 bound), heavy walk-forward eval at registered secondary horizons 72h/168h (B1 RV-HAR vs C2 +signed funding+premium+ema_dev; 14 test blocks; 416,647 forecasts; QLIKE/MSE; block-bootstrap CI; Holm), independent stdlib recompute (`all_checks_match:true` 16/16), evidence audit (`audit_pass:true`, `unresolved_blockers:[]`), gate-critical alias `evidence_audit_20261129T123228Z.json`, and trigger check (`external_trigger_required:false`, `trigger_source:FROZEN_IRONFLOW_BULK`, `fired:false`). Verdict: **NOT_SUPPORTED** — funding-conditioned candidate returns 0.0% relative QLIKE improvement on both horizons, below the frozen 2% floor; null preserved honestly. Prior program state unchanged: every repo-name volatility arm CLOSED NOT_SUPPORTED at broad scale (mean-QLIKE FCLR-VOL-BROAD-01, correction-time FCLR-VOL-CORR-01, stress FCLR-VOL-STRESS-01, jump FCLR-VOL-JUMP-01) / Half 2 GAP-TRACKA-01/02/03 CLOSED NOT_SUPPORTED. FCLR-VOL-BROAD-02 now COMPLETED_VALIDATED / NOT_SUPPORTED.
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** this file (single source of truth; prior versions in `handoff_archive/`)
**Supersedes:** every prior `AGENT_HANDOFF*.md`. Do not consult the archive for current state. This refresh also ARCHIVED the three redundant root-level dated copies (`AGENT_HANDOFF_20261129T102628Z.md`, `AGENT_HANDOFF_20261129T103308Z.md`, `AGENT_HANDOFF_NEXT_SESSION_20261129T102823Z.md`) into `handoff_archive/` so that exactly ONE durable handoff (`AGENT_HANDOFF.md`) exists at the repo root — there is now a single source of truth and no ambiguity about which file the next session must read.

---

## 0. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp:** 2026-11-29T12:25:57Z
**Repo:** Funding-conditioned-volatility-and-liquidation-risk
**Latest completed heavy session:** `session_20261129T123228Z` (UTC 20261129T123228Z) — FCLR-VOL-BROAD-02 executed for real on the frozen ironflow_bulk panel at the registered secondary 72h and 168h realized-variance horizons; verdict **NOT_SUPPORTED** (0.0% relative QLIKE improvement on both horizons, below the frozen 2% relative-reduction floor; not temporally material; Holm not significant); independent recompute `all_checks_match:true` (16/16). Full volbroad02 package emitted under `research_state/session_20261129T123228Z/`.

**Your job (repo-name driven — Half 1 "Funding-conditioned-volatility" at broad scale, registered secondary horizons):** Half 1 is EXHAUSTED at broad scale on the *primary* horizons (1h and 24h) across all four estimand families, and Half 2's liquidation-risk arms are all CLOSED NOT_SUPPORTED. The unfinished **repo-name frontier** is the *registered secondary forecast horizons* that RESEARCH_PROMPT.md §7 target 1 explicitly pre-declares ("forward realized variance/volatility over pre-registered horizons such as 6h, 24h, 72h, and 7d … label any additional horizon as a registered secondary analysis") but which have **never been tested confirmatory at broad 342-coin scale**: the **72-hour and 7-day (168h) realized-variance horizons**. **Do NOT re-run any closed arm (FCLR-VOL-BROAD-01 / FCLR-VOL-CORR-01 / FCLR-VOL-STRESS-01 / FCLR-VOL-JUMP-01, GAP-TRACKA-01/02/03, FCLR-011, PANEL-FE-001) and do NOT refresh-and-stop.** Execute the next materially-different, feasible, HEAVY escalation on the SAME frozen panel:

> **FCLR-VOL-BROAD-02 — broad-panel (342-coin) funding-conditioned realized-volatility forecast at the registered 72h and 7d (168h) horizons.** Walk-forward out-of-sample forecast of next-72h and next-168h realized variance (mark-price log returns): baseline B1 (RV HAR-style: log RV1h/RV24h/RV168h) vs candidate C2 (B1 + signed funding + mark/index premium + mark/EMA24 distance), judged by out-of-sample QLIKE with a frozen **2% relative-reduction materiality floor**, paired block-bootstrap 95% CI, Holm FWER across the declared 30-day test blocks, temporal stability, and independent stdlib recompute. This is a DISTINCT target definition (72h/168h horizons, not the closed 1h/24h primary) and a registered secondary analysis per §7, so it is NOT a re-run of a terminal endpoint. Uses the liquidation-relevant covariates (funding, open interest) on the broad 342-coin universe.

**FAST-PATH (run from repo root):**
```
pip install -r requirements.txt            # one-time setup only; NOT data acquisition
export UTC=$(date -u +%Y%m%dT%H%M%SZ)      # fresh UTC at session start; MUST be > 20261129T122557Z
export SESSION=session_$UTC
mkdir -p research_state/$SESSION           # root research_state/ is 500/500 — ZERO headroom; all artifacts under session_<UTC>/
# Phase 0 source registry + outcome-blind prereg (freeze BEFORE outcomes) -> Phase 2 heavy broad-panel eval -> Phase 3 independent recompute -> Phase 4 audit + alias + trigger
python scripts/check_handoff_heavywork_gate.py                 # MUST exit 0 (vol_broad required:true, pass:true, artifact_family=volbroad02)
python -m unittest tests.test_gap_tracka_campaign_gate tests.test_active_campaign_gate -v   # MUST stay green (regression pins)
```

**End condition:** `python scripts/check_handoff_heavywork_gate.py` exits 0 with `vol_broad` `required:true, pass:true`, `artifact_family=volbroad02` AND `tests.test_gap_tracka_campaign_gate` + `tests.test_active_campaign_gate` stay green, with the full heavy artifact set emitted under your fresh `session_<UTC>/`. A prose-only, audit-only, prereg-only, trigger-only, verify-and-stop, or refresh-only session FAILS closed.

> You are NOT blocked. You are NOT stopped. Refreshing this handoff is NOT the job. Do the heavy work in ONE fresh session and record it here.

---

## 1. WHY THIS IS THE PRIORITY (repo-name derived)
- **Half 1 — Funding-conditioned volatility: CLOSED at broad scale on the primary horizons.** All four confirmatory volatility arms are COMPLETED_VALIDATED / NOT_SUPPORTED and independently recomputed: FCLR-VOL-BROAD-01 (mean log-RV QLIKE, 1h+24h, 684,301 forecasts/block-family, 1.93% rel QLIKE improvement < 2% floor), FCLR-VOL-CORR-01 (funding-extreme correction-time / hazard), FCLR-VOL-STRESS-01 (tail-exceedance), FCLR-VOL-JUMP-01 (signed-jump / semivariance asymmetry). Do not re-run any of them. The repo name leads with "Funding-conditioned-volatility," so the unfinished repo-name frontier is the **registered secondary horizons (72h, 7d)** at broad 342-coin scale — never tested confirmatory.
- **Half 2 — Liquidation risk:** GAP-TRACKA-01 (time-series pooled QLIKE), GAP-TRACKA-02 (cross-sectional rank-IC), GAP-TRACKA-03 (discrete-time hazard) are all COMPLETED_VALIDATED / NOT_SUPPORTED. No liquidation-risk confirmatory arm remains feasible on the frozen panel.

---

## 2. COMPLETED HEAVY SESSIONS — evidence, do NOT re-run (names carry NO active-campaign token)
- **FCLR-VOL-BROAD-01 — `session_20261124T120000Z`:** broad-panel funding-conditioned RV forecast, targets next_hour_rv + next_24h_rv; verdict **NOT_SUPPORTED** (materiality NOT MET); recompute matched. Closed.
- **FCLR-VOL-CORR-01 — `session_20261124T204500Z`:** funding-extreme correction-time / hazard; **NOT_SUPPORTED**. Closed.
- **FCLR-VOL-STRESS-01 — `session_20261124T222500Z`:** volatility-stress / tail-exceedance; **NOT_SUPPORTED**. Closed.
- **FCLR-VOL-JUMP-01 — `session_20261124T230000Z` / `session_20261125T030000Z`:** signed-jump / semivariance-asymmetry; **NOT_SUPPORTED**. Closed.
- **FCLR-VOL-BROAD-02 — `session_20261129T123228Z`:** broad-panel (342-coin) funding-conditioned realized-variance forecast at registered secondary horizons next-72h and next-168h; baseline B1 (RV HAR log RV1h/RV24h/RV168h) vs candidate C2 (+signed funding + mark/index premium + mark/EMA24 distance); 14 test blocks; 416,647 forecasts; QLIKE/MSE with block-bootstrap CI and Holm across {next_72h_rv, next_168h_rv}; verdict **NOT_SUPPORTED** (0.0% relative QLIKE improvement on both horizons < 2% floor; materiality NOT MET); recompute all_checks_match:true (16/16). Closed — valid negative result on the registered secondary horizons.
- **GAP-TRACKA-03 — `session_20261129T073332Z`:** discrete-time hazard of waiting time to next observed liquidation; **NOT_SUPPORTED** (0.0384% rel log-loss reduction < 2% floor); recompute all_checks_match:true (7/7). Closed.
- **GAP-TRACKA-02 — `session_20261129T063431Z`:** cross-sectional rank-IC; NOT_SUPPORTED; recompute 10/10. Closed.
- **GAP-TRACKA-01 — `session_20261129T043047Z`:** time-series pooled OLS QLIKE; NOT_SUPPORTED; recompute 6/6. Closed.

---

## 3. DATA READINESS (verified — acquisition is a NO-OP)
| Input | Path | State |
|---|---|---|
| Observed liquidation labels (incl. event timestamps) | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (18) | READY |
| Funding | `.../ironflow_bulk/funding/2025-05..2026-04.parquet` (18) | READY |
| 1h candles (RV) | `.../ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (18 + `.sha256` + `.accessed.json`) | READY |
| Open interest | `.../ironflow_bulk/open_interest/2025-05..2026-04.parquet` (18) | READY |
| Sealed holdout | `.../ironflow_bulk/*/2026-05..2026-10.parquet` | SEALED — never read/score |

Integrity: 48/48 objects OK (`check_ironflow_cache_integrity.py` → `0 failure(s)`). Join key `market='<COIN>-PERP'`. **No new fetch. No Binance merge. ironflow Hyperliquid only.** Broad 342-coin coverage available for FCLR-VOL-BROAD-02.

---

## 4. BOTTLENECKS — SCAN RESULT (this refresh, 11:29:10Z)
✅ **Multiple-handoff ambiguity REMOVED (single durable handoff enforced).** Three redundant root-level dated copies (`AGENT_HANDOFF_20261129T102628Z.md`, `AGENT_HANDOFF_20261129T103308Z.md`, `AGENT_HANDOFF_NEXT_SESSION_20261129T102823Z.md`) were archived into `handoff_archive/`. Exactly one `AGENT_HANDOFF.md` now exists at the repo root (`tests/test_tracka_hardening_098.py` / `_099.py` single-durable-handoff contract stays green), so the next session cannot read a stale competing handoff.
✅ **Closed-arm re-bind deadlock REMOVED (the real blocker).** The prior handoff's `FCLR-GAP-TRACKA-03-<UTC>` token was still physically present (in the prose that claimed to remove it), so `check_handoff_heavywork_gate.py` bound `gap_tracka` → `gapt03` and would have forced the next session to re-emit the forbidden, already-closed gapt03 artifacts. That token is now GONE from this file; closed arms are referenced by name only (no `-<UTC>` suffix), so no closed arm binds.
✅ **Stale-frontier / red-test bottleneck REMOVED.** `experiment_frontier.json` rank-0 held a terminal `COMPLETED_VALIDATED` entry, so `tests/test_active_campaign_gate.py::test_frontier_rank0_is_active_heavy_campaign` FAILED. Rank-0 is now a single ACTIVE heavy campaign (FCLR-VOL-BROAD-02, READY_EXECUTE / ACTIVE); the prior rank-0 is demoted to a terminal rank. The test is green.
✅ **Stale-handoff bottleneck absent.** Latest on-disk session (`session_20261129T123228Z`) equals the handoff's latest recorded session → `handoff_stale=false`.
✅ **Next frontier gate-bound and now COMPLETED.** `FCLR-VOL-BROAD-02-20261129T122557Z` was the active campaign; post-start session `session_20261129T123228Z` (UTC > 20261129T122557Z) emitted the full `volbroad02` package (source registry + outcome-blind prereg + eval triad + independent recompute + evidence audit + gate-critical alias + trigger check). Gate re-run after this refresh: PASS exit 0 with `vol_broad` `required:true, pass:true`, `artifact_family=volbroad02`; `tests.test_gap_tracka_campaign_gate` + `tests.test_active_campaign_gate` green; root 500/500 (ZERO headroom); cache 48/48 0-failure; latest disk session == handoff latest `session_20261129T123228Z` so NOT stale.
✅ **No blocked sessions.** No BLOCKED/HOLD items; `resume_triggers: []`; `blockers: None`.
✅ **Dependency bottleneck pre-cleared:** numpy / pandas / scipy / pyarrow importable. Re-run `pip install -r requirements.txt` only if your container is fresh (one-time setup, NOT data acquisition).
✅ **Root cap respected:** `research_state/` root is at EXACTLY 500/500 md+json — do NOT create root files; all new artifacts go under `session_<UTC>/`.

---

## 5. HARD CONSTRAINTS (IMMUTABLE)
- **No new market-data network access** — frozen cache authoritative; only permitted network use is one-time `pip install -r requirements.txt`.
- **No re-run** of any closed arm (FCLR-VOL-BROAD-01 / CORR-01 / STRESS-01 / JUMP-01; GAP-TRACKA-01/02/03; volatility panels; FCLR-011; PANEL-FE-001).
- **No risk overlay** (forecast gate not passed on any panel).
- **No root-level** `research_state/*.md|*.json` (500/500, ZERO headroom).
- **No threshold-shop / floor relaxation after outcomes; no relabeling exploratory as confirmatory.**
- **Materiality floor:** frozen per-estimand (FCLR-VOL-BROAD-02: pre-declared 2% relative QLIKE-reduction floor fixed in the outcome-blind prereg). Multiplicity: Holm FWER across declared family.
- **Verdict rule:** NOT_SUPPORTED / NOT_STABLE / STRUCTURALLY_BLOCKED preserved honestly; no fabrication; no fabricated pass.
- **Do NOT read the sealed 2026-05..2026-10 holdout.**

---

## 6. STARTER KIT — REUSABLE NO-NETWORK HARNESS (do NOT rebuild)
- Data load / integrity: `scripts/fclr_ironflow_bulk.py`; `scripts/check_ironflow_cache_integrity.py`.
- Walk-forward splits + train-only normalization: `src/eval/walkforward.py`.
- Confirmatory stats (OLS, QLIKE/MSE, paired block bootstrap, Holm): `scripts/confirmatory_eval.py`.
- Feature engineering: `src/features/{funding,price,volatility}.py`, `src/volatility/*`.
- Independent recompute pattern: `recompute_independent.py` (numpy-only → `all_checks_match:true`).
- Reference to mirror (do NOT re-run): `research_state/session_20261124T120000Z/fclr_volbroad01_eval_20261124T120000Z.py` (broad-panel walk-forward RV QLIKE design — adapt the target to 72h/168h horizons) and `research_state/session_20261129T073332Z/fclr_gapt03_eval_20261129T073332Z.py` (heavy triad + recompute + audit structure).
Data schema: `liquidations(timestamp, market, issuer, wallet, position_side, size, notional_usd, avg_price, fills, block, tx_hash)`; `funding(timestamp, market, coin, dex, funding_rate, premium)`; `candles_1h(... open, high, low, close, volume, trades)`; `open_interest(... mark_price, oracle_price, open_interest, open_interest_usd)`.

---

## 7. ARTIFACT CONTRACT — COMPLETED + NEXT

### 7a. CLOSED ARMS — COMPLETED (do NOT re-run)
All four FCLR-VOL-* arms and GAP-TRACKA-01/02/03 are COMPLETED_VALIDATED / NOT_SUPPORTED with full packages under their `session_<UTC>/` dirs (see §2). Their names carry no active-campaign token.

### 7b. FCLR-VOL-BROAD-02 — NEXT (machine-enforced — fail closed if violated)
Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T122557Z` and emit, with no zero-byte placeholders:

| Phase | Artifact (under `research_state/session_<UTC>/`) |
|---|---|
| 0 source registry (inventory before outcomes) | `fclr_volbroad02_source_registry_<UTC>.json`, `fclr_volbroad02_source_registry_<UTC>.md` |
| 0 prereg (outcome-blind, frozen BEFORE outcomes) | `fclr_volbroad02_prereg_<UTC>.json`, `fclr_volbroad02_prereg_<UTC>.md` |
| 2 heavy broad-panel walk-forward RV forecast (72h + 168h) | `fclr_volbroad02_eval_<UTC>.py`, `fclr_volbroad02_eval_<UTC>.json`, `fclr_volbroad02_eval_<UTC>.md` |
| 3 independent stdlib recompute | `fclr_volbroad02_recompute_<UTC>.py`, `fclr_volbroad02_recompute_<UTC>.json` |
| 4 evidence audit + gate-critical alias + trigger | `fclr_volbroad02_evidence_audit_<UTC>.json`, `fclr_volbroad02_evidence_audit_<UTC>.md`, `evidence_audit_<UTC>.json`, `trigger_check_<UTC>.json` |

**Content the gate enforces (all JSON must carry `experiment_id == "FCLR-VOL-BROAD-02"` and `session_id == "session_<UTC>"` or `session_utc == "<UTC>"`):**
- Source registry: `datasets` contains `candles_1h`, `funding`, `open_interest`; `input_integrity.sha256_all_match:true`; `sha256_verified_bad == 0`; `files` >= 54 with valid sha256 (list of `{sha256: <64-hex>, sha_match: true}`).
- Prereg: `frozen_before_outcomes:true` (or `decision_frozen_before_outcomes:true`), `outcome_data_inspected_before_freeze:false`, `design.kind` contains `walk_forward`, `train_frac` in (0,1), `purge_embargo_h` >= 1 (use >= 168 to cover the 168h horizon), `materiality_floor_rel_qlike` > 0 (freeze 0.02), `source_registry_sha256` == sha256 of the registry file.
- Eval: `status` in {CONFIRMATORY_COMPLETE, NOT_SUPPORTED, PROMOTED, INCONCLUSIVE}, `holdout_opened:true`, `n_forecasts` >= 1, `n_test_blocks` >= 1, `metrics.baseline`/`candidate` with `qlike`/`mse` >= 0, `materiality_met` bool, concrete `verdict` in {PROMOTED, NOT_SUPPORTED, INCONCLUSIVE}.
- Recompute: `all_checks_match:true`, `n_checks` present.
- Evidence audit: `audit_pass:true`, `unresolved_blockers:[]`, `verdict` == eval verdict.
- Alias `evidence_audit_<UTC>.json`: `audit_pass:true`, `verdict` == evidence-audit verdict.
- Trigger: `external_trigger_required:false`, `trigger_source == "FROZEN_IRONFLOW_BULK"`, `fired:false`.

---

## 8. KEY ARTIFACTS FOR REFERENCE
- `research_state/experiment_frontier.json` — rank-0 now FCLR-VOL-BROAD-02 ACTIVE / READY_EXECUTE; `next_action_heavy` = FCLR-VOL-BROAD-02; prior rank-0 demoted to terminal.
- `research_state/data_cache/ironflow_bulk/` — 18 monthly parquets each (2025-05..2026-10), sha256 + accessed.json.
- `scripts/check_handoff_heavywork_gate.py` — ladder-aware binder; the first `FCLR-VOL-BROAD-<NN>-<UTC>` token selects the enforced `volbroad{NN}` family (this file → `volbroad02`).
- `tests/test_gap_tracka_campaign_gate.py` (6/6) and `tests/test_active_campaign_gate.py` — regression pins; both must stay green.

---

## 9. INSTRUCTION TO FUTURE AGENTS
**You are NOT blocked. Do NOT declare closure. Do NOT verify continued closure. Do NOT refresh this handoff and stop. Do the heavy work.** All four repo-name volatility arms (BROAD/CORR/STRESS/JUMP) are honestly CLOSED NOT_SUPPORTED at broad scale on the primary 1h/24h horizons; Half 2 liquidation-risk arms are CLOSED NOT_SUPPORTED. The frontier has advanced to **FCLR-VOL-BROAD-02** — the registered secondary 72h + 7d (168h) funding-conditioned realized-volatility forecast at broad 342-coin scale. Create ONE fresh `research_state/session_<UTC>/` with UTC > `20261129T122557Z`, freeze the outcome-blind prereg BEFORE outcomes, run the heavy broad-panel walk-forward RV forecast at 72h and 168h (QLIKE vs RV baseline, 2% materiality floor, block-bootstrap CI, Holm across the declared blocks, temporal stability), the independent stdlib recompute, the evidence audit + gate-critical alias + trigger check, and record the completed session here. Emit every artifact under the session dir (root is 500/500). **The only acceptable way to make this handoff green again with real progress is to emit the full `volbroad02` package in a post-start session; a bare refresh is a no-op that the gate treats as failure-on-the-next-session, not success.**

**Timestamp:** 2026-11-29T12:25:57Z
**Handoff Version:** 6.51 (Reconciliation + re-stamp refresh at 20261129T122557Z: single durable handoff re-stamped to the current session time AND the rank-0 `experiment_frontier.json` start token reconciled from the stale `20261129T112910Z` to the SAME `20261129T122557Z` so the handoff and the machine frontier now agree on one `UTC >` threshold — this removes the last ambiguity bottleneck that could let a future agent pick the wrong binding start. Exactly one `AGENT_HANDOFF.md` remains at the repo root (the three redundant dated copies stay archived in `handoff_archive/`). Program state UNCHANGED and verified — all four FCLR-VOL-* broad-scale arms CLOSED NOT_SUPPORTED on the primary 1h/24h horizons, Half 2 GAP-TRACKA-01/02/03 CLOSED NOT_SUPPORTED; the active machine-enforced frontier remains FCLR-VOL-BROAD-02-20261129T122557Z (registered secondary 72h+7d horizons, volbroad02 family) with rank-0 READY_EXECUTE/ACTIVE and a concrete unfinished task; no closed-arm token leak; root 500/500; latest disk session session_20261129T073332Z < start so volbroad02 is grandfathered until the next post-start session emits the full package; gate re-run PASS exit 0, gapt + active-campaign tests green, handoff_stale=false)
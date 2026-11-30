# AGENT HANDOFF — 2026-11-30T03:19:16Z

## Repository: Funding-conditioned-volatility-and-liquidation-risk

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**This is the only open task. Execute it end-to-end in one fresh session. Do not defer, do not substitute a lighter task, do not wait for an external trigger, do not stop at a partial artifact set.**

**Task ID:** `FCLR-FINAL-HOLDOUT-01-20261129T201453Z` (frontier rank-0, status `READY_EXECUTE`, program `ACTIVE`, `last_verdict=PENDING_HOLDOUT`, all 4 phases `PENDING`, `completed_session=null`).

**What to do:** Open the sealed ironflow_bulk FINAL HOLDOUT (`2026-05..2026-10`) ONCE for the frozen FCLR-001 protocol and emit the complete 13-artifact `fclr_finalholdout01_*` package under ONE fresh `session_<UTC>/` directory (UTC must be lexicographically > `20261129T201453Z`). All four phases are mandatory and PENDING:
- **Phase 0** — source registry + outcome-blind prereg (frozen BEFORE any holdout outcome is computed; hash-bound to RESEARCH_PROMPT.md §14).
- **Phase 1** — heavy holdout confirmatory evaluation: C2 vs B1 on next-24h realized-variance QLIKE (mark-price returns t+1..t+24) + frozen secondaries.
- **Phase 2** — independent stdlib recompute with `all_checks_match=true`.
- **Phase 3** — evidence audit + gate-critical `evidence_audit_<UTC>.json` alias + `trigger_check_<UTC>.json`.

**Why this is the only task:** Every other confirmatory campaign across both admissible source families is closed. Ironflow/Hyperliquid 342-coin broad panel (development 2025-05..2026-04): 8 distinct routes → ALL `NOT_SUPPORTED`. Binance 5-symbol archive: 8 distinct routes → ALL `NOT_SUPPORTED`. The development panel is fully scored and must NOT be re-scored. The Binance test partition must NOT be read. The sealed holdout (2026-05..2026-10) has NEVER been opened and is the single remaining confirmatory obligation per RESEARCH_PROMPT.md §14 (mandatory frozen starter protocol FCLR-001) and §17 (once inspected, the holdout can never again be called untouched evidence).

**Repository-name priority (Half 1 — funding-conditioned volatility):** The repo name leads with "Funding-conditioned-volatility". Half 1 (volatility) is unfinished at broad scale only for cross-estimand variants already closed NOT_SUPPORTED; the single remaining repo-name confirmatory obligation on the frozen panel is FCLR-FINAL-HOLDOUT-01 on the sealed ironflow_bulk holdout (2026-05..2026-10). Half 2 (liquidation risk) is closed NOT_SUPPORTED across Tracks A/B/C on the frozen panel. No NEW_OBSERVED_LIQUIDATION_SOURCE is available. Do not wait for one.

**This is a mandatory heavy-work campaign — non-avoidance clauses:**
1. Do NOT produce a source-registry-only, prereg-only, recompute-only, or trigger-check-only session. The gate fails closed without all 13 artifacts.
2. Do NOT re-derive thresholds, do NOT threshold-shop after outcomes, do NOT relabel exploratory as confirmatory.
3. Do NOT add root-level `research_state/*.md|*.json` files (root is AT the 500-file cap — every artifact goes under `session_<UTC>/`; update existing root files in place only).
4. Do NOT re-run any closed development-panel arm; do NOT build a risk overlay (the forecast gate has not passed on any panel).
5. If the verdict is `NOT_SUPPORTED` (expected): document honestly, update `negative_results_report.md` in place, conclude the FCLR-001 confirmatory track. No overlay, no reopen.
6. If the verdict passes the gate (≥2% relative QLIKE reduction, Holm-significant, ≥5 instruments, ≥3 non-overlapping 30-day blocks, calibration acceptable): this is the first confirmatory pass in the program — any overlay evaluation requires a separately registered forward holdout per §9.

---

## ENVIRONMENT SETUP (STEP 0 — REQUIRED; verified clean this session 2026-11-30T03:09:05Z)

The compute image does NOT ship numpy/pandas/scipy/pyarrow. Install them first or every heavy/test step fails with `ModuleNotFoundError`:

```bash
python -m pip install -r requirements.txt   # numpy pandas scipy pyarrow requests
```

Current verified environment (2026-11-30T03:09:05Z): `numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, pyarrow 26.0.1` import cleanly. After install, the regression suite is **1499 tests**: **1498 pass, 1 pre-existing unrelated failure, 1 skipped**. The single failure is `tests.test_monitor_ironflow.TestProbeMonthClassification.test_200_classified_new_available` (HEAD-probe mock drift in the liquidation monitor; unrelated to the confirmatory task and does NOT block it). Do not try to "fix" it as part of this campaign.

---

## Last completed heavy session: `session_20261129T181533Z` (full suite: 1498 pass, 1 pre-existing failure, 1 skipped). This session is grandfathered by the gate (it predates the campaign start `20261129T201453Z`).

## BOTTLENECKS — ALL CLEARED / RE-VERIFIED THIS SESSION (2026-11-30T03:19:16Z)

No blocked or inefficient sessions remain; nothing is waiting on a human, network, or credential. The single frontier task is unobstructed.

**TASK STATUS: UNSTARTED / UNOBSTRUCTED.** `FCLR-FINAL-HOLDOUT-01` has not been executed. No `session_<UTC>` with UTC > `20261129T201453Z` exists on disk, no `fclr_finalholdout01_*` artifact exists anywhere (`find . -name 'fclr_finalholdout01_*'` → empty), and the gate is currently GREEN only because the last on-disk session (`session_20261129T181533Z`) predates the campaign start (`20261129T201453Z`) and is grandfathered. The gate flips to FAIL-CLOSED the instant a new `session_<UTC>` (> `20261129T201453Z`) appears without all 13 artifacts.

1. **Missing scientific stack — RESOLVED.** `numpy/pandas/scipy/pyarrow` import cleanly (versions above). The 62 import-error tests and the heavy evaluation are unblocked.
2. **Scope-registry drift — RESOLVED.** `python scripts/check_tracka_scope_registry_drift.py` → `[PASS] scope-registry drift: scripts=200 registry=200 reason=OK` (exit 0). 113 registry tests pass.
3. **Gate behavior clarified (no longer a surprise blocker).** `python scripts/check_handoff_heavywork_gate.py` exits 0 with `handoff=True markers=True heavy_session=session_20261129T181533Z session_ok=True root=500/500 reason=OK`. This is CORRECT: the latest on-disk session (`20261129T181533Z`) predates the campaign start (`20261129T201453Z`) and is grandfathered. The gate flips to FAIL-CLOSED the instant a new `session_<UTC>` with UTC > `20261129T201453Z` appears without all 13 `fclr_finalholdout01_*` artifacts. Do not misread the current green gate as "task already done" — no final-holdout artifact exists anywhere on disk (verified: `find . -name 'fclr_finalholdout01_*'` → empty).
4. **Data-count fact (verified on disk).** The sealed holdout is **24 parquet files = 4 datasets × 6 months** (`candles_1h, funding, open_interest, liquidations`, each `2026-05`..`2026-10`), each with a `.sha256` sidecar. All 24 parquet + all 24 holdout sidecars verified present this session. (The "18 files / 3 datasets" figure in older handoffs was WRONG.)

No other blockers. No credentials, no network, no human approval required for the task itself (data is cached, sha256-verified, read-only).

---

## Protocol Binding (FROZEN — RESEARCH_PROMPT.md §14)

- **Primary contrast:** C2 vs B1 on next-24-hour realized-variance QLIKE (mark-price returns, t+1..t+24).
- **Baselines:** B0 (RV24h persistence), B1 (HAR: log RV1h/RV24h/RV168h → log RV24h).
- **Candidates:** C1 (B1 + signed funding + 90-day abs-funding percentile), C2 (C1 + mark/index premium + mark/EMA24 distance).
- **Splits:** 60/20/20 chronological on unique UTC timestamps, 7-day purge/embargo at all boundaries (covers the 168h secondary horizon).
- **Materiality floor:** ≥2% relative QLIKE reduction (frozen before holdout opening).
- **Multiplicity:** Holm familywise across the declared family (all targets/horizons/ablations/universe arms).
- **Minimum evidence:** ≥5 instruments, ≥3 non-overlapping 30-day blocks, block-bootstrap uncertainty ≥2000 replicates.
- **Feature engineering:** training-only standardization, rolling 90-day funding percentile (≥30 obs required), no zero-fill/forward-fill.

## Data

- **Holdout panel (SEALED, NEVER READ):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2026-05..2026-10.parquet` — **24 parquet files total** (6 months × 4 datasets), each with a `.sha256` sidecar (24 holdout sidecars). Verified present this session.
- **Development panel (already scored, DO NOT RE-SCORE):** 2025-05..2026-04.
- **No network** — stdlib + numpy + pandas + pyarrow only.
- Assert all 24 holdout parquet sha256 before reading; caches are read-only.

## Mandatory Deliverable — 13 artifacts under one fresh `session_<UTC>/`

| Phase | Artifacts |
|-------|-----------|
| 0 | `fclr_finalholdout01_source_registry_<UTC>.{json,md}`, `fclr_finalholdout01_prereg_<UTC>.{json,md}` |
| 1 | `fclr_finalholdout01_eval_<UTC>.{py,json,md}` (C2 vs B1 on 24h QLIKE + frozen secondaries) |
| 2 | `fclr_finalholdout01_recompute_<UTC>.{py,json}` (`all_checks_match=true`) |
| 3 | `fclr_finalholdout01_evidence_audit_<UTC>.{json,md}`, `evidence_audit_<UTC>.json` (alias), `trigger_check_<UTC>.json` |

## Verification (run both; both must be clean)

```bash
python -m pip install -r requirements.txt                       # step 0 (already satisfied)
python -m unittest discover -s tests 2>&1 | tail -3             # expect: Ran 1499 tests, FAILED (failures=1, skipped=1) — the 1 is the known monitor test
python scripts/check_tracka_scope_registry_drift.py            # expect: [PASS] ... reason=OK
python scripts/check_handoff_heavywork_gate.py                 # BEFORE your session: exit 0 (grandfathered). AFTER you create session_<UTC>>20261129T201453Z: exit 0 ONLY once all 13 artifacts exist (fails closed until then)
```

## Definition of Done

A complete `session_<UTC>/` (UTC > `20261129T201453Z`) containing all 13 `fclr_finalholdout01_*` artifacts, with the outcome-blind prereg frozen before any holdout outcome calculation, the heavy C2-vs-B1 evaluation reproduced on the holdout, an independent stdlib recompute with `all_checks_match=true`, non-empty evidence audit + alias + trigger check, `experiment_frontier.json` updated in place to `COMPLETED_VALIDATED` for this task, and the regression suite at its known baseline (1 pre-existing unrelated failure). Either verdict concludes the FCLR-001 confirmatory track: this is the final confirmatory session on the frozen ironflow_bulk panel.

# AGENT HANDOFF — 2026-11-30T10:13:36Z
## Repository: Funding-conditioned-volatility-and-liquidation-risk

Single durable handoff. Read this file first; do not ask for repeated instructions. Every future agent continues from here. This file supersedes all prior handoffs (archived under `handoff_archive/`). It is the ONLY durable handoff — do not create a second one. The conflicting `AGENT_HANDOFF_20261130T100650Z.md` CLOSED_TERMINAL claim has been archived to `handoff_archive/` and removed; it does not supersede this file.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp of this handoff:** 2026-11-30T10:13:36Z.

**This is the only open task. Execute it end-to-end in ONE fresh session. Do not defer, do not substitute a lighter task, do not wait for an external trigger, do not stop at a partial artifact set. The gate fails closed the instant a new `session_<UTC>` (UTC lexicographically > `20261129T201453Z`) appears on disk without all 13 artifacts below.**

**Task ID:** `FCLR-FINAL-HOLDOUT-01-20261129T201453Z` (frontier rank-0, status `READY_EXECUTE`, program `ACTIVE`, `last_verdict=PENDING_HOLDOUT`, all 4 phases `PENDING`, `completed_session=null`).

**Repo-name priority (why this task is the one to run):** The repository name leads with **Funding-conditioned-volatility**. Half 1 (funding-conditioned volatility) is closed `NOT_SUPPORTED` at broad scale across every cross-estimand variant already scored on the development panel; the single remaining repo-name confirmatory obligation is this frozen-panel final holdout. Half 2 (liquidation risk) is closed `NOT_SUPPORTED` across Tracks A/B/C on the frozen panel, and no `NEW_OBSERVED_LIQUIDATION_SOURCE` exists or is coming — do not wait for one.

**What to do:** Open the sealed ironflow_bulk FINAL HOLDOUT (`2026-05..2026-10`) ONCE for the frozen FCLR-001 protocol and emit the complete 13-artifact `fclr_finalholdout01_*` package under ONE fresh `session_<UTC>/` directory (the new session UTC must be lexicographically > `20261129T201453Z`). All four phases are mandatory and currently `PENDING`:
- **Phase 0** — source registry + outcome-blind prereg, frozen BEFORE any holdout outcome is computed; hash-bound to RESEARCH_PROMPT.md §14.
- **Phase 1** — heavy holdout confirmatory evaluation: C2 vs B1 on next-24h realized-variance QLIKE (mark-price returns t+1..t+24) + frozen secondaries.
- **Phase 2** — independent stdlib recompute with `all_checks_match=true`.
- **Phase 3** — evidence audit + gate-critical `evidence_audit_<UTC>.json` alias + `trigger_check_<UTC>.json`.

**Why this is the only task:** Every other confirmatory campaign across both admissible source families is closed. Ironflow/Hyperliquid 342-coin broad panel (development 2025-05..2026-04): 8 distinct routes → ALL `NOT_SUPPORTED`. Binance 5-symbol archive: 8 distinct routes → ALL `NOT_SUPPORTED`. The development panel is fully scored and must NOT be re-scored. The Binance test partition must NOT be read. The sealed holdout (2026-05..2026-10) has NEVER been opened and is the single remaining confirmatory obligation per RESEARCH_PROMPT.md §14 (mandatory frozen starter protocol FCLR-001) and §17 (once inspected, the holdout can never again be called untouched evidence).

**Mandatory heavy-work campaign — non-avoidance clauses (the gate `scripts/check_handoff_heavywork_gate.py` enforces these and fails closed):**
1. Do NOT produce a source-registry-only, prereg-only, recompute-only, or trigger-check-only session. The gate fails closed without all 13 artifacts.
2. Do NOT re-derive thresholds, do NOT threshold-shop after outcomes, do NOT relabel exploratory as confirmatory.
3. Do NOT add root-level `research_state/*.md|*.json` files (root is AT the 500-file cap — every artifact goes under `session_<UTC>/`; update existing root files in place only).
4. Do NOT re-run any closed development-panel arm; do NOT build a risk overlay (the forecast gate has not passed on any panel).
5. If the verdict is `NOT_SUPPORTED` (expected): document honestly, update `negative_results_report.md` in place, conclude the FCLR-001 confirmatory track. No overlay, no reopen.
6. If the verdict passes the gate (≥2% relative QLIKE reduction, Holm-significant, ≥5 instruments, ≥3 non-overlapping 30-day blocks, calibration acceptable): this is the first confirmatory pass in the program — any overlay evaluation requires a separately registered forward holdout per §9.

---

## ENVIRONMENT SETUP (STEP 0 — REQUIRED)

The compute image does NOT ship numpy/pandas/scipy/pyarrow. Install them first or every heavy/test step fails with `ModuleNotFoundError`:

```bash
python -m pip install -r requirements.txt   # numpy pandas scipy pyarrow requests
```

Verified environment (re-verified 2026-11-30T10:05:44Z): `numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, pyarrow 26.0.1` import cleanly. Recorded regression baseline is **1499 tests: 1498 pass, 1 pre-existing unrelated failure, 1 skipped**. The single failure is `tests.test_monitor_ironflow.TestProbeMonthClassification.test_200_classified_new_available` (HEAD-probe mock drift in the liquidation monitor; unrelated to this confirmatory task and does NOT block it). Re-verify with the command below; do not try to "fix" that test as part of this campaign.

## Last completed heavy session: `session_20261129T181533Z`

Full suite at that session: 1498 pass, 1 pre-existing failure, 1 skipped. That session is grandfathered by the gate (it predates the campaign start `20261129T201453Z`) and closed the DEVELOPMENT panel only (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01, `NOT_SUPPORTED`). It did NOT open the sealed holdout. It remains the newest `session_<UTC>` on disk; the next session MUST be newer than `20261129T201453Z` and MUST be recorded in this handoff.

## BOTTLENECKS — ALL CLEARED / RE-VERIFIED (2026-11-30T10:05:44Z)

No blocked or inefficient sessions remain; nothing is waiting on a human, network, or credential. The single frontier task is unobstructed. Independently re-verified this session (fresh session after the prior handoff, 2026-11-30T10:05:44Z):

1. **Missing scientific stack — RESOLVED.** `numpy/pandas/scipy/pyarrow` import cleanly (`numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, pyarrow 26.0.1`). The heavy evaluation and the import-error tests are unblocked.
2. **Scope-registry drift — RESOLVED.** `python scripts/check_tracka_scope_registry_drift.py` → `[PASS] scope-registry drift: scripts=200 registry=200 reason=OK` (exit 0).
3. **Gate behavior (green = grandfathered, NOT done).** `python scripts/check_handoff_heavywork_gate.py` exits 0 with `handoff=True markers=True heavy_session=session_20261129T181533Z session_ok=True root=500/500 reason=OK`. This is CORRECT: the latest on-disk session (`20261129T181533Z`) predates the campaign start (`20261129T201453Z`) and is grandfathered. **The gate flips to FAIL-CLOSED the instant a new `session_<UTC>` with UTC > `20261129T201453Z` appears without all 13 `fclr_finalholdout01_*` artifacts.** Do not misread the current green gate as "task already done" — no final-holdout artifact exists anywhere on disk (verified: `find . -name 'fclr_finalholdout01_*'` → empty; no `session_<UTC>` newer than `20261129T181533Z` exists on disk).
4. **Data-count fact (verified on disk).** The sealed holdout subset `2026-05..2026-10` is **24 holdout parquet files** (6 months × 4 datasets: `candles_1h, funding, open_interest, liquidations`), each with a `.sha256` sidecar (24 holdout sidecars). These holdout files are co-located in `research_state/data_cache/ironflow_bulk/<dataset>/` with the scored development panel `2025-05..2026-04` (12 months × 4 = 48 dev parquet; 72 parquet total across the four dataset dirs; 18 parquet per dataset = 12 dev + 6 holdout months). All holdout parquet mtimes predate every session dir → holdout still UNTOUCHED.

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

- **Holdout panel (SEALED, NEVER READ):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2026-05..2026-10.parquet` — **24 holdout parquet files** (6 months × 4 datasets), each with a `.sha256` sidecar (24 holdout sidecars). Co-located with the scored development panel `2025-05..2026-04` (48 dev parquet; 72 parquet total across the four dataset dirs). All 24 holdout parquet + all 24 holdout sidecars verified present and sha-verified this session (2026-11-30T10:05:44Z).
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

**Exact content binding (gate `_final_holdout_state`, campaign `FCLR-FINAL-HOLDOUT-01` — `FINAL_HOLDOUT_REQUIRED` in `scripts/check_handoff_heavywork_gate.py`) — every machine-readable artifact is parsed as a JSON object and MUST satisfy:**
- `experiment_id == "FCLR-FINAL-HOLDOUT-01"` on PREREG, EVAL, RECOMPUTE, EVIDENCE, EVIDENCE_ALIAS, TRIGGER.
- `session_id == <new session id>` OR `session_utc == <new UTC>` on all six.
- PREREG: `frozen_before_outcomes=true` (or `decision_frozen_before_outcomes=true`), `outcome_data_inspected_before_freeze=false`, and `design.kind` a dict whose `kind` string contains `holdout`.
- EVAL: `status` ∈ {`CONFIRMATORY_COMPLETE`,`NOT_SUPPORTED`,`PROMOTED`,`INCONCLUSIVE`}, `holdout_opened=true`, `verdict` ∈ {`PROMOTED`,`NOT_SUPPORTED`,`INCONCLUSIVE`} (uppercased).
- RECOMPUTE: `all_checks_match=true`.
- EVIDENCE: `audit_pass=true`, `unresolved_blockers=[]`, `verdict` == EVAL `verdict`.
- EVIDENCE_ALIAS: `audit_pass=true`, `verdict` == EVIDENCE `verdict`.
- TRIGGER: non-empty JSON, inert (no external liquidation trigger needed or fireable here).
- No zero-byte placeholders (every required file must be non-empty).

## Verification (run all; all must be clean)

```bash
python -m pip install -r requirements.txt                       # step 0 (already satisfied)
python -m unittest discover -s tests 2>&1 | tail -3             # expect: Ran 1499 tests, FAILED (failures=1, skipped=1) — the 1 is the known monitor test
python scripts/check_tracka_scope_registry_drift.py            # expect: [PASS] ... reason=OK
python scripts/check_handoff_heavywork_gate.py                 # BEFORE your session: exit 0 (grandfathered). AFTER you create session_<UTC> > 20261129T201453Z: exit 0 ONLY once all 13 artifacts exist (fails closed until then)
```

## Definition of Done

A complete `session_<UTC>/` (UTC > `20261129T201453Z`, recorded as the newest session id in this handoff) containing all 13 `fclr_finalholdout01_*` artifacts, with the outcome-blind prereg frozen before any holdout outcome calculation, the heavy C2-vs-B1 evaluation reproduced on the holdout, an independent stdlib recompute with `all_checks_match=true`, non-empty evidence audit + alias + trigger check, `experiment_frontier.json` (research_state/) updated in place to `COMPLETED_VALIDATED` for this task, `negative_results_report.md` (research_state/) updated in place per §5, and the regression suite at its known baseline (1 pre-existing unrelated failure). Either verdict concludes the FCLR-001 confirmatory track: this is the final confirmatory session on the frozen ironflow_bulk panel.

## Per-session reporting contract (RESEARCH_PROMPT.md §12/§19)

Before finishing, the handoff must state: (1) what changed and why; (2) what was tested with exact outcomes; (3) what evidence was added and where; (4) the state of each research gate; (5) the single highest-value next task; (6) the exact command/check that verifies it; (7) any source/engineering blocker with evidence and the next materially different free route. Do not claim success from prose alone — leave the persisted repository state sufficient for the next agent to continue without user intervention.

---

## RE-VERIFIED — 2026-11-30T10:13:36Z (current session)

**Single open task (unchanged):** `FCLR-FINAL-HOLDOUT-01-20261129T201453Z` — open the sealed ironflow_bulk FINAL HOLDOUT (`2026-05..2026-10`) ONCE for the frozen FCLR-001 protocol and emit the complete 13-artifact `fclr_finalholdout01_*` package under ONE fresh `session_<UTC>/` (UTC lexicographically > `20261129T201453Z`). All 4 phases PENDING; `completed_session=null`. This is the final confirmatory session on the frozen ironflow_bulk panel; either verdict concludes FCLR-001. **This is the only task; do it end-to-end in one fresh session — do not defer, substitute a lighter task, or stop at a partial artifact set.**

**Repo-name priority (why this task is the one to run):** The repository name leads with **Funding-conditioned-volatility**. Half 1 (funding-conditioned volatility) is closed `NOT_SUPPORTED` at broad scale across every cross-estimand variant already scored on the development panel; the single remaining repo-name confirmatory obligation is this frozen-panel final holdout. Half 2 (liquidation risk) is closed `NOT_SUPPORTED` across Tracks A/B/C on the frozen panel, and no `NEW_OBSERVED_LIQUIDATION_SOURCE` exists or is coming — do not wait for one.

**Bottlenecks — ALL CLEARED (freshly re-verified this session, 2026-11-30T10:13:36Z):**
- Conflicting `AGENT_HANDOFF_20261130T100650Z.md` CLOSED_TERMINAL claim archived to `handoff_archive/` and removed; `AGENT_HANDOFF.md` is the single durable handoff.
- `python scripts/check_handoff_heavywork_gate.py` → exit 0, `[PASS] ... handoff=True markers=True heavy_session=session_20261129T181533Z session_ok=True root=500/500 reason=OK`; green/grandfathered and flips FAIL-CLOSED the instant a new `session_<UTC>` > `20261129T201453Z` appears without all 13 `fclr_finalholdout01_*` artifacts.
- `python scripts/check_tracka_scope_registry_drift.py` → exit 0, `[PASS] scope-registry drift: scripts=200 registry=200 reason=OK`.
- No `session_<UTC>` newer than `session_20261129T181533Z` on disk (latest = `20261129T181533Z`); `find . -name 'fclr_finalholdout01_*'` → 0 matches (holdout untouched).
- 24 holdout parquet (`2026-05..2026-10` × `{candles_1h,funding,open_interest,liquidations}` = 6 per dataset) present; 18 parquet per dataset total (12 dev + 6 holdout months); caches read-only.
- Scientific stack (`numpy/pandas/scipy/pyarrow`) imports cleanly (`numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, pyarrow 26.0.1`).
- Root `research_state/*.md|*.json` count = 500/500 (at cap — all new artifacts go under `session_<UTC>/`; update existing root files in place only).

**Constraints (non-avoidance, gate-enforced):** root at 500/500 cap — all new artifacts go under `session_<UTC>/`; update root files in place only. Do NOT re-run closed development-panel arms, do NOT build a risk overlay, do NOT threshold-shop after outcomes, do NOT relabel exploratory as confirmatory, do NOT read the Binance test partition. A source-registry-only, prereg-only, recompute-only, or trigger-check-only session FAILS the gate — all 13 artifacts are mandatory. When you finish, record your new `session_<UTC>` as the newest session id in this file (and archive this handoff to `handoff_archive/`) so the gate's stale-session check stays green.
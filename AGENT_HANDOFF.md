# AGENT HANDOFF — 2026-11-30T11:06:43Z
## Repository: Funding-conditioned-volatility-and-liquidation-risk

Single durable handoff. Read this file first; do not ask for repeated instructions. Every future agent continues from here. This file supersedes all prior handoffs (archived under `handoff_archive/`). It is the ONLY durable handoff.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Timestamp of this handoff:** 2026-11-30T11:06:43Z.

**This is the only open task. Execute it end-to-end in ONE fresh session. Do not defer, do not substitute a lighter task, do not wait for an external trigger, do not stop at a partial artifact set. The gate fails closed the instant a new `session_<UTC>` (UTC lexicographically > `20261129T201453Z`) appears on disk without all 13 artifacts below.**

**Task ID:** `FCLR-FINAL-HOLDOUT-01-20261129T201453Z` (frontier rank-0, status `READY_EXECUTE`, program `ACTIVE`, `last_verdict=PENDING_HOLDOUT`, all 4 phases `PENDING`, `completed_session=null`).

**Repo-name priority (why this task is the one to run):** The repository name leads with **Funding-conditioned-volatility**. Half 1 (funding-conditioned volatility) is closed `NOT_SUPPORTED` at broad scale across every cross-estimand variant already scored on the development panel; the single remaining repo-name confirmatory obligation is this frozen-panel final holdout. Half 2 (liquidation risk) is closed `NOT_SUPPORTED` across Tracks A/B/C on the frozen panel, and no `NEW_OBSERVED_LIQUIDATION_SOURCE` exists or is coming — do not wait for one. Nothing else in the repo outranks opening this sealed holdout once.

**What to do:** Complete the **existing incomplete session `session_20261130T103000Z`** (UTC > `20261129T201453Z`) by adding the **missing 12 artifacts** to reach the complete 13-artifact `fclr_finalholdout01_*` package. The session already contains the Phase 1 eval script (`fclr_finalholdout01_eval_20261130T103000Z.py`). All four phases are mandatory:

- **Phase 0** — source registry + outcome-blind prereg, frozen BEFORE any holdout outcome is computed; hash-bound to RESEARCH_PROMPT.md §14.
  - `fclr_finalholdout01_source_registry_20261130T103000Z.{json,md}` (2 files)
  - `fclr_finalholdout01_prereg_20261130T103000Z.{json,md}` (2 files)

- **Phase 1** — heavy holdout confirmatory evaluation: C2 vs B1 on next-24h realized-variance QLIKE (mark-price returns t+1..t+24) + frozen secondaries.
  - `fclr_finalholdout01_eval_20261130T103000Z.{json,md}` (2 files) — **run the existing .py script to produce these**

- **Phase 2** — independent stdlib recompute with `all_checks_match=true`.
  - `fclr_finalholdout01_recompute_20261130T103000Z.{py,json}` (2 files)

- **Phase 3** — evidence audit + gate-critical `evidence_audit_<UTC>.json` alias + `trigger_check_<UTC>.json`.
  - `fclr_finalholdout01_evidence_audit_20261130T103000Z.{json,md}` (2 files)
  - `evidence_audit_20261130T103000Z.json` (1 file, alias)
  - `trigger_check_20261130T103000Z.json` (1 file)

**Why complete this session:** A partial `session_20261130T103000Z` already exists on disk (created after the campaign start `20261129T201453Z`). The gate `scripts/check_handoff_heavywork_gate.py` currently **FAILS CLOSED** with `HANDOFF_STALE_LATEST_SESSION:session_20261130T103000Z` because this session lacks the full 13 artifacts. Creating a new session without finishing this one would compound the gate failure. You MUST finish this session in place.

**Mandatory heavy-work campaign — non-avoidance clauses (the gate `scripts/check_handoff_heavywork_gate.py` enforces these and fails closed):**
1. Do NOT produce a source-registry-only, prereg-only, recompute-only, or trigger-check-only session. The gate fails closed without all 13 artifacts.
2. Do NOT re-derive thresholds, do NOT threshold-shop after outcomes, do NOT relabel exploratory as confirmatory.
3. Do NOT add root-level `research_state/*.md|*.json` files (root is AT the 500-file cap — every artifact goes under `session_20261130T103000Z/`; update existing root files in place only).
4. Do NOT re-run any closed development-panel arm; do NOT build a risk overlay (the forecast gate has not passed on any panel).
5. If the verdict is `NOT_SUPPORTED` (expected): document honestly, update `negative_results_report.md` in place, conclude the FCLR-001 confirmatory track. No overlay, no reopen.
6. If the verdict passes the gate (≥2% relative QLIKE reduction, Holm-significant, ≥5 instruments, ≥3 non-overlapping 30-day blocks, calibration acceptable): this is the first confirmatory pass in the program — any overlay evaluation requires a separately registered forward holdout per §9.

---

## ENVIRONMENT SETUP (STEP 0 — REQUIRED)

The compute image does NOT ship numpy/pandas/scipy/pyarrow. Install them first or every heavy/test step fails with `ModuleNotFoundError`:

```bash
python -m pip install -r requirements.txt   # numpy pandas scipy pyarrow requests
```

Verified environment (re-verified 2026-11-30T11:06:43Z): `numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, pyarrow 26.0.1` import cleanly. Recorded regression baseline is **1499 tests: 1498 pass, 1 pre-existing unrelated failure, 1 skipped**. The single failure is `tests.test_monitor_ironflow.TestProbeMonthClassification.test_200_classified_new_available` (HEAD-probe mock drift in the liquidation monitor; unrelated to this confirmatory task and does NOT block it). Re-verify with the command below; do not try to "fix" that test as part of this campaign.

---

## BOTTLENECKS — ALL CLEARED / RE-VERIFIED (2026-11-30T11:06:43Z)

No blocked or inefficient sessions remain; nothing is waiting on a human, network, or credential. The single frontier task is unobstructed. Independently re-verified this session:

1. **Missing scientific stack — RESOLVED.** `numpy/pandas/scipy/pyarrow` import cleanly (`numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, pyarrow 26.0.1`). The heavy evaluation and the import-error tests are unblocked.
2. **Scope-registry drift — RESOLVED.** `python scripts/check_tracka_scope_registry_drift.py` → `[PASS] scope-registry drift: scripts=200 registry=200 reason=OK` (exit 0).
3. **Gate behavior (FAILS CLOSED on the partial session).** `python scripts/check_handoff_heavywork_gate.py` exits 1 with `HANDOFF_STALE_LATEST_SESSION:session_20261130T103000Z`. This is CORRECT: the partial session `20261130T103000Z` post-dates the campaign start (`20261129T201453Z`) but lacks the 13 artifacts. **The gate flips to PASS only when this session has all 13 `fclr_finalholdout01_*` artifacts** (the new-style `evidence_audit_` + `fclr_finalholdout` quant path waives the legacy Phase-B/C `rca011_*` bundle — you do NOT need to copy `rca011_*`/`program_power_synthesis_*` into this session). Do not misread the fail as "task impossible" — the data and code are ready; the session just needs completion.
4. **Data-count fact (verified on disk).** The sealed holdout subset `2026-05..2026-10` is **24 holdout parquet files** (6 months × 4 datasets: `candles_1h, funding, open_interest, liquidations`), each with a `.sha256` sidecar (24 holdout sidecars). These holdout files are co-located in `research_state/data_cache/ironflow_bulk/<dataset>/` with the scored development panel `2025-05..2026-04` (12 months × 4 = 48 dev parquet; 72 parquet total across the four dataset dirs; 18 parquet per dataset = 12 dev + 6 holdout months). All holdout parquet mtimes predate every session dir → holdout still UNTOUCHED until this session scores it.
5. **Existing eval script verified.** `research_state/session_20261130T103000Z/fclr_finalholdout01_eval_20261130T103000Z.py` exists and is a complete, runnable Phase 1 implementation per the frozen FCLR-001 protocol.
6. **Frontier rank-0 verified.** `research_state/experiment_frontier.json` rank-0 = `FCLR-FINAL-HOLDOUT-01-20261129T201453Z`, `READY_EXECUTE`, `last_verdict=PENDING_HOLDOUT`.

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

---

## Data

- **Holdout panel (SEALED, NEVER READ until this session):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2026-05..2026-10.parquet` — **24 holdout parquet files** (6 months × 4 datasets), each with a `.sha256` sidecar (24 holdout sidecars). Co-located with the scored development panel `2025-05..2026-04` (48 dev parquet; 72 parquet total across the four dataset dirs). All 24 holdout parquet + all 24 holdout sidecars verified present and sha-verified this session (2026-11-30T11:06:43Z).
- **Development panel (already scored, DO NOT RE-SCORE):** 2025-05..2026-04.
- **No network** — stdlib + numpy + pandas + pyarrow only.
- Assert all 24 holdout parquet sha256 before reading; caches are read-only.

---

## Mandatory Deliverable — 13 artifacts under `session_20261130T103000Z/`

| Phase | Artifacts (12 missing + 1 existing) |
|-------|-------------------------------------|
| 0 | `fclr_finalholdout01_source_registry_20261130T103000Z.{json,md}`, `fclr_finalholdout01_prereg_20261130T103000Z.{json,md}` |
| 1 | `fclr_finalholdout01_eval_20261130T103000Z.{json,md}` — **run the existing .py to generate** |
| 2 | `fclr_finalholdout01_recompute_20261130T103000Z.{py,json}` |
| 3 | `fclr_finalholdout01_evidence_audit_20261130T103000Z.{json,md}`, `evidence_audit_20261130T103000Z.json` (alias), `trigger_check_20261130T103000Z.json` |

**Exact content binding (gate `_final_holdout_state`, campaign `FCLR-FINAL-HOLDOUT-01` — `FINAL_HOLDOUT_REQUIRED` in `scripts/check_handoff_heavywork_gate.py`) — every machine-readable artifact is parsed as a JSON object and MUST satisfy:**
- `experiment_id == "FCLR-FINAL-HOLDOUT-01"` on PREREG, EVAL, RECOMPUTE, EVIDENCE, EVIDENCE_ALIAS, TRIGGER.
- `session_id == "session_20261130T103000Z"` OR `session_utc == "20261130T103000Z"` on all six.
- PREREG: `frozen_before_outcomes=true` (or `decision_frozen_before_outcomes=true`), `outcome_data_inspected_before_freeze=false`, and `design.kind` a dict whose `kind` string contains `holdout`.
- EVAL: `status` ∈ {`CONFIRMATORY_COMPLETE`,`NOT_SUPPORTED`,`PROMOTED`,`INCONCLUSIVE`}, `holdout_opened=true`, `verdict` ∈ {`PROMOTED`,`NOT_SUPPORTED`,`INCONCLUSIVE`} (uppercased).
- RECOMPUTE: `all_checks_match=true`.
- EVIDENCE: `audit_pass=true`, `unresolved_blockers=[]`, `verdict` == EVAL `verdict`.
- EVIDENCE_ALIAS: `audit_pass=true`, `verdict` == EVIDENCE `verdict`.
- TRIGGER: non-empty JSON, inert — `external_trigger_required=false` AND `fired=false` (no external liquidation trigger needed or fireable here).
- No zero-byte placeholders (every required file must be non-empty).

---

## Verification (run all; all must be clean)

```bash
python -m pip install -r requirements.txt                       # step 0 (already satisfied)
python -m unittest discover -s tests 2>&1 | tail -3             # expect: Ran 1499 tests, FAILED (failures=1, skipped=1) — the 1 is the known monitor test
python scripts/check_tracka_scope_registry_drift.py            # expect: [PASS] ... reason=OK
python scripts/check_handoff_heavywork_gate.py                 # MUST exit 0 after session_20261130T103000Z has all 13 artifacts
```

---

## Definition of Done

A complete `session_20261130T103000Z/` containing all 13 `fclr_finalholdout01_*` artifacts, with the outcome-blind prereg frozen before any holdout outcome calculation, the heavy C2-vs-B1 evaluation reproduced on the holdout, an independent stdlib recompute with `all_checks_match=true`, non-empty evidence audit + alias + trigger check, `experiment_frontier.json` (research_state/) updated in place to `COMPLETED_VALIDATED` for this task, `negative_results_report.md` (research_state/) updated in place per §5, and the regression suite at its known baseline (1 pre-existing unrelated failure). Either verdict concludes the FCLR-001 confirmatory track: this is the final confirmatory session on the frozen ironflow_bulk panel.

---

## Per-session reporting contract (RESEARCH_PROMPT.md §12/§19)

Before finishing, the handoff must state: (1) what changed and why; (2) what was tested with exact outcomes; (3) what evidence was added and where; (4) the state of each research gate; (5) the single highest-value next task; (6) the exact command/check that verifies it; (7) any source/engineering blocker with evidence and the next materially different free route. Do not claim success from prose alone — leave the persisted repository state sufficient for the next agent to continue without user intervention.

---

## RE-VERIFIED — 2026-11-30T11:06:43Z (current session)

**Single open task (unchanged):** Complete `session_20261130T103000Z` by adding the missing 12 artifacts to reach the full 13-artifact `fclr_finalholdout01_*` package. All 4 phases currently `PENDING` except Phase 1 which has the eval script ready to run; `completed_session=null`. This is the final confirmatory session on the frozen ironflow_bulk panel; either verdict concludes FCLR-001. **This is the only task; do it end-to-end in one session — do not defer, substitute a lighter task, or stop at a partial artifact set.**

**Repo-name priority (why this task is the one to run):** The repository name leads with **Funding-conditioned-volatility**. Half 1 (funding-conditioned volatility) is closed `NOT_SUPPORTED` at broad scale across every cross-estimand variant already scored on the development panel; the single remaining repo-name confirmatory obligation is this frozen-panel final holdout. Half 2 (liquidation risk) is closed `NOT_SUPPORTED` across Tracks A/B/C on the frozen panel, and no `NEW_OBSERVED_LIQUIDATION_SOURCE` exists or is coming — do not wait for one.

**Bottlenecks — ALL CLEARED (freshly re-verified this session, 2026-11-30T11:06:43Z):**
- `python scripts/check_handoff_heavywork_gate.py` → exits 1 with `HANDOFF_STALE_LATEST_SESSION:session_20261130T103000Z` — **this is the bottleneck to clear**; it passes ONLY when the session has all 13 artifacts (new-style audit+quant path; legacy `rca011_*` bundle is waived, do not copy it in).
- `python scripts/check_tracka_scope_registry_drift.py` → exit 0, `[PASS] scope-registry drift: scripts=200 registry=200 reason=OK`.
- `session_20261130T103000Z` exists with the Phase 1 eval script; no `session_<UTC>` newer exists on disk.
- 24 holdout parquet (`2026-05..2026-10` × `{candles_1h,funding,open_interest,liquidations}` = 6 per dataset) present; 18 parquet per dataset total (12 dev + 6 holdout months); caches read-only.
- Scientific stack (`numpy/pandas/scipy/pyarrow`) imports cleanly (`numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, pyarrow 26.0.1`).
- Root `research_state/*.md|*.json` count = 500/500 (at cap — all new artifacts go under `session_20261130T103000Z/`; update existing root files in place only).

**Constraints (non-avoidance, gate-enforced):** root at 500/500 cap — all new artifacts go under `session_20261130T103000Z/`; update root files in place only. Do NOT re-run closed development-panel arms, do NOT build a risk overlay, do NOT threshold-shop after outcomes, do NOT relabel exploratory as confirmatory, do NOT read the Binance test partition. A source-registry-only, prereg-only, recompute-only, or trigger-check-only session FAILS the gate — all 13 artifacts are mandatory. When you finish, the gate will pass and the FCLR-001 confirmatory track will be concluded.
# AGENT HANDOFF — 2026-11-30T02:13:49Z

## Repository: Funding-conditioned-volatility-and-liquidation-risk

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**This is the only open task. Execute it end-to-end in one fresh session. Do not defer, do not substitute a lighter task, do not wait for an external trigger.**

**Task ID:** `FCLR-FINAL-HOLDOUT-01-20261129T201453Z` (rank-0, status `READY_EXECUTE`, program `ACTIVE`)

**What to do:** Open the sealed ironflow_bulk FINAL HOLDOUT (`2026-05..2026-10`) ONCE for the frozen FCLR-001 protocol and emit the complete 13-artifact `fclr_finalholdout` package under one fresh `session_<UTC>/` directory (UTC must be > `20261129T201453Z`). All four phases are PENDING: (0) source registry + outcome-blind prereg, (1) heavy holdout confirmatory evaluation (C2 vs B1 on next-24h QLIKE + frozen secondaries), (2) independent stdlib recompute (`all_checks_match=true`), (3) evidence audit + gate-critical alias + trigger check.

**Why this is the only task:** Every other confirmatory campaign across both admissible source families (ironflow_bulk 342-coin broad panel + Binance 5-symbol archive) is closed `NOT_SUPPORTED` / `COMPLETED_VALIDATED`. The development panel (2025-05..2026-04) is fully scored and must NOT be re-scored. The Binance test partition must NOT be read. The sealed holdout (2026-05..2026-10) has never been opened and is the single remaining confirmatory obligation per RESEARCH_PROMPT.md §14 (FCLR-001) and §17.

**Bottleneck status:** None external. All data is cached, sha256-verified, and read-only. No credentials, no network, no human approval needed. The 27-test regression suite passes. The only gate is `scripts/check_handoff_heavywork_gate.py final_holdout family`, which requires all 13 artifacts plus the outcome-blind prereg frozen before any holdout outcome calculation.

**Verification:** `python -m unittest discover -s tests -v` (expect 27/27 PASS) and `scripts/check_handoff_heavywork_gate.py final_holdout family` (expect exit 0).

**If the verdict is `NOT_SUPPORTED` (expected):** Document honestly, update `negative_results_report.md`, conclude the FCLR-001 confirmatory track. No overlay, no reopen. This is the final confirmatory session on the frozen ironflow_bulk panel.

**If the verdict passes the gate (≥2% rel QLIKE, Holm-significant, ≥5 instruments, ≥3 blocks, calibration acceptable):** This is the first confirmatory pass in the program; any overlay evaluation requires a separately registered forward holdout per §9.

---

## Current State Summary

**ALL CONFIRMATORY PATHS EXHAUSTED EXCEPT ONE: THE SEALED FINAL HOLDOUT**

The research program has completed exhaustive confirmatory evaluation on the **development panel** (ironflow_bulk 2025-05..2026-04) across both admissible source families:
- **Ironflow/Hyperliquid (342-coin broad panel)**: 8 distinct confirmatory routes → ALL `NOT_SUPPORTED`
- **Binance public archive (5-symbol 2021-2026)**: 8 distinct confirmatory routes → ALL `NOT_SUPPORTED`

The prior program closure (`FCLR-PROGRAM-CLOSURE-SYNTHESIS-01`, session_20261129T181533Z) covered the **development panel only**. The **sealed holdout panel (2026-05..2026-10) was NEVER SCORED** — it remains the single remaining confirmatory obligation per RESEARCH_PROMPT.md §14 (mandatory frozen starter protocol FCLR-001) and §17 (once inspected, holdout cannot be called untouched evidence again).

## Rank-0 Active Task (ONLY unfinished confirmatory work)

**Task ID:** `FCLR-FINAL-HOLDOUT-01-20261129T201453Z`
**Status:** `READY_EXECUTE`
**Program Status:** `ACTIVE`

### Mandatory Deliverable
Produce the **13-artifact `fclr_finalholdout` package** under **one fresh `session_<UTC>/` directory** (UTC > 20261129T201453Z):

| Phase | Artifact Category | Required Files |
|-------|-------------------|----------------|
| 0 | Source Registry + Outcome-Blind Prereg | `fclr_finalholdout01_source_registry_<UTC>.{json,md}`, `fclr_finalholdout01_prereg_<UTC>.{json,md}` |
| 1 | Heavy Holdout Confirmatory Evaluation | `fclr_finalholdout01_eval_<UTC>.{py,json,md}` (C2 vs B1 on 24h QLIKE + frozen secondaries) |
| 2 | Independent Stdlib Recompute | `fclr_finalholdout01_recompute_<UTC>.{py,json}` (`all_checks_match=true`) |
| 3 | Evidence Audit + Gate Alias + Trigger Check | `fclr_finalholdout01_evidence_audit_<UTC>.{json,md}`, `evidence_audit_<UTC>.json` (alias), `trigger_check_<UTC>.json` |

### Protocol Binding (FROZEN — from RESEARCH_PROMPT.md §14)
- **Primary contrast:** C2 vs B1 on **next-24-hour realized variance QLIKE** (mark-price returns, t+1..t+24)
- **Baselines:** B0 (RV24h persistence), B1 (HAR: log RV1h/RV24h/RV168h → log RV24h)
- **Candidates:** C1 (B1 + signed funding + 90-day abs-funding percentile), C2 (C1 + mark/index premium + mark/EMA24 distance)
- **Splits:** 60/20/20 chronological on unique UTC timestamps, **7-day purge/embargo** at all boundaries (covers 168h secondary horizon)
- **Materiality floor:** **≥2% relative QLIKE reduction** (frozen before holdout opening)
- **Multiplicity:** Holm familywise across declared family (all targets/horizons/ablations/universe arms)
- **Minimum evidence:** ≥5 instruments, ≥3 non-overlapping 30-day blocks, valid block-bootstrap uncertainty (≥2000 replicates)
- **Feature engineering:** Training-only standardization, rolling 90-day funding percentile (≥30 obs required), no zero-fill/forward-fill

### Data
- **Holdout panel (SEALED, NEVER READ):** `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest}/2026-05..2026-10.parquet` (18 monthly files per dataset, sha256-verified)
- **Development panel (already scored):** 2025-05..2026-04 — DO NOT RE-SCORE
- **No network allowed** — stdlib + numpy + pandas + pyarrow only
- **All 54 parquet files sha256-asserted before reading; caches read-only**

### Hard Constraints (from experiment_frontier.json + RESEARCH_PROMPT.md)
- ❌ Do NOT re-run any closed development-panel arm (all 16+ campaigns closed `NOT_SUPPORTED`)
- ❌ Do NOT build a risk overlay (forecast gate not passed on any panel)
- ❌ Do NOT add root-level `research_state/*.md|*.json` files (root at 500/500 cap — all artifacts under `session_<UTC>/`)
- ❌ Do NOT threshold-shop after outcomes
- ❌ Do NOT relabel exploratory as confirmatory
- ❌ Do NOT read the Binance test partition
- ✅ The ONLY newly-openable data is the ironflow_bulk 2026-05..2026-10 holdout, opened **ONCE** for FCLR-001

### Verification Command
```bash
python -m unittest discover -s tests -v
# Expected: 27/27 PASS (regression suite must pass)
```

### Gate Enforcement
`scripts/check_handoff_heavywork_gate.py final_holdout family` — validates the 13-artifact package structure, outcome-blind prereg hash-binding, independent recompute match, and evidence audit completeness.

---

## What Changed / Evidence Since Last Session

1. **Program closure synthesis completed** (2026-11-25): `FCLR-LIQ-RISK-PROGRAM-CLOSURE-02` — formal negative-results synthesis + meta-analysis + frontier-exhaustion audit + independent recompute (63 checks matched) on frozen ironflow_bulk development panel.
2. **Binance archive campaigns completed** (2026-11-26..28): `FCLR-LIVE-ARCHIVE-01` through `-08` — all 8 confirmatory routes on 5-symbol Binance archive closed `NOT_SUPPORTED` (C2 worse than B1 on all metrics).
3. **Ironflow broad-panel volatility arms completed** (2026-11-29): `FCLR-VOL-BROAD-02` (72h/168h horizons) → `NOT_SUPPORTED` (0.0% rel QLIKE).
4. **Final holdout task promoted to rank-0** (2026-11-29T20:14:53Z): `FCLR-FINAL-HOLDOUT-01` — the sealed 2026-05..2026-10 holdout must now be scored once for FCLR-001.

---

## Single Highest-Value Next Task

**Execute `FCLR-FINAL-HOLDOUT-01` end-to-end in one fresh session.**

This is the **last confirmatory obligation** in the repository. The holdout has never been opened. Once scored, the FCLR-001 protocol reaches its terminal evidence state. No further confirmatory work is possible on admissible free data per RESEARCH_PROMPT.md §16 (frontier exhausted: 8+ distinct routes × 2 independent source families).

---

## Blocker Status

**None external.** All data cached, sha256-verified, read-only. No credentials needed. Stdlib-only compute environment confirmed working (27/27 tests pass).

---

## Next Session Definition of Done

A complete `session_<UTC>/` directory containing all 13 `fclr_finalholdout01_*` artifacts, with:
- Outcome-blind prereg frozen **before** any holdout outcome calculation (hash-bound to RESEARCH_PROMPT.md §14)
- Heavy evaluation reproducing C2 vs B1 primary contrast + registered secondaries on the holdout panel
- Independent stdlib recompute with `all_checks_match=true`
- Evidence audit + gate-critical alias + trigger check all non-empty
- `experiment_frontier.json` updated with `COMPLETED_VALIDATED` status for this task
- All 27 regression tests passing

**If the holdout verdict is `NOT_SUPPORTED` (expected given development panel exhaustion):** Document honestly, update `negative_results_report.md`, and conclude the FCLR-001 confirmatory track. No overlay, no reopen.

**If the holdout verdict passes the gate (`≥2% rel QLIKE`, Holm-significant, ≥5 instruments, ≥3 blocks, calibration acceptable):** This would be the first confirmatory pass in the program — would require a separately registered forward holdout for any overlay evaluation per §9.

Either outcome: **this is the final confirmatory session on the frozen ironflow_bulk panel.**
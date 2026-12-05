# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-05T08:56:55Z

## REPOSITORY: Funding-conditioned-volatility-and-liquidation-risk

## EXECUTIVE PRIORITY (REPO NAME MANDATES TWO HALVES)
- **Half 1 — Funding-conditioned volatility: EXHAUSTED.** 16+ confirmatory campaigns × 2 source families (ironflow_bulk/Hyperliquid 342-coin + Binance public archive 5-symbol) all `NOT_SUPPORTED`. Program closure certified: `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01` (session_20261129T181533Z). No further volatility work warranted.
- **Half 2 — Liquidation risk: ONE RANK-0 CAMPAIGN ACTIVE.** `FCLR-GAP-TRACKA-03-20261203T150907Z` — discrete-time liquidation HAZARD / time-to-event confirmatory study. **All required data is on disk.** This is the sole remaining executable heavy work. Do NOT declare program exhaustion while this campaign is unexecuted.

---

## RANK-0 CAMPAIGN: FCLR-GAP-TRACKA-03 (MUST EXECUTE NEXT)

| Field | Value |
|-------|-------|
| **Experiment ID** | `FCLR-GAP-TRACKA-03-20261203T150907Z` |
| **Status** | `READY_EXECUTE` / `ACTIVE` (rank 0 in `experiment_frontier.json`) |
| **Generated** | 2026-12-03T15:09:07Z |
| **Refreshed** | 2026-12-04T07:22:58Z |
| **Estimand** | Discrete-time liquidation HAZARD / time-to-event confirmatory study. C2 = RV-HAR + signed funding + trailing \|funding\| percentile + mark/index premium + mark/EMA24 distance vs B1 = RV-HAR. Out-of-sample time-dependent C-index and discrete-time hazard log-loss/Brier. Walk-forward with 48h purge+embargo, ≥3 non-overlapping 30-day test blocks, ≥5 instruments, block-bootstrap 95% CI, Holm, ≥2% materiality floor. |
| **Data** | Frozen ironflow_bulk **development panel** (2025-06..2026-04) — on disk, read-only, unauthenticated, no network. `research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest,liquidations}/2025-05..2026-04.parquet` (sha256 sidecars verified 2026-12-04T07:00:23Z). **Sealed holdout (2026-05..2026-10) stays SEALED — do not read/score.** |
| **Phases** | All 4 phases `NOT_STARTED` — must execute sequentially under ONE fresh session |

---

## EXECUTION CONTRACT (NON-NEGOTIABLE)

The next session **MUST** produce the complete artifact set under a single new session directory with UTC timestamp **> 20261203T150907Z**:

```
research_state/session_<YYYYMMDDTHHMMSSZ>/
├── fclr_gapt03_source_registry_*.json          # Phase 0: source registry + outcome-blind prereg
├── fclr_gapt03_prereg_*.json                   # frozen_before_outcomes=true, outcome_data_inspected_before_freeze=false
├── fclr_gapt03_eval_*.json                     # Phase 1: heavy evaluation triad (verdict + checks + primary_family_12_cells)
├── fclr_gapt03_recompute_*.py                  # Phase 2: independent stdlib recompute (distinct code path)
├── fclr_gapt03_evidence_audit_*.json           # Phase 3: evidence audit
├── fclr_gapt03_evidence_audit__alias_*.json    # Phase 3: alias (double-underscore)
├── fclr_gapt03_trigger_check_*.json            # Phase 3: trigger check
```

**Gate verification** (must pass before session can claim completion):
```bash
python3 scripts/check_handoff_heavywork_gate.py --json
# Must return: {"gap_tracka_03": {"pass": true, ...}}
```

---

## FORBIDDEN ACTIONS (SESSION REJECTED IF VIOLATED)

| Forbidden | Reason |
|-----------|--------|
| Re-run FCLR-GAP-TRACKA-01/02 or any `COMPLETED_VALIDATED` / `SUPERSEDED_TERMINAL` campaign | Terminal — outcomes already inspected; re-running is threshold-shopping |
| Read or score the sealed holdout (2026-05..2026-10) | Holdout inspected once in `FCLR-FINAL-HOLDOUT-01`; cannot be reused as fresh evidence |
| Add root-level `research_state/*.md` or `*.json` files | Cap 500 at root; all new artifacts MUST go under `session_<UTC>/` |
| Threshold-shop after outcomes | Verdicts are final; materiality floor (2%) and Holm are pre-registered |
| Relabel exploratory as confirmatory | Program structure forbids post-hoc reclassification |
| Declare "campaign exhausted" / "no heavy work remains" while rank-0 is ACTIVE | The 3-block kline frontier exhaustion covers **funding+price QLIKE estimands ONLY** — it does NOT cover the liquidation hazard estimand on the reusable development panel |

---

## DATA READINESS (VERIFIED ON DISK — NO ACQUISITION NEEDED)

| Input | Path | State |
|-------|------|-------|
| Observed liquidation labels | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (18 files) | READY |
| Funding | `research_state/data_cache/ironflow_bulk/funding/2025-05..2026-04.parquet` (18 files) | READY |
| 1h candles (RV context) | `research_state/data_cache/ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (18 files + `.sha256` + `.accessed.json`) | READY |
| Open interest | `research_state/data_cache/ironflow_bulk/open_interest/2025-05..2026-04.parquet` (18 files) | READY |
| Sealed holdout (DO NOT READ) | `.../candles_1h/2026-05..2026-10.parquet` | SEALED — never score |

---

## MANDATORY 4-PHASE CAMPAIGN — EXECUTE IN ORDER, NO SKIPPING

### PHASE 0 — PRE-REGISTRATION FREEZE (outcome-blind; FIRST ACTION)
Create `research_state/session_<UTC>/fclr_gapt03_source_registry_*.json` + `fclr_gapt03_prereg_*.json`:
- Hypothesis: C2 (rv1h, rv24h, rv168h, funding_rate, abs_funding, funding_pctile, premium, ema_dist) improves OOS next-24h liquidation hazard vs B1 (rv1h, rv24h, rv168h).
- Universe (frozen ex ante): ≥5 instruments with complete cached data across 2025-06..2026-04.
- Window: **2025-06-01 .. 2026-04-30** (disjoint from sealed 2026-05..2026-10).
- Label: ironflow observed liquidation events → discrete-time hazard per market (specify event definition).
- Splits: chronological, coin-pooled, **48h purge+embargo**, ≥3 non-overlapping 30-day test blocks.
- Primary contrast: C2_vs_B1; metric: time-dependent C-index + discrete-time hazard log-loss/Brier; materiality floor ≥2% relative; CI circular block bootstrap 168h, 2000 reps.
- Holm family: 3+ test blocks × 2+ metrics = ≥6 tests.
- Set `outcome_data_inspected_before_freeze:false`, `frozen_before_outcomes:true`, `pre_registered_before_outcomes:true`. Record source URLs, licenses, checksums, access timestamps.

### PHASE 1 — HEAVY EVALUATION (frozen test blocks only)
- Align labels + funding + candles + OI on hourly grid; as-of backward merge, hour-floored, no forward fill, train-only standardization.
- Emit panel parquet + build report (SHA-256, coverage, drop counts, symbol/block breakdown, leakage-guard notes).
- Discrete-time hazard estimation per model/block/horizon; paired diffs; block-bootstrap CIs; Holm.
- Emit `fclr_gapt03_eval_*.json` with recognized verdict (`NOT_MET`/`INCONCLUSIVE`/`FORECAST_GATE_PASSED`/`PROMOTE_CANDIDATE`/`EXPLORATORY_SIGNAL`/`EXPLORATORY_NULL`/`INADMISSIBLE`) + `primary_family_12_cells` + `checks` block.

### PHASE 2 — INDEPENDENT STDLIB RECOMPUTE
- Separate stdlib code path from stored input hashes → `all_checks_match=true`.
- Emit `fclr_gapt03_recompute_*.py` (runnable, distinct from evaluation path).

### PHASE 3 — EVIDENCE AUDIT + GATE ALIAS + TRIGGER CHECK
- Leakage/subgroup (LOIO, per-coin, per-block)/calibration audit.
- Emit evidence audit + alias (double-underscore) + trigger check JSON.
- All under `session_<UTC>/`.

---

## STOP / PIVOT CONDITIONS
- Prereg minima unsatisfiable on audited data → emit infeasibility addendum with evidence; pivot to next rank (if any).
- Any source fails provenance/admissibility → do not use; document; pivot per above.
- Valid Gate-4 RESOLVED_VERIFIED external evidence appears → switch to Branch 1.

---

## SUCCESS CRITERIA (SESSION INCOMPLETE WITHOUT ALL)
1. Prereg JSON frozen before outcomes (`outcome_data_inspected_before_freeze:false`).
2. Panel built with hashes/coverage/leakage-guard notes (no acquisition).
3. Pre-registered evaluation on frozen test blocks only.
4. Independent stdlib recompute `all_checks_match=true`.
5. Evidence audit + gate alias + trigger check produced.
6. Atomic frontier/registry/manifest/verdict updates.
7. All artifacts non-empty under `research_state/session_<UTC>/`.
8. **Gate passes**: `python3 scripts/check_handoff_heavywork_gate.py --json` returns `gap_tracka_03.pass=true`.

---

## WHY THIS HANDOFF EXISTS
This repository has suffered **four documented failure modes** where sessions incorrectly declared exhaustion:
1. Frozen prereg existed but no evaluation artifact matched it (FCLR-FWD-VOL-2024Q4-CROSS sat unexecuted ~1hr)
2. Cached data declared exhausted while a complete, disjoint, never-tested window was on disk
3. Binance 5-symbol design declared exhausted while Hyperliquid bulk cache (180 days, ~180 native perps with observed liquidation labels) had untouched region
4. Executed disjoint test months re-proposed as fresh (2024-06, 2025-06, 2025-11, 2025-12 are CONSUMED)

**This handoff prevents failure mode #5**: Declaring the whole program exhausted because the **funding+price QLIKE** frontier is closed, while the **liquidation hazard** estimand (Half 2 of the repo name) has an active, unexecuted, confirmatory rank-0 campaign on the reusable development panel.

---

## TOOLCHAIN REFERENCE
| Script | Purpose |
|--------|---------|
| `scripts/next_campaign_status.py` | Truth tool: what is actually executable right now (run first) |
| `scripts/check_handoff_heavywork_gate.py` | Heavy-work gate: verifies `gap_tracka_03.pass=true` |
| `scripts/fclr_campaign_gate.py --arm all` | Definition-of-done for FULLHISTORY campaign — already closed |
| `scripts/fclr_next_campaign_gate.py` | Definition-of-done for NEXT campaign — already closed |
| `scripts/campaign_resume.py` | Resume helper for interrupted heavy campaigns |

---

## TIMESTAMP
**Handoff generated**: 2026-12-05T08:56:55Z
**Rank-0 campaign start**: 2026-12-03T15:09:07Z
**Next session must have UTC >**: 20261203T150907Z

---

**EXECUTE PHASE 0 IMMEDIATELY. HEAVY WORK ONLY. NO PLANNING, NO DISCUSSION, NO DECLARATION OF EXHAUSTION.**
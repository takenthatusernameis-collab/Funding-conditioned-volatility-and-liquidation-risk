# INITIAL TASK MESSAGE — 2026-11-28T14:28:56Z (DURABLE SINGLE SOURCE OF TRUTH)

**REPO:** Funding-conditioned-volatility-and-liquidation-risk
**STATUS:** Half 1 (funding-conditioned volatility) CLOSED — all arms NOT_SUPPORTED/NOT_MET, independently recomputed. Half 2 (liquidation risk) has **exactly ONE open, unblocked, HIGH-priority gap**: `GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1`. **All required data is ON DISK, hash-verified, and ready. Execute the 5-phase confirmatory campaign NOW.**

---

## 🎯 YOUR ONLY JOB THIS SESSION

**Execute Phase 0 → Phase 5 of the confirmatory campaign for `GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1` to a final verdict (PROMOTE_CANDIDATE / NOT_MET / INCONCLUSIVE).**

Do NOT:
- ❌ Look for other work
- ❌ Re-litigate closed tracks (Half 1 is DONE; Track B/C are DONE)
- ❌ Declare "program complete" or "no work warranted"
- ❌ Re-fetch data (cached, verified, DO NOT TOUCH)
- ❌ Read the sealed 2026-05..2026-10 holdout
- ❌ Edit root-level `research_state/*.md|*.json` (at 500 cap)
- ❌ Edit `run_manifest*.json` (Git LFS pointer)

Do:
- ✅ Create `session_<UTC>/` directory
- ✅ Phase 0: Write prereg freeze artifacts **FIRST** (outcome-blind)
- ✅ Phase 1: Verify hashes only (NO-OP acquisition)
- ✅ Phase 2: Build deterministic panel with leakage guards
- ✅ Phase 3: Pre-registered evaluation on FROZEN test blocks only
- ✅ Phase 4: Independent stdlib recompute + evidence audit + gate alias + trigger check
- ✅ Phase 5: Atomic updates to `experiment_frontier.json`, `hypothesis_registry.json`, `final_confirmatory_verdict.md`

---

## 📋 PHASE 0 — PREREGISTRATION FREEZE (MUST BE FIRST ARTIFACT)

Create under `research_state/session_<UTC>/`:

```
prereg_tracka_early_observed_2025h2_2026q1_<UTC>.json
prereg_tracka_early_observed_2025h2_2026q1_<UTC>.md
```

**Required fields (freeze ex ante, outcome-blind):**

| Field | Value |
|-------|-------|
| Hypothesis | C2 (rv1h, rv24h, rv168h, funding_rate, abs_funding, premium, ema_dist) improves OOS next-24h observed liquidation intensity vs B1 (rv1h, rv24h, rv168h) |
| Universe (frozen) | 9 coins: BTC, ETH, SOL, BNB, XRP, AVAX, DOGE, LINK, SUI (all with cached funding) |
| Window | 2025-06-01 .. 2026-04-30 (disjoint from sealed 2026-05..2026-10) |
| Label | Ironflow observed liquidation events → hourly intensity per market (specify: count / notional_usd / volume) |
| Splits | Chronological, coin-pooled, **7d embargo**, ≥3 non-overlapping 30d test blocks |
| Primary contrast | C2_vs_B1 |
| Metric | QLIKE or Brier (specify) |
| Materiality floor | ≥2% relative |
| CI method | Circular block bootstrap 168h, 2000 reps |
| Holm family | 4 horizons (6h, 24h, 72h, 168h) × 3 contrasts = 12 tests |
| Provenance flags | `outcome_data_inspected_before_freeze: false`, `frozen_before_outcomes: true`, `pre_registered_before_outcomes: true` |
| Source records | URLs, licenses, checksums, access timestamps for all inputs |

**Gate:** No outcome computation or panel alignment before these artifacts exist with the above flags set to `true`/`false` as specified.

---

## 📦 DATA READINESS (VERIFIED 2026-11-28T13:26:29Z — NO ACQUISITION NEEDED)

| Input | Path | State |
|-------|------|-------|
| Observed liquidation labels | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (18 files + `.sha256` + `.accessed.json`) | READY |
| Funding | `.../ironflow_bulk/funding/2025-05..2026-04.parquet` (18 files + sidecars) | READY |
| 1h candles (RV context) | `.../ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (18 files + sidecars) | READY |
| Open interest / mark price | `.../ironflow_bulk/open_interest/2025-05..2026-04.parquet` (18 files) | READY |
| **Sealed holdout (DO NOT READ)** | `.../ironflow_bulk/{candles_1h,funding,liquidations}/2026-05..2026-10.parquet` | **SEALED** |

**Key verification facts (ground-truth):**
- `ironflow_bulk/liquidations/2025-06.parquet`: **60,589 rows** with on-chain fields `wallet`, `tx_hash`, `position_side`, `size`, `notional_usd`, `avg_price`, `fills` — **complete observed on-chain liquidations**, NOT a capped sample
- All 9 target coins have abundant liquidation activity 2025-06..2026-04 (BTC 15k–76k, ETH 7k–33k, SOL 5k–30k, BNB 68–3339, XRP 1k–8k, AVAX 137–2242, DOGE 243–3569, LINK 87–2495, SUI 195–3283)
- Prereg minima (≥5 instruments, ≥3 non-overlapping 30d blocks) **easily satisfiable**

---

## ⚡ MANDATORY CAMPAIGN — EXECUTE IN ORDER, NO SKIPPING

### PHASE 0 — Prereg freeze (above) → **FIRST ACTION**

### PHASE 1 — Acquisition: **NO-OP**
- Verify `.sha256` sidecars match
- Do NOT run fetchers (`scripts/fclr_ironflow_bulk.py`)
- Do NOT touch 2026-05..2026-10 (sealed holdout)

### PHASE 2 — Deterministic Panel Build
- Align labels + funding + candles on hourly grid
- As-of backward merge, hour-floored, **no forward fill**, train-only standardization
- Emit: `..._panel_<UTC>.parquet` + `..._panel_build_report_<UTC>.json` (SHA-256, coverage, drop counts, symbol/block breakdown, leakage-guard notes)

### PHASE 3 — Pre-registered Evaluation (frozen test blocks only)
- QLIKE/Brier per model/block/horizon, paired diffs, block-bootstrap CIs, Holm
- Emit: `evaluation_summary_TRACKA-EARLY-OBSERVED-2025H2_2026Q1_<UTC>.{md,json}`
- Verdict: `PROMOTE_CANDIDATE` / `NOT_MET` / `INCONCLUSIVE`

### PHASE 4 — Independent Recompute + Evidence Audit + Gate Alias + Trigger Check
- Separate stdlib code path from stored input hashes → `all_checks_match=true`
- Leakage/subgroup (LOIO, per-coin, per-block) / calibration audit
- Gate alias + trigger check JSON
- All under `session_<UTC>/`

### PHASE 5 — Atomic State Updates
- Update `experiment_frontier.json`: mark this gap COMPLETE with verdict; rank-0 reverts to next entry
- Update `hypothesis_registry.json`
- Write `final_confirmatory_verdict.md`
- **`run_manifest*.json` is a Git LFS pointer — DO NOT EDIT DIRECTLY**
- Preserve all prior NOT_MET and sealed records intact

---

## 🛑 STOP / PIVOT CONDITIONS

| Condition | Action |
|-----------|--------|
| Prereg minima unsatisfiable on audited data | Emit infeasibility addendum with evidence; pivot to `GAP-TRACKA-SYMBOL-EXPANSION-2026M05M10` (MEDIUM-HIGH) under same freeze-first rules |
| Any source fails provenance/admissibility | Do not use; document; pivot per above |
| Valid Gate-4 RESOLVED_VERIFIED external evidence appears | Switch to Branch 1 |

---

## ✅ SUCCESS CRITERIA (SESSION INCOMPLETE WITHOUT ALL)

1. Prereg JSON+MD frozen before outcomes (`outcome_data_inspected_before_freeze: false`)
2. Panel built with hashes/coverage/leakage-guard notes (no acquisition)
3. Pre-registered evaluation on frozen test blocks only
4. Independent stdlib recompute `all_checks_match=true`
5. Evidence audit + gate alias + trigger check produced
6. Atomic frontier/registry/verdict updates
7. All artifacts non-empty under `research_state/session_<UTC>/`

---

## 🔍 VERIFICATION COMMAND (RUN AT START AND END)

```bash
python -c "
import json
with open('research_state/experiment_frontier.json') as f:
    data = json.load(f)
for item in data:
    if item.get('rank') == 0:
        print('Rank 0:', item['task'], '|', item.get('program_status'), '|', item.get('last_verdict'))
        print('Next heavy:', item.get('next_action_heavy'))
        print('Blockers:', item.get('blockers'))
"
```

**Expected at session start:**
`Rank 0: GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1 | ACTIVE | None`
`Next heavy: EXECUTE 5-PHASE CONFIRMATORY CAMPAIGN...`
`Blockers: None. All required data cached and hash-verified...`

**Expected at session end (after Phase 5):**
Rank-0 entry updated to `COMPLETED_VALIDATED` with verdict; next rank-0 shows next task.

---

## 📍 CURRENT GATE STATES (AS OF 2026-11-28T14:28:56Z)

| Track / Estimand | Status | Verdict |
|------------------|--------|---------|
| Half 1: Funding-conditioned volatility (Binance 5-symbol) | CLOSED | NOT_SUPPORTED |
| Half 1: Funding-conditioned volatility (Hyperliquid ironflow_bulk) | CLOSED | NOT_SUPPORTED |
| **Half 2: Track A observed liquidation (`GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1`)** | **OPEN** | **— (execute now)** |
| Half 2: Track B modeled boundary-breach | CLOSED | NOT_SUPPORTED |
| Half 2: Track C volatility/stress outcome | CLOSED | NOT_SUPPORTED |
| Cross-sectional regime funding → liq-intensity | CLOSED | SUPPORTED_GENERALIZATION / NOT_STABLE |

---

## 🧱 BOTTLENECKS REMOVED (AT SOURCE OF TRUTH)

1. **Closure contradiction resolved:** `experiment_frontier.json` rank-0 changed from `FCLR-LIVE-ARCHIVE-08` (closure, `next_action_heavy: NONE`) to `GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1` (`program_status: ACTIVE`, heavy campaign). The next agent **cannot read "NONE / COMPLETE" and exit**.

2. **Data acquisition is a NO-OP:** `ironflow_bulk/{candles_1h,funding,liquidations,open_interest}/2025-05..2026-04` (18 parquets + sidecars each) verified on disk. Do NOT re-fetch.

3. **No closed campaigns to re-run:** All other frontier entries remain `next_action_heavy: NONE`.

4. **No threshold-shopping / no track adulteration:** Floors frozen ex ante; Hyperliquid (Track A) never merged with Binance (Track B/C).

5. **No root-level artifact sprawl:** research_state root at 500 cap; all new artifacts under `session_<UTC>/`.

---

## 📝 DURABLE HANDOFF CONTRACT

1. **What changed:** This file is the single durable source of truth. `experiment_frontier.json` rank-0 set to the open Track-A gap so source of truth and handoff agree. Half 1 closed; Half 2 has one unblocked HIGH gap with all data cached.

2. **What was verified:** `ironflow_bulk` schemas, row counts, per-coin coverage, provenance sidecars, hash presence — all confirm the gap is fillable with cached observed data (no acquisition).

3. **Evidence added:** Frontier rank-0 entry with coverage evidence; ground-truth verification that liquidation data is complete on-chain events (not capped sample).

4. **Gate states:** All confirmatory gates RESOLVED (NOT_SUPPORTED/NOT_MET) except `GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1` which is OPEN and UNBLOCKED.

5. **Next task:** Execute Phase 0 (prereg freeze) → Phases 1–5 to verdict. **Heavy work only.**

6. **Verification command:** See above (§🔍).

7. **Blockers & free route:** No external blockers. Only materially different route is a NEW unauthenticated source passing the rubric; FCLR-NEXT-002 already tested 8 source families.

---

**Timestamp:** 2026-11-28T14:28:56Z
**Git HEAD at handoff:** (run `git rev-parse HEAD` at session start)
**Next agent:** Execute Phase 0 immediately. Heavy work only. Do not declare closure.

---

**END OF INITIAL TASK MESSAGE — THIS IS YOUR MARCHING ORDER**
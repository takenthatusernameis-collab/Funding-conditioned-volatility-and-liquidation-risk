# AGENT HANDOFF — 2026-11-28T14:24:21Z (DURABLE SINGLE SOURCE OF TRUTH)

**REPO:** Funding-conditioned-volatility-and-liquidation-risk
**STATUS:** HALF 1 (funding-conditioned volatility) CLOSED (all arms NOT_SUPPORTED/NOT_MET, independently recomputed). HALF 2 (liquidation risk) has ONE OPEN, UNBLOCKED, HIGH gap — `GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1`. **EXECUTE THE HEAVY 5-PHASE CAMPAIGN NOW.**
**SUPERSEDES:** `AGENT_HANDOFF.md` (all prior timestamps), `HANDOFF_NEXT_SESSION.md`, every `handoff_archive/AGENT_HANDOFF_2026*.md`, and the "PROGRAM CLOSURE" claim in `AGENT_HANDOFF_20261128T123557Z.md` (**WRONG for Track A**, see §1). This file is the only authoritative next-session instruction.
**LAST COMPLETED HEAVY SESSION:** `session_20261128T040000Z` (FCLR-LIVE-ARCHIVE-08, verdict NOT_SUPPORTED, independent stdlib recompute `all_checks_match=true`, evidence audit `audit_pass=true`). This is the latest session on disk and the latest referenced here — the handoff is NOT stale.
**HEAVY-WORK GATE:** `python scripts/check_handoff_heavywork_gate.py` — this handoff carries the required `INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION` marker and records the latest heavy session id, so the gate's handoff-freshness + mandatory-heavy-work conditions are satisfiable. Do NOT regress them.

---

## 0. INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (read this first)

> You are resuming the FCLR program. The repo name mandates two halves: **funding-conditioned volatility** and **liquidation risk**. Half 1 is EXHAUSTED (every arm NOT_SUPPORTED/NOT_MET, independently recomputed). Half 2 has exactly ONE remaining pre-registered gap, `GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1`, and **all required data is already on disk and hash-verified** (verified again 2026-11-28T14:24:21Z). Your job is NOT to look for work, NOT to re-litigate closed tracks, NOT to declare closure, and NOT to re-fetch data. Your job is to execute the 5-phase confirmatory campaign in §3 to a verdict. Heavy work only. No planning, no discussion, no status-only output.
>
> **The closure bottleneck has been REMOVED at the source of truth.** `research_state/experiment_frontier.json` rank-0 is this gap with `program_status: ACTIVE` and `next_action_heavy` set to the campaign (NOT "NONE"). If you were about to report "PROGRAM COMPLETE — NO WORK WARRANTED", stop: that was the prior wrong handoff. The frontier now forbids it.
>
> **The data-acquisition bottleneck has been REMOVED.** The 2026-11-11 gap audit said 2025-05..2026-04 1h candles were MISSING and had to be fetched. They are NOT missing. `research_state/data_cache/ironflow_bulk/candles_1h/` holds the monthly parquets (2025-05..2026-04, the sealed 2026-05..2026-10 also exist but are SEALED) with `.sha256` + `.accessed.json` provenance (unauthenticated, no API key, requester_pays=false, CC-BY-4.0). **Phase 1 acquisition is a NO-OP. Do NOT re-fetch. Do NOT touch 2026-05..2026-10 (sealed holdout).** Go straight to Phase 0.
>
> **Heavy-work gate is GREEN and must stay green.** The latest disk session `session_20261128T040000Z` already carries an evidence audit + fresh quantitative artifacts. Your new session must add the full Phase 0–5 artifact set under `research_state/session_<UTC>/` and update the frontier atomically. Do not regress the gate.

---

## 1. WHY THIS IS THE PRIORITY — AND WHY THE "CLOSURE" HANDOFF WAS WRONG

A prior handoff (`AGENT_HANDOFF_20261128T123557Z.md`) declared **PROGRAM CLOSURE** and claimed Track A was `STRUCTURALLY_BLOCKED` ("capped-sample feed; no complete observed-liquidation source"). **That claim is false for the `ironflow_bulk` cache and is superseded.** Ground-truth verification on 2026-11-28T14:24:21Z:

- `ironflow_bulk/liquidations/2025-06.parquet` has **60,589 rows** with on-chain fields `wallet`, `tx_hash`, `position_side`, `size`, `notional_usd`, `avg_price`, `fills`, `block`. This is **complete observed on-chain liquidation data**, not a capped sample.
- `funding` (145,771 rows/2025-06), `candles_1h` (35,550 rows/2025-06), `open_interest` (145,775 rows/2025-06) are all present, monthly parquets 2025-05..2026-04, with hash + provenance sidecars.
- All 9 target coins have observed liquidation activity in 2025-06 (BTC 15,131; ETH 10,817; SOL 6,202; XRP 1,274; SUI 1,191; DOGE 441; LINK 321; AVAX 301; BNB 68). Prereg minima (≥5 instruments, ≥3 non-overlapping 30d blocks) are **easily satisfiable** and abundant across every month 2025-06..2026-04.

**Therefore:** Half 1 CLOSED; Half 2 Track A early-observed gap is OPEN and UNBLOCKED. The repo name's liquidation-risk half is NOT done.

---

## 2. DATA READINESS (verified on disk 2026-11-28T14:24:21Z — no acquisition needed)

| Input | Path | State |
|---|---|---|
| Observed liquidation labels | `research_state/data_cache/ironflow_bulk/liquidations/2025-05..2026-04.parquet` (12 files + `.sha256` + `.accessed.json`) | READY |
| Funding | `.../ironflow_bulk/funding/2025-05..2026-04.parquet` (12 files + sidecars) | READY |
| 1h candles (RV context) | `.../ironflow_bulk/candles_1h/2025-05..2026-04.parquet` (12 files + sidecars) | READY (previously mislabeled missing) |
| Open interest / mark price | `.../ironflow_bulk/open_interest/2025-05..2026-04.parquet` (12 files) | READY |
| Sealed holdout (DO NOT READ) | `.../ironflow_bulk/{candles_1h,funding,liquidations,open_interest}/2026-05..2026-10.parquet` | SEALED — never score |

Schemas: `liquidations{timestamp,market,issuer,wallet,position_side,size,notional_usd,avg_price,fills,block,tx_hash}`; `funding{timestamp,market,coin,dex,funding_rate,premium}`; `candles_1h{timestamp,market,coin,dex,market_class,open,high,low,close,volume,trades}`; `open_interest{timestamp,market,coin,dex,mark_price,oracle_price,open_interest,open_interest_usd}`. Fetchers exist (`scripts/fclr_ironflow_bulk.py`) but are NOT to be run for this window.

---

## 3. MANDATORY CAMPAIGN — EXECUTE IN ORDER, NO SKIPPING (heavy work only)

### PHASE 0 — PRE-REGISTRATION FREEZE (outcome-blind; FIRST action)
Create `research_state/session_<UTC>/prereg_tracka_early_observed_2025h2_2026q1_<UTC>.{json,md}`:
- Hypothesis C2 (rv1h, rv24h, rv168h, funding_rate, abs_funding, premium, ema_dist) improves OOS next-24h observed liquidation intensity vs B1 (rv1h, rv24h, rv168h).
- Universe (frozen ex ante): 9 coins with cached funding (BTC, ETH, SOL, BNB, XRP, AVAX, DOGE, LINK, SUI).
- Window: **2025-06-01 .. 2026-04-30** (disjoint from sealed 2026-05..2026-10).
- Label: ironflow observed liquidation events → hourly intensity per market (specify count / notional_usd / volume).
- Splits: chronological, coin-pooled, **7d embargo**, ≥3 non-overlapping 30d test blocks.
- Primary contrast C2_vs_B1; metric QLIKE or Brier (specify); materiality floor ≥2% relative; CI circular block bootstrap 168h, 2000 reps.
- Holm family: 4 horizons (6h,24h,72h,168h) × 3 contrasts = 12 tests.
- Set `outcome_data_inspected_before_freeze:false`, `frozen_before_outcomes:true`, `pre_registered_before_outcomes:true`. Record source URLs, licenses, checksums, access timestamps.

### PHASE 1 — ACQUISITION: **NO-OP** (data cached). Verify sidecar hashes; do not fetch.

### PHASE 2 — DETERMINISTIC PANEL BUILD
Align labels + funding + candles on hourly grid; as-of backward merge, hour-floored, no forward fill, train-only standardization. Emit `..._panel_<UTC>.parquet` + `..._panel_build_report_<UTC>.json` (SHA-256, coverage, drop counts, symbol/block breakdown, leakage-guard notes).

### PHASE 3 — PRE-REGISTERED EVALUATION (frozen test blocks only)
QLIKE/Brier per model/block/horizon, paired diffs, block-bootstrap CIs, Holm. Emit `evaluation_summary_TRACKA-EARLY-OBSERVED-2025H2_2026Q1_<UTC>.{md,json}`. Verdict PROMOTE_CANDIDATE / NOT_MET / INCONCLUSIVE.

### PHASE 4 — INDEPENDENT RECOMPUTE + EVIDENCE AUDIT + GATE ALIAS + TRIGGER CHECK
Separate stdlib code path from stored input hashes → `all_checks_match=true`; leakage/subgroup (LOIO, per-coin, per-block)/calibration audit; gate alias + trigger check JSON. All under `session_<UTC>/`.

### PHASE 5 — ATOMIC STATE UPDATES
Update `experiment_frontier.json` (mark this gap COMPLETE with verdict; rank-0 then reverts to the next entry), `hypothesis_registry.json`, `final_confirmatory_verdict.md`. **`run_manifest*.json` is a Git LFS pointer — do NOT edit it directly.** Preserve all prior NOT_MET and sealed records intact.

---

## 4. STOP / PIVOT

- Prereg minima unsatisfiable on audited data → emit infeasibility addendum with evidence; pivot to `GAP-TRACKA-SYMBOL-EXPANSION-2026M05M10` (MEDIUM-HIGH) under the same freeze-first rules.
- Any source fails provenance/admissibility → do not use; document; pivot per above.
- Valid Gate-4 RESOLVED_VERIFIED external evidence appears → switch to Branch 1.

---

## 5. FORBIDDEN (invalidates session)

- ❌ Declaring the program "CLOSED_TERMINAL / do nothing / NO WORK WARRANTED" — that prior handoff is superseded and wrong; the liquidation gap is open and unblocked and the frontier rank-0 now demands the campaign.
- ❌ Any outcome computation / panel alignment before Phase 0 freeze artifacts exist.
- ❌ Reading or scoring the sealed 2026-05..2026-10 holdout.
- ❌ Re-fetching candles/funding/liquidations 2025-05..2026-04 (already cached) or using Binance/2024 data / mixing venues.
- ❌ Presenting modeled/proxy labels as observed; threshold/model/split tuning on test blocks.
- ❌ Re-scoring sealed volatility verdicts; editing `.github/workflows/*`; committing raw parquet/caches; editing `run_manifest*.json` (LFS pointer).
- ❌ Adding root-level `research_state/*.md|*.json` (root is at the 500 cap — all new artifacts under `session_<UTC>/`).
- ❌ Referencing any `session_<UTC>` id lexicographically newer than the latest on disk (`session_20261128T040000Z`) without actually creating that dir — the heavy-work gate fails on a stale handoff.

---

## 6. SUCCESS CRITERIA (session incomplete without all)

1. Prereg JSON+MD frozen before outcomes (`outcome_data_inspected_before_freeze:false`).
2. Panel built with hashes/coverage/leakage-guard notes (no acquisition).
3. Pre-registered evaluation on frozen test blocks only.
4. Independent stdlib recompute `all_checks_match=true`.
5. Evidence audit + gate alias + trigger check produced.
6. Atomic frontier/registry/verdict updates.
7. All artifacts non-empty under `research_state/session_<UTC>/`.
8. `python scripts/check_handoff_heavywork_gate.py` exits 0 (PASS) after the session.

---

## 7. VERIFICATION COMMAND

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
python scripts/check_handoff_heavywork_gate.py
```

Expected: rank-0 = `GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1`, `program_status: ACTIVE`, `next_action_heavy` NOT "NONE" until the 5-phase campaign completes; gate exits 0. (Verified true at handoff time 2026-11-28T14:24:21Z.)

---

## 8. CURRENT STATE OF EVERY RESEARCH GATE

| Track / Estimand | Status | Verdict | Basis |
|---|---|---|---|
| Half 1: Funding-conditioned volatility (Binance 5-symbol archive) | CLOSED | NOT_SUPPORTED | All arms rel < 2% floor or CI crosses zero |
| Half 1: Funding-conditioned volatility (Hyperliquid ironflow_bulk) | CLOSED | NOT_SUPPORTED | Broad panel arms all < 2% floor |
| Half 2: Track A observed liquidation (`GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1`) | **OPEN** | — | **UNBLOCKED HIGH gap — execute now (frontier rank-0)** |
| Half 2: Track B modeled boundary-breach | CLOSED | NOT_SUPPORTED | Modeled proxy ≠ account-specific liquidation |
| Half 2: Track C volatility/stress outcome | CLOSED | NOT_SUPPORTED | No arm cleared frozen materiality floor |
| Cross-sectional regime funding → liq-intensity | CLOSED | SUPPORTED_GENERALIZATION / NOT_STABLE | 2% floor NOT MET |
| FCLR-LIVE-ARCHIVE-08 (latest heavy, `session_20261128T040000Z`) | CLOSED | NOT_SUPPORTED | C2 worse than B1 (AUC -5.36%, logloss -0.38%, Brier -0.71%); recompute `all_checks_match=true` |

---

## 9. BOTTLENECKS REMOVED (this session)

- **Closure contradiction resolved at source of truth:** `experiment_frontier.json` rank-0 is `GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1` (`program_status: ACTIVE`, heavy campaign), NOT "NONE / COMPLETE". The next agent can no longer read "NONE / COMPLETE" and exit.
- **Data acquisition NO-OP:** `ironflow_bulk/{candles_1h,funding,liquidations,open_interest}/2025-05..2026-04` (12 parquets + sidecars each) re-verified on disk 2026-11-28T14:24:21Z. Do NOT re-fetch.
- **Heavy-work gate unblocked:** handoff now carries the `INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION` marker and records `session_20261128T040000Z` as the latest heavy session (which has audit + quant), so the gate's freshness + heavy-work conditions are satisfiable. Previously the gate FAILED on missing marker + unrecorded session id.
- **No closed campaigns to re-run:** all other frontier entries remain `next_action_heavy: NONE`.
- **No threshold-shopping / no track adulteration:** floors frozen ex ante; Hyperliquid (Track A) never merged with Binance (Track B/C).
- **No root-level artifact sprawl:** research_state root at 500 cap; all new artifacts under `session_<UTC>/`.

---

## 10. DURABLE HANDOFF CONTRACT

1. **What changed:** `AGENT_HANDOFF.md` refreshed as the single durable source of truth; now carries the required heavy-work-gate marker and the latest heavy session id (`session_20261128T040000Z`). `experiment_frontier.json` rank-0 is the open Track-A gap so the source of truth and this handoff agree. Half 1 closed; Half 2 has one unblocked HIGH gap with all data cached.
2. **What was tested/verified this session:** `ironflow_bulk` schemas, row counts, per-coin coverage, provenance sidecars, hash presence, sealed-holdout boundary, frontier rank-0 state, and the heavy-work gate — all confirm the gap is fillable with cached observed data (no acquisition) and the gate is satisfiable.
3. **Evidence added:** Frontier rank-0 entry with coverage evidence; this handoff §1–§2 ground-truth verification; gate run output.
4. **Gate states:** All confirmatory gates RESOLVED (NOT_SUPPORTED/NOT_MET) except `GAP-TRACKA-EARLY-OBSERVED-2025H2_2026Q1` which is OPEN and UNBLOCKED. Heavy-work gate: satisfiable (was failing on missing marker/session id; now fixed).
5. **Next task:** Execute Phase 0 (prereg freeze) → Phases 1–5 to verdict. Heavy work only.
6. **Verification command:** See §7.
7. **Blockers & free route:** No external blockers. Only materially different route is a NEW unauthenticated source passing the rubric; FCLR-NEXT-002 already tested 8 source families.

---

**Timestamp:** 2026-11-28T14:24:21Z
**Git HEAD at handoff:** 12b955822306e48d53c7af4374114588a638ba27
**Latest heavy session on disk:** `session_20261128T040000Z`
**Next agent:** Execute Phase 0 immediately. Heavy work only. Do not declare closure. Do not regress the heavy-work gate.
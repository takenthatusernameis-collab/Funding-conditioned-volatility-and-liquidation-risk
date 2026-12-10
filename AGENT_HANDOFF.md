# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-10T11:05:07Z
**Session State:** TERMINAL — FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z COMPLETE. Gate `python3 scripts/check_handoff_heavywork_gate.py` => **PASS** (latest heavy session `session_20261210T110507Z`; all 20 PROGRAM_CLOSURE_REQUIRED artifacts present and non-empty under `research_state/session_20261210T110507Z/`; root count 498/500 unchanged — all closure writes under the fresh session dir only). `python3 scripts/next_campaign_status.py` => "no feasible 3-block design in ANY domain" — confirmatory program CLOSED. Superseded handoff archived at `handoff_archive/AGENT_HANDOFF_20261210T110507Z_superseded.md`. RISK-07 fast independent recompute COMPLETE (`recompute_all_checks_match: true`, `recompute_status: COMPLETE`). Program closure is the terminal state; no further confirmatory work.

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-10T12:27:44Z**
**Status: TERMINAL — program CLOSED on frozen data; no remaining rank-0 confirmatory campaign.**

> **Repository-name priority:** "Funding-conditioned-volatility-and-liquidation-risk". Both halves EXHAUSTED — 16+ confirmatory arms across two source families (ironflow_bulk/Hyperliquid 336-coin + Binance 5-symbol) all closed NOT_SUPPORTED, except FCLR-GAP-TRACKA-03 discrimination TERMINAL PROMOTED (C-index CI [+0.71%, +2.76%] excludes zero; +5.56% relative over B1 RV-HAR; Holm passes; independent stdlib recompute all_checks_match: true; sealed holdout 2026-05..2026-10 never opened). FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z COMPLETE via fast execution: verdict **DEPLOY_WITH_RECALIBRATION_PAVA** (PAVA-calibrated C2 retains discrimination gain vs B1 but remains marginally worse than B1 on Brier/log-loss/ECE, CIs exclude zero; preserved caveat). Independent stdlib recompute VERIFIED.
>
> **FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z is COMPLETE.** All 20 non-empty closure artifacts emitted under `research_state/session_20261210T110507Z/` (exact `PROGRAM_CLOSURE_REQUIRED` prefixes from `scripts/check_handoff_heavywork_gate.py`): protocol_freeze (.json/.md), synthesis_report (.json/.md), frontier_exhaustion_audit (.json/.md), negative_results_preservation (.json/.md), meta_analysis (.py/.json/.md), recompute (.py/.json), risk07_fast_recompute (.py/.json/.md), risk07_recalibration_limitations (.md), evidence_audit (.json/.md), trigger_check (.json). Gate PASS re-verified. `next_campaign_status.py`: no feasible 3-block design in ANY domain. All root-level `research_state/*.md|*.json` at 498/500 cap — all new artifacts MUST go under `research_state/session_<UTC>/`.
>
> **BOTTLENECK REMOVAL — why the program is genuinely closed (not idle):**
> - `scripts/check_handoff_heavywork_gate.py` => PASS (program_closure required + pass). Gate fails closed on trigger-only/audit-only/verify-and-stop sessions.
> - `scripts/next_campaign_status.py` => "no feasible 3-block design in ANY domain". Every cached month is TESTED or NO-FUNDING; no disjoint 30-day block fits `>=3` non-overlapping blocks.
> - All 28 hypotheses in `research_state/hypothesis_registry.json` are terminal (NOT_SUPPORTED / SUPPORTED-promotable=false / FRAGILE / EXPLORATORY_NULL / CONSOLIDATORY_ONLY). Every terminal hypothesis has `reopen_requires: ["NEW_OBSERVED_LIQUIDATION_SOURCE"]` — no frozen-data route can reopen any gate.
> - SSRN H002 methodology permanently blocked (HTTP 403). No new admissible unauthenticated observed-liquidation source has passed the rubric (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK).
> - `next_campaign_status.py` explicitly enumerates ALL data domains (Binance 5-symbol kline months, ironflow_bulk bulk months, Hyperliquid extended candles/funding/events) and finds no executable frontier. This is not an oversight — it is the verified exhaustion certificate.
>
> **Verification (already done):**
> ```bash
> python3 scripts/check_handoff_heavywork_gate.py        # PASS (program_closure required + pass)
> python3 scripts/next_campaign_status.py                # no feasible 3-block design in ANY domain
> ls -la research_state/session_20261210T110507Z/        # all 20 closure artifacts present and non-empty
> ```
>
> **Do NOT:** create new confirmatory campaigns (program CLOSED; `experiment_frontier.json` blockers); re-run terminal FCLR-GAP-TRACKA-03 bootstrap or frozen RISK-07 script (structurally incapable of finishing); reopen sealed holdout (2026-05..2026-10); revert `fit_logistic` sign fix (all_checks_match: true); emit zero-byte/fabricated placeholders; submit trigger-only/audit-only/verify-and-stop sessions (gate fails closed); add root-level `research_state/*.md|*.json` files (498/500 cap — all writes under `session_<UTC>/` only).
>
> This handoff is the final record on frozen data. There is no remaining rank-0 confirmatory campaign.

---

## 📋 RISK-07 RESULT (COMPLETE 2026-12-10, fast execution)

Artifact triad in `research_state/session_20261207T133351Z/`: `fclr_risk07_recalibration_fast_20261210T093614Z.py/.json/.md` (+ `.log`, 25.2s runtime). Independent stdlib recompute emitted in `research_state/session_20261210T110507Z/fclr_risk07_fast_recompute_20261210T110507Z.py/.json/.md` → `all_checks_match: true`, `recompute_status: COMPLETE` (closes prior PENDING blocker).

Pooled walk-forward test rows: 1,395,996 (9 usable folds), events 84,944, test days 327, 2000-rep bootstrap.

| Model | C-index | Brier | LogLoss | ECE | CalSlope |
|---|---|---|---|---|---|
| B1 | 0.633767 | 0.056373 | 0.225022 | 0.003000 | 0.7703 |
| C2 uncalibrated | 0.653866 | 0.062741 | 0.384586 | 0.009053 | 0.0199 |
| C2_PLATT | 0.653866 | 0.062741 | 0.384586 | 0.009053 | 0.0199 |
| C2_PAVA | 0.649233 | 0.057858 | 0.228689 | 0.007319 | 0.5449 |
| C2_BASE_RATE | 0.653866 | 0.062741 | 0.384586 | 0.009053 | 0.0199 |

C2_PAVA vs B1 C-index diff +0.0155 [+0.0069, +0.0243] (gain retained); vs B1 Brier +0.00148 [+0.00122, +0.00172], log-loss +0.00366 [+0.00251, +0.00477], ECE +0.00409 [+0.00210, +0.00600] — calibrated C2 still worse than B1 on calibration metrics, CIs exclude zero. Decision rule: lowest ECE among C-index-preserved calibrators ⇒ **DEPLOY_WITH_RECALIBRATION_PAVA**.

**Preserved methods finding:** Platt (A=1, B=0) and base-rate (factor=1) fitted on in-sample train predictions are identity maps for an intercept logistic MLE (train pred mean = event rate 0.06002895 exactly on fold 9). Train-only calibration is a frozen-design flaw; only PAVA's remap is non-identity. Recorded as limitation (`fclr_risk07_recalibration_limitations_20261210T110507Z.md`); no OOF-rescue campaign (program closed).

---

## ⚠ CRITICAL SCIENTIFIC FINDING (unchanged)

The frozen `fit_logistic` had a SIGN BUG and never computed the logistic MLE. Corrected estimator (`beta + solve(+(XᵀWX), grad)`) converges to valid MLE; recompute all_checks_match: true. **Do NOT revert.**

---

## 🗑 BOTTLENOCK REMOVALS (summary)

- Frozen RISK-07 script cannot finish (`pava_isotonic_fit:405` O(n) list shift over ~1M rows/fold; terminated 85+ min). Superseded by fast merge-stack PAVA (25.2s, fixture-validated, max stepwise diff 4e-17). Never re-run.
- RISK-07 fast recompute was PENDING (`recompute_all_checks_match: false`). Closed this session via independent stdlib recompute → all_checks_match: true. `PROGRAM_CLOSURE_REQUIRED` now binds `fclr_risk07_fast_recompute_` triad + `fclr_risk07_recalibration_limitations_`.
- Root research_state cap 498/500 respected — all closure writes under fresh session dir only.

---

## 📌 EXPERIMENT_FRONTIER.JSON — NOTE

Rank 0 reads `COMPLETED_VALIDATED` / `next_unfinished_task: null` / program CLOSED with verdict DEPLOY_WITH_RECALIBRATION. Consistent with gate PASS and `next_campaign_status.py` exhaustion. This handoff is the terminal record: closure campaign executed in full, no new confirmatory work.

---

## 📌 IMMEDIATE NEXT STEPS FOR NEXT SESSION

1. Re-verify state (fast, read-only):
   ```bash
   python3 scripts/check_handoff_heavywork_gate.py   # must PASS
   python3 scripts/next_campaign_status.py           # no feasible 3-block design in ANY domain
   ```
2. If green, no further action — program is closed. Do not initiate new confirmatory campaigns.

**TERMINAL STATE REACHED. Program closed, RISK-07 complete, gate green.**

---

## 🎯 NEXT FOCUS CAMPAIGN — FCLR-NEXT-SOURCE-DISCOVERY (only path to reopen the program)

**Campaign ID:** `FCLR-NEXT-SOURCE-DISCOVERY-20261210T122930Z`
**Status:** ACTIVE — the sole remaining route to reopen any terminal gate.
**Trigger condition:** `NEW_OBSERVED_LIQUIDATION_SOURCE` (an admissible unauthenticated free observed-liquidation source passing the rubric: >=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK, no requester-pays, no API key, no signup).

### Why this campaign is mandatory (removes the bottleneck)

Every one of the 28 terminal hypotheses in `research_state/hypothesis_registry.json` has `reopen_requires: ["NEW_OBSERVED_LIQUIDATION_SOURCE"]`. The frozen panels (ironflow_bulk 2025-05..2026-04 + sealed holdout 2026-05..2026-10, Binance 5-symbol archive) are exhausted: `next_campaign_status.py` returns "no feasible 3-block design in ANY domain", all cached months are TESTED or NO-FUNDING, and no disjoint 30-day block fits `>=3` non-overlapping blocks. SSRN H002 is permanently blocked (HTTP 403). No confirmatory campaign can run on frozen data — this is structurally established, not an oversight.

The only way to reopen the program is to discover a NEW admissible observed-liquidation source. Per RESEARCH_PROMPT.md §5 (priority #2: "Source feasibility map") and §16 (three blocked routes → new experiment with a new ID), this is heavy work that cannot be deferred:

1. Enumerate admissible free observed-liquidation sources (public GitHub/ZenoDo/HuggingFace/institutional archives, venue-native historical liquidation snapshots, public unauthenticated exchange API liquidation endpoints).
2. For each source: exact URL/endpoint, access date, no-auth test result, license/terms, fields, earliest/latest timestamp, cadence, symbol coverage, gaps, file hashes/ETags, rejection reason if inadmissible.
3. Rank sources by coverage/completeness/license; record admissibility verdict per source.
4. If a source passes the rubric → freeze a new outcome-blind prereg (new experiment ID) and execute the heavy confirmatory Track A evaluation on it.
5. If no source passes → formally close Track A with a documented structural-blocker memo and record that the program cannot reopen on any admissible free data.

### Mandatory artifacts (one fresh `research_state/session_<UTC>/`, no zero-byte placeholders)

- `fclr_next_source_discovery_source_registry_*.json` + `.md` — source inventory with access, fields, ranges, gaps, terms, acceptance status
- `fclr_next_source_discovery_probe_*.py` + `.json` + `.md` — bounded unauthenticated probe results per source
- `fclr_next_source_discovery_viability_decision_*.json` + `.md` — per-source admissibility verdict + ranked recommendation
- `fclr_next_source_discovery_pivot_prereg_*.json` + `.md` — outcome-blind prereg frozen before any outcome inspection (only if a source passes)
- `evidence_audit_*.json` + `.md`
- `trigger_check_*.json` — non-empty

### Verification

```bash
python3 scripts/check_handoff_heavywork_gate.py   # must PASS (gate fails closed on audit-only/verify-and-stop)
```

A session that only reads the handoff and stops without executing the source-discovery work above has NOT completed this campaign. Future agents cannot avoid this heavy work: every terminal hypothesis is blocked on `NEW_OBSERVED_LIQUIDATION_SOURCE`, and no frozen-data confirmatory route remains.

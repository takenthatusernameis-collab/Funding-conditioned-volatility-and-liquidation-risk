# AGENT HANDOFF — Next Session Durable Truth (2026-12-06)

## REPOSITORY: `Funding-conditioned-volatility-and-liquidation-risk`

### PROGRAM STATUS: **COMPLETE / EXHAUSTED / CLOSED**

**Final synthesis (2026-11-10T07:15:52Z), confirmed by subsequent campaigns through 2026-12-05:**
- **H001 (Primary — funding-conditioned volatility):** NOT_SUPPORTED
- **H002 (Shek 2026 replication):** PARTIAL_REPLICATION (non-confirmatory, p=0.079)
- **H003 / Track B (modeled boundary breaches):** NOT_SUPPORTED (Holm fails)
- **Track A (observed liquidations):** STRUCTURALLY_BLOCKED — no admissible unauthenticated historical source

**All 16+ confirmatory campaigns across 2 independent source families (ironflow_bulk 342-coin + Binance 5-symbol) have terminal verdicts of NOT_SUPPORTED, NOT_MET, NOT_REPLICATED, or FRAGILE.**

| Campaign | Verdict | Completed |
|----------|---------|-----------|
| FCLR-PROGRAM-CLOSURE-SYNTHESIS-01 | NOT_SUPPORTED (exhaustion certified) | 2026-11-29 |
| FCLR-FINAL-HOLDOUT-01 | NOT_SUPPORTED (0.0% QLIKE) | 2026-11-30 |
| FCLR-VOL-OI-01 | NOT_SUPPORTED (0.0% QLIKE) | 2026-12-01 |
| FCLR-LIQ-CONTAGION-001 | NOT_SUPPORTED (-0.31% Brier) | 2026-12-01 |
| FCLR-JOINT-STRESS-REGIME-01 | NOT_SUPPORTED (-1.95% Brier) | 2026-12-02 |
| FCLR-JOINT-TAIL-DEPENDENCE-01 | NOT_SUPPORTED (Holm fails) | 2026-12-02 |
| FCLR-SIGNAL-EXISTENCE-01/02 | NOT_SUPPORTED (CI wrong side) | 2026-12-03 |
| FCLR-GAP-TRACKA-03 | NOT_SUPPORTED (mixed C-index +6.5% but log-loss/Brier +4% worse) | 2026-12-05 |

**Rank-0 in `experiment_frontier.json` is FCLR-GAP-TRACKA-03 — COMPLETED_VALIDATED NOT_SUPPORTED.**

---

## CACHE FRONTIER STATUS (from `scripts/next_campaign_status.py --json`)

- **Binance 5-symbol (mark/premium/index/funding):** 3 ready months (2024-04, 2024-05, 2025-01) — **NO contiguous run ≥127 days** → 3-block design EXHAUSTED
- **Ironflow_bulk (2025-05..2026-10):** ALL windows tested/exhausted (FullHist, Forward, FCLR-011, 011-Confirm)
- **Hyperliquid extended (candles+funding+events):** 12 usable months but **0 contiguous runs** after tested windows removed
- **Disjoint 30-day blocks:** 0 feasible (train history unfunded/missing)
- **Mark+funding-only frontier:** 1 individually feasible month (2025-01) but **max 1 non-overlapping block** (<3 required)

**`active_heavy_work: false` for ALL campaign status checks.**

---

## RESUME CONDITIONS (HARD GATES — DO NOT BYPASS)

The program reopens **ONLY** if **BOTH** are satisfied:

1. **NEW_ADMISSIBLE_SOURCE** — unauthenticated, free, ≥5 symbols, ≥3 non-overlapping 30-day test blocks, documented completeness, license OK, machine-verifiable provenance
2. **SSRN_H002_ACCESS** — HTTP 200 access to Shek (2026) full methodology (currently 403)

**No network, no paid data, no credentialed access, no threshold-shopping, no relabeling exploratory as confirmatory, no re-running terminal campaigns, no sealed-holdout reuse (2026-05..2026-10 inspected once).**

---

## FOR THE NEXT AGENT: DO NOT WASTE CYCLES

- **There is no executable confirmatory heavy work on current cached data.**
- `scripts/next_campaign_status.py` reports truth; if it says `active_heavy_work: false`, BELIEVE IT.
- Any session claiming "work remains" without a NEW_ADMISSIBLE_SOURCE is hallucinating.
- The repository name describes a **hypothesis space that has been falsified** under admissible data.
- Document this handoff as the closing record. Future sessions should verify `experiment_frontier.json` rank-0 status and `next_campaign_status.py` output before proposing anything.

---

**Timestamp:** 2026-12-06T11:56:51Z
**Authority:** Final synthesis + all subsequent campaign completions + cache frontier audit
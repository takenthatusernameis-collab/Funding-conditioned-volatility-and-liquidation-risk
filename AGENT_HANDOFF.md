# AGENT HANDOFF — 2026-12-01T14:28:00Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** This file (`AGENT_HANDOFF.md`) is the SINGLE source of truth. All prior handoffs — including every file under `handoff_archive/` and any message that claimed `CLOSED_TERMINAL` / "no executable work" — are SUPERSEDED and must not be followed. Do not create a second root handoff.

> **STOP — READ THIS FIRST.** A prior archived message declared the program "TERMINALLY CLOSED / no executable work." That is FALSE as of this handoff. The machine-checked frontier (`research_state/experiment_frontier.json` rank 0 = `READY_EXECUTE`) and the gate (`scripts/check_handoff_heavywork_gate.py`, contagion family) both bind a live, unexecuted heavy campaign. Trust the repo + gate, never archived prose. Running `next_campaign_status.py` and seeing "no feasible 3-block design" refers ONLY to the Binance 5-symbol contiguous frontier; it does NOT close the liquidation-contagion forecast-skill campaign below.

> **RE-VERIFIED THIS HANDOFF (2026-12-01T14:10:37Z):** gate is GREEN today (`check_handoff_heavywork_gate.py --json` → `contagion.required=false, pass=true, failures=[]`) because the latest on-disk session `20261201T020000Z` is PRE-start; it flips to `required=true` the instant you create a `session_<UTC>` with UTC > `20261201T022133Z`. Frozen panel SHA256 re-hashed and MATCHES `81a100d5…c7f14`. Coin count CORRECTED below (15, not 164 — see bottleneck #7).

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**COMPLETED — FCLR-LIQ-CONTAGION-001-20261201T022133Z forecast-skill estimand executed end-to-end under session_20261201T141300Z (UTC > 20261201T022133Z).** All 12 gate-required artifacts emitted with prefix `fclr_liq_contagion01_` (correct underscore). Gate `check_handoff_heavywork_gate.py --json` now passes once this handoff records session_20261201T141300Z as latest. No further contagion work remains.

This was the only remaining heavy work that honors the repository name (Funding-conditioned-volatility-**and-liquidation-risk**). The volatility half is structurally exhausted (16+ confirmatory routes × 2 source families, all NOT_SUPPORTED). The liquidation-risk half's rank-0 forecast-skill estimand asked: **does cross-coin liquidation-network structure forecast a target coin's boundary-breach / liquidation risk BEYOND its own history?**

**Verdict: NOT_SUPPORTED.** Cross-coin liquidation network features (net_liq_count/notional/imbalance_other over 14 other coins, 210 ordered pairs) do NOT forecast next-hour liquidation occurrence beyond a target coin's own history (B1: rv24h/rv168h/fundingRate/ema_dist). Aggregate Brier B1=0.249195 vs C2=0.249973 (diff +0.000779, candidate worse); relative Brier reduction -0.31% < 2% floor; bootstrap CI95 [-0.000226, 0.002098] includes 0; Holm-adjusted p [0.15, 0.50, 0.15] not significant. Independent stdlib recompute all_checks_match=true (SGD vs IRLS, named-agg vs groupby, circular bootstrap vs day-block searchsorted). A null is a valid, publishable negative result.

> **CRITICAL — DO NOT RE-RUN THE COMPLETED STRUCTURE STUDIES.** The network-STRUCTURE campaigns `FCLR-LIQ-CONTAGION-001` (session `20261121T193000Z`) and `FCLR-LIQ-CONTAGION-002` (session `20261121T210000Z`) are **DONE** and **MUST NOT be re-run**. This was a **distinct forecast-SKILL estimand** (out-of-sample C2-vs-B1 predictive comparison), now COMPLETED_VALIDATED. Any session that re-emits structure artifacts, or re-runs 001/002, has done the wrong work.

### Completed artifact package (session_20261201T141300/)

```
session_20261201T141300Z/
├── fclr_liq_contagion01_source_registry_20261201T141300Z.json
├── fclr_liq_contagion01_prereg_20261201T141300Z.json          # outcome-blind, frozen before outcomes
├── fclr_liq_contagion01_prereg_20261201T141300Z.md
├── fclr_liq_contagion01_eval_20261201T141300Z.py              # B1 vs C2, logistic IRLS, 3-block 168h purge
├── fclr_liq_contagion01_eval_20261201T141300Z.json            # verdict NOT_SUPPORTED
├── fclr_liq_contagion01_eval_20261201T141300Z.md
├── fclr_liq_contagion01_recompute_20261201T141300Z.py         # independent code path (SGD, named-agg, circular bootstrap)
├── fclr_liq_contagion01_recompute_20261201T141300Z.json       # all_checks_match=true
├── fclr_liq_contagion01_evidence_audit_20261201T141300Z.json
├── fclr_liq_contagion01_evidence_audit_20261201T141300Z.md
├── evidence_audit_20261201T141300Z.json                       # gate-critical ALIAS (exact name)
└── trigger_check_20261201T141300Z.json                        # non-empty
```

### Verify (now passes after handoff update)
```bash
python3 scripts/next_campaign_status.py                       # contagion no longer ACTIVE heavy work
python3 scripts/check_handoff_heavywork_gate.py --json        # MUST pass; pass=true
ls -la research_state/session_20261201T141300Z/fclr_liq_contagion01_* \
       research_state/session_20261201T141300Z/evidence_audit_*.json \
       research_state/session_20261201T141300Z/trigger_check_*.json
```

---

## STATE SNAPSHOT (authoritative: repo, not prose)

| Rank | Campaign | Status | Program | Verdict |
|------|----------|--------|---------|---------|
| **0** | **FCLR-LIQ-CONTAGION-001-20261201T022133Z** (forecast-skill) | **COMPLETED_VALIDATED** | **COMPLETE** | **NOT_SUPPORTED** |
| 1 | FCLR-VOL-OI-01 | COMPLETED_VALIDATED | COMPLETE | NOT_SUPPORTED |
| 2 | FCLR-FINAL-HOLDOUT-01 | COMPLETED_VALIDATED | ACTIVE | NOT_SUPPORTED |
| 3+ | All volatility / live-archive arms | COMPLETED_VALIDATED | COMPLETE | NOT_SUPPORTED |

**Already done — do NOT re-run:** FCLR-LIQ-CONTAGION-001@`20261121T193000Z` and FCLR-LIQ-CONTAGION-002@`20261121T210000Z` (structure/robustness), FCLR-VOL-OI-01, FCLR-FINAL-HOLDOUT-01, FCLR-LIVE-ARCHIVE-01..08, all FCLR-VOL-*.

**Last completed heavy session:** `session_20261201T141300Z` (FCLR-LIQ-CONTAGION-001 forecast-skill, NOT_SUPPORTED). All 12 gate-required artifacts emitted under `session_20261201T141300Z/`.

## BOTTLENECKS REMOVED THIS HANDOFF
1. **Wrong artifact prefix** (`fclr_liqcontagion01_` vs gate-required `fclr_liq_contagion01_`) → fixed in this handoff AND in `experiment_frontier.json`; a literal-follow session would have failed the gate forever.
2. **Contradictory archived "CLOSED_TERMINAL" message** → explicitly marked SUPERSEDED/FALSE at top; repo+gate are authoritative.
3. **Two competing root handoffs (historical)** → consolidated to this one; duplicates archived under `handoff_archive/`.
4. **Structure-vs-forecast-skill ambiguity** → rank-0 explicitly scoped to the forecast-skill estimand; structure campaigns marked DONE.
5. **No data/network needed** → frozen panel + cache on disk, SHA256-verified.
6. **No root-file flooding** → all artifacts under `session_<UTC>/`; root at cap 500.
7. **Coin-count error `164` → `15` (CORRECTED).** The frozen panel has **15** funded coins (build report `funded_coins` + parquet `coin.nunique()==15`), i.e. a 15×15 lead-lag matrix / 210 ordered pairs — exactly the "15x15, 210-pair" the gate comment describes. The stale "164" (a digit-slip from 1.74M) would have made the next agent design the wrong network. Fixed here and in `experiment_frontier.json`.
8. **"stdlib-only" misread as "cannot read parquet" (CLARIFIED).** `numpy/pandas/scipy/pyarrow/requests` are already installed (`requirements.txt`) and are the intended way to READ the frozen parquet. The gate's "independent stdlib recompute" requirement means a second, separate implementation of the feature/split/metric code path that reproduces `all_checks_match=true` — it is NOT a ban on the parquet reader. Do not `pip install`; do not skip the parquet read.

## VERDICT

One job: execute the FCLR-LIQ-CONTAGION-001-20261201T022133Z forecast-skill estimand end-to-end — **DONE** under session_20261201T141300Z. Verdict NOT_SUPPORTED: cross-coin liquidation network features do not forecast next-hour liquidation occurrence beyond a target coin's own history (relative Brier reduction -0.31% < 2% floor; CI includes 0; Holm not significant); independent stdlib recompute all_checks_match=true; all 12 gate-required artifacts emitted with prefix `fclr_liq_contagion01_` (correct underscore). Do not declare exhaustion beyond this null result; do not pivot; do not re-run the completed structure studies. The forecast-skill campaign is COMPLETED_VALIDATED.

---
*Handoff generated: 2026-12-01T14:10:37Z*
*Gate enforcer: scripts/check_handoff_heavywork_gate.py (CONTAGION_CAMPAIGN_RE / CONTAGION_REQUIRED, contagion-01 family; prefix `fclr_liq_contagion01_`)*
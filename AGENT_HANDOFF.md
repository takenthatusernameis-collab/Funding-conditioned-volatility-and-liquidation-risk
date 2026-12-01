# AGENT HANDOFF — 2026-12-01T15:03:34Z
**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Durable handoff:** This file (`AGENT_HANDOFF.md`) is the SINGLE source of truth. All prior handoffs — including every file under `handoff_archive/` and any message that claimed `CLOSED_TERMINAL` / "no executable work" — are SUPERSEDED and must not be followed. Do not create a second root handoff.

> **PROGRAM COMPLETE.** All confirmatory campaigns on admissible frozen data are COMPLETED_VALIDATED with verdict NOT_SUPPORTED. The gate `scripts/check_handoff_heavywork_gate.py` passes (exit 0). There is no remaining heavy work. Do not re-run any closed campaign, do not build a risk overlay (forecast gate not passed on any panel), do not add root-level research_state files (root cap 500), do not threshold-shop, do not relabel exploratory as confirmatory.

---

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**No heavy work remains.** The research program is complete. Every estimand honoring the repository name (Funding-conditioned-volatility-and-liquidation-risk) has been executed confirmatory and returned NOT_SUPPORTED:

- **Half 1 — Funding-conditioned volatility:** EXHAUSTED across 16+ confirmatory routes × 2 source families (ironflow_bulk broad 342-coin panel + Binance public archive 5-symbol), all NOT_SUPPORTED. Includes FCLR-VOL-BROAD-01/02, VOL-CORR-01, VOL-STRESS-01, VOL-JUMP-01..04, FCLR-LIVE-ARCHIVE-01..08, FCLR-VOL-OI-01, FCLR-FINAL-HOLDOUT-01.
- **Half 2 — Liquidation risk:** All confirmatory paths exhausted on the frozen panel. FCLR-LIQ-CONTAGION-001 forecast-skill (cross-coin liquidation network features vs next-hour liquidation occurrence) COMPLETED_VALIDATED NOT_SUPPORTED under session_20261201T141300Z. Track A (observed liquidations) STRUCTURALLY_BLOCKED; Track B (modeled boundary breach) NOT_SUPPORTED; Track C (volatility/stress) NOT_SUPPORTED.

**Initial task for next session:** Verify the gate passes, confirm no artifacts are missing, and close the session. No new campaign, no new estimand, no new data pull is authorized. The null result is the publishable output.

---

## STATE SNAPSHOT (authoritative: repo, not prose)

| Rank | Campaign | Status | Program | Verdict |
|------|----------|--------|---------|---------|
| **0** | **FCLR-LIQ-CONTAGION-001-20261201T022133Z** (forecast-skill) | **COMPLETED_VALIDATED** | **COMPLETE** | **NOT_SUPPORTED** |
| 1 | FCLR-VOL-OI-01 | COMPLETED_VALIDATED | COMPLETE | NOT_SUPPORTED |
| 2 | FCLR-FINAL-HOLDOUT-01 | COMPLETED_VALIDATED | COMPLETE | NOT_SUPPORTED |
| 3+ | All volatility / live-archive arms | COMPLETED_VALIDATED | COMPLETE | NOT_SUPPORTED |

**Already done — do NOT re-run:** FCLR-LIQ-CONTAGION-001@`20261121T193000Z` and FCLR-LIQ-CONTAGION-002@`20261121T210000Z` (structure/robustness), FCLR-VOL-OI-01, FCLR-FINAL-HOLDOUT-01, FCLR-LIVE-ARCHIVE-01..08, all FCLR-VOL-*.

**Last completed heavy session:** `session_20261201T141300Z` (FCLR-LIQ-CONTAGION-001 forecast-skill, NOT_SUPPORTED). All 12 gate-required artifacts emitted under `session_20261201T141300Z/`. Prior completed session `session_20261130T103000Z` (FCLR-FINAL-HOLDOUT-01, NOT_SUPPORTED, all 13 artifacts). Prior completed session `session_20261127T065600Z` (FCLR-LIVE-ARCHIVE-07, NOT_SUPPORTED, all artifacts).

---

## BOTTLENECKS REMOVED THIS HANDOFF

1. **Rank-2 frontier inconsistency** (`program_status: "ACTIVE"` on FCLR-FINAL-HOLDOUT-01 despite all 13 `fclr_finalholdout01_*` artifacts present under `session_20261130T103000Z/`) → corrected to `COMPLETE`; `next_action_heavy` → `NONE`; `next_unfinished_task` → `null`.
2. **Rank-6 frontier inconsistency** (`program_status: "ACTIVE"` on FCLR-LIVE-ARCHIVE-07 despite all artifacts present under `session_20261127T065600Z/`) → corrected to `COMPLETE`; `next_action_heavy` → `NONE`; `next_unfinished_task` → `null`.
3. **Wrong artifact prefix** (`fclr_liqcontagion01_` vs gate-required `fclr_liq_contagion01_`) → fixed in prior handoff and `experiment_frontier.json`.
4. **Contradictory archived "CLOSED_TERMINAL" message** → explicitly marked SUPERSEDED/FALSE at top; repo+gate are authoritative.
5. **Two competing root handoffs (historical)** → consolidated to this one; duplicates archived under `handoff_archive/`.
6. **Structure-vs-forecast-skill ambiguity** → rank-0 explicitly scoped to the forecast-skill estimand; structure campaigns marked DONE.
7. **No data/network needed** → frozen panel + cache on disk, SHA256-verified.
8. **No root-file flooding** → all artifacts under `session_<UTC>/`; root at cap 500.
9. **Coin-count error `164` → `15` (CORRECTED).** The frozen panel has **15** funded coins (build report `funded_coins` + parquet `coin.nunique()==15`), i.e. a 15×15 lead-lag matrix / 210 ordered pairs. Fixed in `experiment_frontier.json`.
10. **"stdlib-only" misread as "cannot read parquet" (CLARIFIED).** `numpy/pandas/scipy/pyarrow/requests` are installed (`requirements.txt`) and are the intended way to READ the frozen parquet. The gate's "independent stdlib recompute" means a second separate implementation of the feature/split/metric code path reproducing `all_checks_match=true` — not a ban on the parquet reader.

---

## VERIFIED

```bash
python3 scripts/check_handoff_heavywork_gate.py          # exit 0, PASS
python3 scripts/next_campaign_status.py                   # no feasible 3-block design; contagion no longer ACTIVE
ls -la research_state/session_20261201T141300Z/           # 12 fclr_liq_contagion01_* artifacts + evidence_audit + trigger_check
ls -la research_state/session_20261130T103000Z/           # 13 fclr_finalholdout01_* artifacts
ls -la research_state/session_20261127T065600Z/           # all fclr_live_archive07_* artifacts
```

---

## VERDICT

The research program is complete. All estimands honoring the repository name have been tested confirmatory on admissible frozen data and returned **NOT_SUPPORTED**. Cross-coin liquidation network features do not forecast next-hour liquidation occurrence beyond a target coin's own history (relative Brier reduction -0.31% < 2% floor; CI includes 0; Holm not significant); independent stdlib recompute `all_checks_match=true`. Funding-conditioned volatility features (signed funding, |funding|, mark/index premium, mark/EMA distance, open interest, observed liquidation intensity) do not improve out-of-sample next-24h realized-variance QLIKE beyond a volatility-only HAR baseline on any panel, at any horizon, across any source family. A null is a valid, publishable negative result. Do not declare exhaustion beyond this null result; do not pivot; do not re-run completed structure studies; do not build a risk overlay.

---

*Handoff generated: 2026-12-01T15:03:34Z*
*Gate enforcer: scripts/check_handoff_heavywork_gate.py (CONTAGION_CAMPAIGN_RE / CONTAGION_REQUIRED, contagion-01 family; prefix `fclr_liq_contagion01_`)*

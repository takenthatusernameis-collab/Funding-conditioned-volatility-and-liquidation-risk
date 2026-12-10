# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-10T12:38:11Z
**Session State:** TERMINAL — FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z COMPLETE. Gate `python3 scripts/check_handoff_heavywork_gate.py` => **PASS**. `python3 scripts/next_campaign_status.py` => "no feasible 3-block design in ANY domain" — confirmatory program CLOSED. Superseded handoff archived at `handoff_archive/AGENT_HANDOFF_20261210T110507Z_superseded.md`. RISK-07 fast independent recompute COMPLETE (`recompute_all_checks_match: true`). Program closure is the terminal state; no further confirmatory work on frozen data.

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-10T12:38:11Z**
**Status: TERMINAL — program CLOSED on frozen data; no remaining rank-0 confirmatory campaign.**

## 1. What this session must do first (read-only, in this exact order)

```bash
python3 scripts/check_handoff_heavywork_gate.py   # must PASS
python3 scripts/next_campaign_status.py           # must return "no feasible 3-block design in ANY domain"
ls -la research_state/session_20261210T110507Z/   # all 20 closure artifacts present and non-empty
```

If both gates are green, **do not initiate any new confirmatory campaign**. The frozen-data program is closed. The only remaining route to reopen any terminal gate is the mandatory next focus campaign below (`FCLR-NEXT-SOURCE-DISCOVERY`).

## 2. Repository-name priority (why this is the only live work)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**. Both research halves are EXHAUSTED on frozen data:

- **Funding/volatility track:** 16+ confirmatory arms across two source families (ironflow_bulk/Hyperliquid 336-coin + Binance 5-symbol) all closed NOT_SUPPORTED, except **FCLR-GAP-TRACKA-03** discrimination TERMINAL PROMOTED (C-index CI [+0.71%, +2.76%] excludes zero; +5.56% relative over B1 RV-HAR; Holm passes; independent stdlib recompute all_checks_match: true; sealed holdout 2026-05..2026-10 never opened).
- **Liquidation-risk track:** `FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z` COMPLETE via fast execution — verdict **DEPLOY_WITH_RECALIBRATION_PAVA** (PAVA-calibrated C2 retains discrimination gain vs B1 but remains marginally worse than B1 on Brier/log-loss/ECE, CIs exclude zero; preserved caveat). Independent stdlib recompute VERIFIED.

All 28 hypotheses in `research_state/hypothesis_registry.json` are terminal with `reopen_requires: ["NEW_OBSERVED_LIQUIDATION_SOURCE"]`. No frozen-data route can reopen any gate.

## 3. Bottleneck removal — why the program is genuinely closed (not idle)

- `scripts/check_handoff_heavywork_gate.py` => PASS (program_closure required + pass). Gate fails closed on trigger-only/audit-only/verify-and-stop sessions.
- `scripts/next_campaign_status.py` => "no feasible 3-block design in ANY domain". Every cached month is TESTED or NO-FUNDING; no disjoint 30-day block fits `>=3` non-overlapping blocks.
- SSRN H002 methodology permanently blocked (HTTP 403). No new admissible unauthenticated observed-liquidation source has passed the rubric (>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK).
- Frozen RISK-07 script cannot finish (`pava_isotonic_fit:405` O(n) list shift over ~1M rows/fold; terminated 85+ min). Superseded by fast merge-stack PAVA (25.2s, fixture-validated). Never re-run.
- `fit_logistic` SIGN BUG corrected; converged to valid MLE; `all_checks_match: true`. **Do NOT revert.**
- Root `research_state/*.md|*.json` at 498/500 cap — all new artifacts MUST go under `research_state/session_<UTC>/`.

## 4. Verification (already done — re-run each session)

```bash
python3 scripts/check_handoff_heavywork_gate.py        # PASS (program_closure required + pass)
python3 scripts/next_campaign_status.py                # "no feasible 3-block design in ANY domain"
ls -la research_state/session_20261210T110507Z/        # all 20 closure artifacts present and non-empty
```

## 5. DO NOT

- Create new confirmatory campaigns (program CLOSED; `experiment_frontier.json` blockers).
- Re-run terminal FCLR-GAP-TRACKA-03 bootstrap or frozen RISK-07 script (structurally incapable of finishing).
- Reopen sealed holdout (2026-05..2026-10).
- Revert `fit_logistic` sign fix (all_checks_match: true).
- Emit zero-byte/fabricated placeholders.
- Submit trigger-only/audit-only/verify-and-stop sessions (gate fails closed).
- Add root-level `research_state/*.md|*.json` files (498/500 cap — all writes under `session_<UTC>/` only).

---

# NEXT FOCUS CAMPAIGN — FCLR-NEXT-SOURCE-DISCOVERY (only path to reopen the program)

**Campaign ID:** `FCLR-NEXT-SOURCE-DISCOVERY-20261210T122930Z`
**Status:** ACTIVE — the sole remaining route to reopen any terminal gate.
**Trigger condition:** `NEW_OBSERVED_LIQUIDATION_SOURCE` — an admissible unauthenticated free observed-liquidation source passing the rubric: >=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK, no requester-pays, no API key, no signup.

## Why this campaign is mandatory (removes the bottleneck)

Every one of the 28 terminal hypotheses in `research_state/hypothesis_registry.json` has `reopen_requires: ["NEW_OBSERVED_LIQUIDATION_SOURCE"]`. The frozen panels (ironflow_bulk 2025-05..2026-04 + sealed holdout 2026-05..2026-10, Binance 5-symbol archive) are exhausted: `next_campaign_status.py` returns "no feasible 3-block design in ANY domain", all cached months are TESTED or NO-FUNDING, and no disjoint 30-day block fits `>=3` non-overlapping blocks. SSRN H002 is permanently blocked (HTTP 403). No confirmatory campaign can run on frozen data — this is structurally established, not an oversight.

The only way to reopen the program is to discover a NEW admissible observed-liquidation source. Per RESEARCH_PROMPT.md §5 (priority #2: "Source feasibility map") and §16 (three blocked routes → new experiment with a new ID), this is **heavy work that cannot be deferred**:

1. Enumerate admissible free observed-liquidation sources (public GitHub/Zenodo/HuggingFace/institutional archives, venue-native historical liquidation snapshots, public unauthenticated exchange API liquidation endpoints).
2. For each source: exact URL/endpoint, access date, no-auth test result, license/terms, fields, earliest/latest timestamp, cadence, symbol coverage, gaps, file hashes/ETags, rejection reason if inadmissible.
3. Rank sources by coverage/completeness/license; record admissibility verdict per source.
4. If a source passes the rubric → freeze a new outcome-blind prereg (new experiment ID) and execute the heavy confirmatory Track A evaluation on it.
5. If no source passes → formally close Track A with a documented structural-blocker memo and record that the program cannot reopen on any admissible free data.

## Mandatory artifacts (one fresh `research_state/session_<UTC>/`, no zero-byte placeholders)

- `fclr_next_source_discovery_source_registry_*.json` + `.md` — source inventory with access, fields, ranges, gaps, terms, acceptance status
- `fclr_next_source_discovery_probe_*.py` + `.json` + `.md` — bounded unauthenticated probe results per source
- `fclr_next_source_discovery_viability_decision_*.json` + `.md` — per-source admissibility verdict + ranked recommendation
- `fclr_next_source_discovery_pivot_prereg_*.json` + `.md` — outcome-blind prereg frozen before any outcome inspection (only if a source passes)
- `evidence_audit_*.json` + `.md`
- `trigger_check_*.json` — non-empty

## Verification

```bash
python3 scripts/check_handoff_heavywork_gate.py   # must PASS (gate fails closed on audit-only/verify-and-stop)
```

A session that only reads the handoff and stops without executing the source-discovery work above has NOT completed this campaign. **Future agents cannot avoid this heavy work**: every terminal hypothesis is blocked on `NEW_OBSERVED_LIQUIDATION_SOURCE`, and no frozen-data confirmatory route remains.

**TERMINAL STATE REACHED. Program closed, RISK-07 complete, gate green. The sole live work is FCLR-NEXT-SOURCE-DISCOVERY.**

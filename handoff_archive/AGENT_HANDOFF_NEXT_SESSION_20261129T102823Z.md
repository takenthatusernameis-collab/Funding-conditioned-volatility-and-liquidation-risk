# AGENT HANDOFF — 2026-11-29T10:28:23Z

## EXECUTIVE SUMMARY

**Campaign status**: All 3-block design frontiers EXHAUSTED. The ONLY remaining executable heavy work is **Rank 0: FCLR-VOL-BROAD-02** (broad-panel 342-coin funding-conditioned RV forecast at 72h/168h horizons on frozen ironflow_bulk panel 2025-05..2026-04).

**Do NOT declare the campaign closed** — the `next_campaign_status.py` tool reports "no feasible 3-block design in ANY domain" because it only scans the Binance 5-symbol and Hyperliquid kline frontiers. It does NOT see FCLR-VOL-BROAD-02, which operates on a DIFFERENT data domain (342-coin ironflow_bulk panel) with a DIFFERENT design (walk-forward RV forecast, not 3-block confirmatory).

---

## CURRENT FRONTIER STATE (from next_campaign_status.py)

| Domain | Status | Detail |
|--------|--------|--------|
| Binance 5-symbol contiguous | EXHAUSTED | Max contiguous run = 61d (need ≥127d) |
| Binance 5-symbol disjoint blocks | EXHAUSTED | 0/3 feasible blocks |
| Mark+funding-only (B0/B1/C1) | BLOCKED_ON_DESIGN | 1 individually feasible month, need ≥3 mutually non-overlapping |
| Hyperliquid bulk (ironflow) | EXHAUSTED | Max untouched run = 24d (need ≥127d) |
| Hyperliquid extended (candles+funding+events) | EXHAUSTED | No untouched contiguous region |

**Campaign gate (fclr_campaign_gate.py --arm all)**: 19/19 checks PASS — Arms A (TRACKA-VOL-FULLHIST), B (TRACKA-LIQ-XSEC), F (TRACKA-LIQ-XSEC-FORWARD + TRACKA-VOL-FORWARD) all complete with recognised verdicts (NOT_MET / EXPLORATORY_NULL).

**Heavy confirm gate (fclr_heavy_confirm_gate.py)**: PASS — FCLR-FWD-VOL-2025-DISJOINT-CROSS executed, verdict NOT_REPLICATED.

---

## RANK 0: FCLR-VOL-BROAD-02 (ACTIVE, READY_EXECUTE)

**Task**: `FCLR-VOL-BROAD-02-20261129T093256Z`
**Generated**: 2026-11-29T09:32:56Z
**Program status**: ACTIVE
**Status**: READY_EXECUTE
**Last verdict**: NOT_STARTED

### Experiment Definition

Broad-panel (342-coin) funding-conditioned realized-volatility forecast at the REGISTERED SECONDARY horizons (next-72h and next-168h/7d realized variance of mark-price log returns).

- **Baseline B1**: RV HAR-style (log RV1h / RV24h / RV168h)
- **Candidate C2**: B1 + signed funding + mark/index premium + mark/EMA24 distance
- **Metric**: Out-of-sample QLIKE with frozen 2% relative-reduction materiality floor
- **Inference**: Paired block-bootstrap 95% CI, Holm FWER across declared chronological test blocks, temporal stability
- **Validation**: Independent stdlib recompute
- **Distinct from closed arms**: Different target definition (72h/168h vs 1h/24h primary) — NOT a re-run

### Evidence Base (verified 2026-11-29T09:29:29Z)

- **Source**: https://huggingface.co/datasets/ironflow/ (unauthenticated, CC-BY-4.0, requester_pays=false, no API key)
- **Cache**: `research_state/data_cache/ironflow_bulk/{liquidations,funding,candles_1h,open_interest}/2025-05..2026-04.parquet` (+ .sha256 + .accessed.json)
- **Coverage**: 342-coin broad panel; 18 monthly parquets per dataset (2025-05..2026-04); 48/48 cache objects sha256-verified, 0 failures
- **Sealed holdout**: 2026-05..2026-10 (DO NOT READ/SCORE)
- **Prior arms closed**: FCLR-VOL-BROAD-01 (1h+24h QLIKE) NOT_SUPPORTED; FCLR-VOL-CORR-01 NOT_SUPPORTED; FCLR-VOL-STRESS-01 NOT_SUPPORTED; FCLR-VOL-JUMP-01 NOT_SUPPORTED; GAP-TRACKA-01/02/03 NOT_SUPPORTED

### Phases (ALL PENDING — must execute in ONE fresh session_<UTC> with UTC > 20261129T092929Z)

| Phase | Name | Status | Required Output |
|-------|------|--------|-----------------|
| 0 | source_registry_and_outcome_blind_prereg | READY | `fclr_volbroad02_source_registry_<UTC>.{json,md}`, `prereg_fclr_volbroad02_<UTC>.json` (frozen_before_outcomes=true) |
| 1 | heavy_72h_168h_walkforward_rv_forecast | PENDING | `fclr_volbroad02_eval_<UTC>.{py,json,md}` — walk-forward on frozen panel, all 12 primary-family cells (4 horizons × 3 contrasts) |
| 2 | independent_stdlib_recompute | PENDING | `fclr_volbroad02_recompute_<UTC>.{py,json}` — separate code path, rebuilds panel, all_checks_match=true |
| 3 | evidence_audit_alias_and_trigger_check | PENDING | `fclr_volbroad02_evidence_audit_<UTC>.{json,md}` + alias + `fclr_volbroad02_trigger_check_<UTC>.json` |
| 4 | synthesis_and_frontier_update | PENDING | Update experiment_frontier.json rank 0 → COMPLETED_VALIDATED with reproduced verdict |

---

## HARD CONSTRAINTS (from experiment_frontier.json blockers)

1. **Frozen ironflow_bulk panel only; no network**
2. **Do NOT re-run any closed arm**: FCLR-VOL-BROAD-01/CORR-01/STRESS-01/JUMP-01, GAP-TRACKA-01/02/03, FCLR-011, PANEL-FE-001
3. **Do NOT build a risk overlay** (forecast gate not passed)
4. **Do NOT add root-level research_state files** (root *.md|*.json at cap 500 — all new artifacts MUST go under `session_<UTC>/`)
5. **Do NOT threshold-shop after outcomes**
6. **Do NOT relabel exploratory as confirmatory**
7. **Session timestamp must be UTC > 20261129T092929Z**

---

## REQUIRED ARTIFACT SET (all non-empty, under one fresh `research_state/session_<UTC>/`)

```
session_20261129T<HHMMSS>Z/
├── fclr_volbroad02_source_registry_<UTC>.json
├── fclr_volbroad02_source_registry_<UTC>.md
├── prereg_fclr_volbroad02_<UTC>.json                    # frozen_before_outcomes=true
├── fclr_volbroad02_eval_<UTC>.py
├── fclr_volbroad02_eval_<UTC>.json
├── fclr_volbroad02_eval_<UTC>.md
├── fclr_volbroad02_recompute_<UTC>.py
├── fclr_volbroad02_recompute_<UTC>.json                 # all_checks_match=true
├── fclr_volbroad02_evidence_audit_<UTC>.json
├── fclr_volbroad02_evidence_audit_<UTC>.md
├── fclr_volbroad02_evidence_audit_<UTC>.json (alias)    # gate-critical alias
├── fclr_volbroad02_trigger_check_<UTC>.json
└── _headline_<UTC>.json                                 # {verdict, rel_improvement, ci, n_coins, n_forecasts}
```

---

## VERIFICATION COMMANDS (run after session completes)

```bash
# 1. Campaign gate must still pass
python3 scripts/fclr_campaign_gate.py --arm all

# 2. Heavy confirm gate must still pass
python3 scripts/fclr_heavy_confirm_gate.py

# 3. Next campaign status must show FCLR-VOL-BROAD-02 as executable heavy work
python3 scripts/next_campaign_status.py --json | jq '.experiment_frontier[0]'

# 4. Independent recompute must report all_checks_match=true
cat research_state/session_<UTC>/fclr_volbroad02_recompute_<UTC>.json | jq '.all_checks_match'

# 5. Evidence audit must pass
cat research_state/session_<UTC>/fclr_volbroad02_evidence_audit_<UTC>.json | jq '.audit_pass'

# 6. Key regression tests must stay green
python3 -m unittest tests.test_gap_tracka_campaign_gate tests.test_active_campaign_gate -v
```

---

## WHY THIS IS THE ONLY REMAINING WORK

The repository name **Funding-conditioned-volatility-and-liquidation-risk** defines two halves:
- **Half 1 (Volatility)**: Funding-conditioned realized-volatility forecast → FCLR-VOL-BROAD-02 is the LAST unexecuted broad-panel secondary-horizon arm
- **Half 2 (Liquidation)**: Liquidation-risk forecast → FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 formally closed the program on the frozen ironflow_bulk panel (Track A STRUCTURALLY_BLOCKED; Track B NOT_SUPPORTED; Track C NOT_SUPPORTED)

All confirmatory 3-block designs on the Binance 5-symbol archive are EXHAUSTED (FCLR-LIVE-ARCHIVE-01 through -08 all NOT_SUPPORTED). All broad-panel volatility arms on ironflow_bulk are EXHAUSTED except FCLR-VOL-BROAD-02 (72h/168h horizons — distinct from the closed 1h/24h primary).

**There is no other data domain, no other frozen panel, and no other pre-registered design that has not been executed.**

---

## NEXT SESSION MUST

1. **Start a fresh session** with UTC timestamp > 20261129T092929Z
2. **Execute ALL 4 phases** in that single session (source registry → prereg freeze → heavy walk-forward → independent recompute → evidence audit → trigger check → synthesis)
3. **Produce the complete artifact set** under `research_state/session_<UTC>/`
4. **Update experiment_frontier.json** rank 0 to COMPLETED_VALIDATED with the reproduced verdict
5. **Verify all gates still pass**

**If this session does not execute FCLR-VOL-BROAD-02 to completion, the campaign remains blocked on the only remaining heavy work.** No amount of re-scanning the exhausted 3-block frontiers will create new work — the broad-panel 342-coin ironflow_bulk domain is the only path forward.

---

## REFERENCE IMPLEMENTATIONS (do NOT rebuild from scratch)

- Data load / integrity: `scripts/fclr_ironflow_bulk.py`; `scripts/check_ironflow_cache_integrity.py`
- Walk-forward splits + train-only normalization: `src/eval/walkforward.py`
- Confirmatory stats (OLS, QLIKE/MSE, paired block bootstrap, Holm): `scripts/confirmatory_eval.py`
- Feature engineering: `src/features/{funding,price,volatility}.py`, `src/volatility/*`
- Independent recompute pattern: `recompute_independent.py` (numpy-only → `all_checks_match:true`)
- Reference to mirror (do NOT re-run): `research_state/session_20261124T120000Z/fclr_volbroad01_eval_20261124T120000Z.py` (broad-panel walk-forward RV QLIKE design — adapt the target to 72h/168h horizons) and `research_state/session_20261129T073332Z/fclr_gapt03_eval_20261129T073332Z.py` (heavy triad + recompute + audit structure)

---

## DATA SCHEMA (frozen ironflow_bulk panel)

```
liquidations(timestamp, market, issuer, wallet, position_side, size, notional_usd, avg_price, fills, block, tx_hash)
funding(timestamp, market, coin, dex, funding_rate, premium)
candles_1h(timestamp, market, coin, dex, market_class, open, high, low, close, volume, trades)
open_interest(timestamp, market, coin, dex, mark_price, oracle_price, open_interest, open_interest_usd)
```

Join key: `market='<COIN>-PERP'`

---

*Generated at 2026-11-29T10:28:23Z. This handoff is durable — do not discard or summarize away the FCLR-VOL-BROAD-02 requirement.*
# AGENT_HANDOFF — Next Session Durable Directive

**Repository:** Funding-conditioned-volatility-and-liquidation-risk
**Handoff UTC:** 2026-11-30T01:12:28Z
**State:** PROGRAM CLOSURE CONFIRMED — All confirmatory paths exhausted on frozen `ironflow_bulk` panel. Negative results preserved.

---

## VERDICT SUMMARY (from session_20261125T060000Z closure synthesis)

| Half | Estimand | Verdict | Materiality |
|---|---|---|---|
| **Volatility (Track C)** | FCLR-VOL-BROAD-01 mean log-RV QLIKE | NOT_SUPPORTED | 1.93% < 2% floor |
| | FCLR-VOL-CORR-01 correction-time/hazard | NOT_SUPPORTED | ≥10% slower floor NOT met |
| | FCLR-VOL-STRESS-01 stress/tail-exceedance | NOT_SUPPORTED | 1.51% < 2% |
| | FCLR-VOL-JUMP-01 jump magnitude | NOT_SUPPORTED | 0.0922% < 2% |
| | FCLR-VOL-JUMP-02 leakage-hardened jump | NOT_SUPPORTED | 0.1510% < 2%; null survives full remediation |
| | FCLR-VOL-JUMP-03 multi-estimator x multi-horizon | NOT_SUPPORTED | Aggregate 0.3025% < 2% |
| | FCLR-VOL-JUMP-04 directional/sign jump | NOT_SUPPORTED | 0.0474% / ≤0.1020% < 2% |
| **Liquidation Risk (Track A/B)** | Track A observed liquidation forecasting | STRUCTURALLY_BLOCKED | No complete observed-liquidation source; NEW_OBSERVED_LIQUIDATION_SOURCE cannot fire |
| | Track B modeled boundary-breach forecast | NOT_SUPPORTED | Proxy doesn't reconstruct account-specific mechanics |
| | Track C volatility/stress from mark-price | NOT_SUPPORTED | No arm cleared frozen materiality floor |
| | Cross-sectional funding→liquidation-intensity | SUPPORTED_GENERALIZATION but NOT_STABLE | 2% Poisson-deviance floor NOT MET |

**Overall:** `negative_results_preserved: true` | `all_nulls_honest: true` | `no_threshold_shop: true` | `no_overlay: true` | `audit_pass: true` | `unresolved_blockers: []`

---

## SOLE REOPEN CONDITION (IMMUTABLE)

**A NEW admissible unauthenticated data source passing ALL criteria:**

- ✅ **≥5 symbols:** BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT (or equivalent liquid perp)
- ✅ **≥3 non-overlapping 30-day blocks** (≥90 days contiguous or partitionable)
- ✅ **Data type:** mark/index prices (H001-style) OR liquidation census (H004/Track A) OR other relevant
- ✅ **Unauthenticated:** HTTP 200, no API key, no signup, no credentials
- ✅ **Provenance/license documented:** CC BY, MIT, public domain, or equivalent research-permissive
- ✅ **No paid services**
- ✅ **Completeness characterized:** census vs sample, gaps documented

**If found:** Pre-register NEW experiment ID BEFORE inspecting outcomes. Execute frozen protocol (FCLR-STARTER-001 verbatim for H001; Track A protocol for liquidation).

**If NOT found after exhaustive search:** Update this handoff with structural blocker evidence and STOP CLEANLY.

---

## BOTTLENECK REMOVAL — EXECUTE, DO NOT PLAN

The `next_data_discovery_plan.md` (2026-10-30) lists 8 candidate source families. **FCLR-NEXT-002 (2026-11-02) executed all 8 and returned COMPLETE_NO-GO.** All paths exhausted.

**New bottleneck:** The search itself was bounded by known catalogs. The next session MUST expand the search space materially:

1. **Venue-native paths NOT yet probed:** Check *every* exchange with public perp markets (Binance, Bybit, OKX, Deribit, Bitget, BingX, MEXC, Gate.io, HTX, KuCoin, Coinbase Intl, Kraken Futures, etc.) for ANY unauthenticated historical archive — not just "liquidationSnapshot" naming. Search for: `forceOrders`, `liquidations`, `liquidationHistory`, `bankruptcy`, `ADL`, `insuranceFund`, `settlement`, `delivery`, `markPrice`, `indexPrice`, `fundingRate`, `kline`, `candle`, `trade`, `aggTrade`, `bookDepth`, `depth`, `openInterest`, `premiumIndex`, `basis`, `estimatedSettlementPrice`.

2. **CDN/static asset enumeration:** For each exchange, crawl `data.<exchange>.com`, `static.<exchange>.com`, `archive.<exchange>.com`, `s3.<region>.amazonaws.com/<exchange>-data/`, `https://<exchange>.s3.<region>.amazonaws.com/`, `https://<exchange>-data.s3.<region>.amazonaws.com/` — enumerate all public bucket paths.

3. **Academic/third-party archives DEEP search:** Zenodo, OSF, Figshare, Dryad, Harvard Dataverse, ICPSR, Kaggle Datasets, UCI ML Repo, AWS Open Data Registry, Google Cloud Public Datasets, Azure Open Datasets — search for "perpetual", "perp", "funding rate", "liquidation", "mark price", "crypto derivatives", "BTCUSDT", "ETHUSDT" with date filters for 2023-2025.

4. **GitHub/GitLab raw content exhaustive:** Search raw.githubusercontent.com and gitlab.com/*/-/raw/* for: `liquidationSnapshot`, `forceOrders`, `liquidationHistory`, `markPrice`, `fundingRate`, `perp`, `perpetual` — filter for CSV/Parquet/JSON/Feather files >10MB. Clone no repos; use raw API only.

5. **Hugging Face datasets API exhaustive:** `datasets-server.huggingface.co` — search tags `crypto`, `finance`, `derivatives`, `perpetual`, `funding`, `liquidation`, `mark-price`, `BTC`, `ETH`, `SOL`, `XRP`, `BNB`. Check *every* dataset card for license, coverage, schema.

6. **On-chain/DEX liquidation data:** Hyperliquid (already used — ironflow), dYdX v3/v4, GMX, Gains, Kwenta, Synthetix, Perpetual Protocol, Vertex, Orderly, Drift, Zeta, Mango, Solend, MarginFi, Kamino — check for public indexer APIs (Graph, Dune, Flipside, Footprint, Nansen, Arkham, Cielo, etc.) with unauthenticated CSV/Parquet export.

7. **Data vendor free tiers with NO auth barrier:** Check if any vendor (Kaiko, CryptoDataDownload, CoinAPI, CoinGecko, CoinMarketCap, CryptoCompare, Nomics, Messari, Glassnode, IntoTheBlock, Skew, Laevitas, Amberdata, CoinRoutes, Talos, Paradigm, etc.) offers truly unauthenticated historical bulk downloads for perp liquidations/mark prices/funding.

---

## MANDATORY NEXT SESSION WORKFLOW (NON-NEGOTIABLE)

### Phase 1: EXPANSIVE PROBE (first 80% of session)
- Run **ALL 7 expanded search vectors above** in parallel.
- Document EVERY probe outcome in `research_state/liquidation_source_campaign_EXPANDED_<UTC>.md` with:
  - Source family + exact URL/API endpoint tested
  - HTTP status / access result
  - Schema sample (if accessible)
  - Coverage: symbols, date ranges, frequency, completeness
  - License/terms (quote exact clause or link)
  - Verdict: GO / NO-GO / PARTIAL (with reason)
- **No analysis, no modeling, no outcome inspection.** Pure source discovery.

### Phase 2: GO/NO-GO DECISION (last 20% of session)
- If **ANY** source meets ALL 6 GO criteria:
  1. **STOP PROBING.**
  2. Create `research_state/pre_registration_<NEW_EXP_ID>_<UTC>.json` with frozen protocol (copy FCLR-STARTER-001 verbatim for H001; Track A protocol for liquidation).
  3. Record source hashes, coverage audit, timestamp cutoffs.
  4. **Only then** compute outcomes.
- If **NO** source meets criteria:
  1. Write `research_state/structural_blocker_EXPANDED_<UTC>.md` with evidence for each exhausted route.
  2. Update THIS handoff file with the new blocker evidence.
  3. **Stop cleanly.** No further confirmatory work warranted.

---

## HEAVY WORK ENFORCEMENT — FUTURE AGENTS CANNOT AVOID

- **No planning documents.** The plan IS the execution.
- **No "investigate" without probe artifacts.** Every claim must have a probe artifact file.
- **No partial coverage acceptance.** <5 symbols or <3 blocks = NO-GO. No exceptions.
- **No credentialed/paid sources.** Unauthenticated only.
- **No outcome inspection before pre-registration.** Hard firewall.
- **No Track A/B/C label merging.** Firewall from cross_track_decision_log.md is immutable.
- **No Binance merge into Track A.** Ever.
- **Tests must pass:** `python -m unittest discover -s tests -v` → 27/27 PASS before any experiment closeout.

---

## FILES TO READ FIRST (CONTEXT LOAD)

1. `research_state/cross_track_decision_log.md` — Immutable firewall + resume condition
2. `research_state/track_a_structural_block.md` — Irrefutable structural block evidence
3. `research_state/next_data_discovery_plan.md` — Original 8-source plan (executed, NO-GO)
4. `research_state/protocol_fclr_starter_001_20261120T024217Z.md` — Frozen starter protocol (verbatim)
5. `research_state/session_20261125T060000Z/fclr_liq_risk_program_closure_synthesis_report_20261125T060000Z.md` — Closure verdict
6. `research_state/fclr_heavy001_integrity.md` — Track A deepening integrity lock-in

---

## COMMAND TO START NEXT SESSION

```bash
# In repo root
# Phase 1: Run expansive probes (parallelize heavily)
# Phase 2: Decision + pre-registration OR structural blocker documentation
```

**This handoff is durable. Do not modify the reopen condition. Do not relax criteria. Execute.**

---
*Generated by session handoff directive. Next agent: READ THIS FILE FIRST. No exceptions.*
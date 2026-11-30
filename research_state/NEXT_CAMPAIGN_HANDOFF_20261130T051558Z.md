# NEXT CAMPAIGN HANDOFF — FCLR-NEWSOURCE-001
**session_id:** session_20261130T051558Z
**session_utc:** 2026-11-30T05:15:58Z
**campaign_id:** FCLR-NEWSOURCE-001-20261130T051558Z
**predecessor_campaign:** FCLR-LIQ-RISK-PROGRAM-CLOSURE-02-20261125T054500Z
**status:** MANDATORY_START — NO OPTIONAL DEFERRAL

---

## CONTEXT: PROGRAM CLOSURE CONFIRMED

The FCLR-LIQ-RISK program is **formally closed** on the frozen `ironflow_bulk` panel. All confirmatory paths exhausted:

| Domain | Estimands Tested | Verdict | Materiality vs 2% Floor |
|--------|------------------|---------|-------------------------|
| **Half 1: Volatility** | 7 (BROAD, CORR, STRESS, JUMP-01/02/03/04) | ALL NOT_SUPPORTED | 0.047%–1.93% |
| **Half 2: Liquidation Risk** | Track A/B/C + cross-sectional | STRUCTURALLY_BLOCKED / NOT_SUPPORTED / NOT_STABLE | N/A / <2% / fails stability |

**Frontier Exhaustion Audit (session_20261125T060000Z):**
`no_feasible_confirmatory_design_remains: true`
**Reopen condition:** `NEW_OBSERVED_LIQUIDATION_SOURCE` — **cannot fire on frozen data**

**Negative results preserved honestly:** `preserved_honestly: true` | `no_fabricated_pass: true` | `audit_pass: true`

---

## BOTTLENECK IDENTIFIED — THE ONLY PATH FORWARD

**The `ironflow_bulk` panel is exhausted.** No re-analysis, no new model, no feature engineering, no robustness check on this data can reopen the program. The audit is explicit: a **new observed-liquidation source** is required.

**Current data gaps:**
- `ironflow` liquidations = capped-sample feed (not census); absence ≠ zero liquidations
- No complete observed-liquidation source exists in frozen artifacts
- Modeled breach labels (Track B) do not reconstruct account-level mechanics
- Volatility proxies (Track C) cannot substitute for actual liquidation outcomes

---

## MANDATORY NEXT CAMPAIGN: FCLR-NEWSOURCE-001

### Objective
**Acquire, validate, and freeze a NEW complete observed-liquidation data source** that enables confirmatory liquidation-risk forecasting — then execute a fresh preregistered confirmatory program on it.

### Non-Negotiable Requirements (Hard Gates)

| Gate | Requirement | Verification |
|------|-------------|--------------|
| **G1: Source Completeness** | Census-level liquidation records (not capped-sample); per-account, per-contract, per-timestamp | Audit: zero "absence = zero" assumption; coverage report vs exchange API specs |
| **G2: Temporal Alignment** | Liquidation timestamps aligned to mark-price/index-price candles at ≤1min precision | Audit: join fidelity test on overlapping period |
| **G3: Universe Breadth** | ≥200 linear perpetual contracts; ≥12 months history; delisted contracts included | Audit: universe manifest with first/last listing, migrations, gaps |
| **G4: Feature Parity** | Must support all FCLR-STARTER-001 predictors (RV1h/24h/168h, signed funding, funding percentile, premium, EMA distance) | Audit: feature build succeeds on ≥95% of panel rows |
| **G5: Protocol Freeze** | New `research_protocol.md` preregistered BEFORE any outcome computation | Audit: protocol hash + timestamp recorded before holdout opening |
| **G6: Materiality Floor** | 2% relative improvement floor (QLIKE for vol, Poisson-deviance/Brier for liquidation) frozen in advance | Audit: floor value in protocol, not adjusted post-hoc |

### Prohibited Shortcuts (Enforced by Audit)
- ❌ Re-using `ironflow_bulk` with "new features" or "better models"
- ❌ Subsetting to "high-liquidity" coins to chase significance
- ❌ Relaxing materiality floor after seeing results
- ❌ Promoting secondary horizons/contrasts to primary
- ❌ Any computation before protocol freeze + source hash recording

---

## WORK PLAN — HEAVY LIFT REQUIRED (NO LIGHTWEIGHT ALTERNATIVES)

### Phase 1: Source Acquisition (Weeks 1–4) — **BLOCKING**
1. **Identify candidate sources** — Exchange APIs (Binance, Bybit, OKX, Deribit liquidation websockets/REST), third-party vendors (Kaiko, Amberdata, CoinAPI), on-chain liquidation events (if perp DEX)
2. **Negotiate/license access** — Historical bulk download + ongoing stream; legal review for research use
3. **Ingest & normalize** — Parse into canonical schema: `{exchange, contract, timestamp, liquidation_price, liquidation_qty, side, mark_price, index_price, funding_rate, open_interest}`
4. **Completeness audit** — Compare against exchange-published aggregate liquidation volumes; flag gaps >1%

### Phase 2: Panel Construction & Validation (Weeks 5–8)
1. **Merge with mark-price/funding/OI history** — Align to hourly UTC bars; tolerance ≤1min
2. **Build expanding universe** — Auto-discover from instrument metadata; track delistings/migrations
3. **Feature engineering (FCLR-STARTER-001 compliant)** — All 6 predictor groups, training-only standardization
4. **Coverage audit** — Per-coin, per-month missingness report; ≥95% feature coverage required

### Phase 3: Protocol Freeze & Preregistration (Week 9)
1. **Write `research_protocol.md`** — Extend FCLR-STARTER-001 with liquidation-specific outcomes:
   - Primary: Next-24h liquidation intensity (count/volume) forecast vs baseline
   - Secondary: Liquidation cascade probability, tail-liquidation exceedance
2. **Freeze splits** — 60/20/20 chronological, 7-day purge/embargo at boundaries
3. **Register multiplicity family** — All horizons × models × feature sets
4. **Hash & timestamp** — Protocol + source data hashes recorded immutably

### Phase 4: Confirmatory Evaluation (Weeks 10–14)
1. **Walk-forward evaluation** — Identical forecast origins across models
2. **Cluster bootstrap (2000+ reps)** — Joint resampling across instruments/time blocks
3. **Driscoll-Kraay + Holm** — Dependence-aware inference + familywise error control
4. **Materiality gate** — 2% floor must be cleared on final holdout; no exceptions

### Phase 5: Negative-Results Preservation (Week 15)
- If null: Preserve honestly per Section 19; no threshold shopping
- If supported: Replicate on independent holdout before any claim

---

## SUCCESS CRITERIA FOR CAMPAIGN COMPLETION

| Criterion | Threshold | Evidence Artifact |
|-----------|-----------|-------------------|
| New source acquired & licensed | Legal + technical access confirmed | `source_access_manifest_<timestamp>.json` |
| Census completeness verified | Gap ≤1% vs exchange aggregates | `completeness_audit_<timestamp>.md` |
| Panel built & validated | ≥200 contracts, ≥12mo, ≥95% feature coverage | `panel_manifest_<timestamp>.json` |
| Protocol frozen pre-computation | Hash + timestamp before holdout open | `research_protocol_<timestamp>.md` |
| Confirmatory evaluation complete | All familywise tests executed | `eval_summary_<timestamp>.md` |
| Materiality floor respected | 2% floor met or honest null preserved | `final_verdict_<timestamp>.md` |

---

## ESCALATION TRIGGERS (Auto-Block Next Session If Missing)

If the next session starts without **Phase 1 complete (G1–G3 verified)**, the session is **BLOCKED** with reason:
`PRECONDITION_FAILED: New observed-liquidation source not acquired. Cannot proceed per FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 frontier exhaustion audit.`

No exceptions. No "preliminary analysis on old data." No "quick robustness check." The frontier is closed.

---

## HANDOFF TO NEXT AGENT

**You are the owner of FCLR-NEWSOURCE-001.** Your first action must be Phase 1 source acquisition. Do not read outcome files. Do not run models on `ironflow_bulk`. Do not propose "alternative approaches" on exhausted data.

**Start command:** Begin Phase 1 source identification. Document every candidate source, access method, completeness test, and licensing status in `research_state/session_<UTC>/source_acquisition_log_<timestamp>.md`.

**First deliverable (due Week 1):** `source_candidate_registry_<timestamp>.json` with fields:
```json
{
  "source_id": "string",
  "exchange": "string",
  "access_type": "websocket|rest|bulk_download|vendor",
  "historical_depth_months": "int",
  "contract_count": "int",
  "liquidation_fields": ["price", "qty", "side", "timestamp", "mark_price", "index_price"],
  "completeness_verified": "bool",
  "license_status": "available|negotiating|denied|unknown",
  "cost_estimate_usd": "float",
  "technical_contact": "string",
  "notes": "string"
}
```

**No other work is valid until this registry exists with ≥3 viable candidates.**

---

**Timestamp:** 2026-11-30T05:15:58Z
**Authority:** FCLR-LIQ-RISK-PROGRAM-CLOSURE-02 frontier exhaustion audit (`no_feasible_confirmatory_design_remains: true`)
**Next Review:** 2026-12-07T05:15:58Z (Week 1 checkpoint)
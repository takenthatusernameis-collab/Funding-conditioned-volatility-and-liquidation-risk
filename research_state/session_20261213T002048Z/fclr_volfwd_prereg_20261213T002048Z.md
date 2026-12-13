# Preregistration — FCLR-VOL-FWD-02 forward look 2 (PREP-advance, session_20261213T002048Z)

- Frozen UTC: 2026-12-13T00:26:34Z | frozen_before_outcomes=true | outcome_data_inspected_before_freeze=false
- Campaign: FCLR-VOL-FWD-02-20261212T091813Z | phase: PREP | status: FROZEN_PRE_OUTCOMES

## Notes
PREP-ADVANCE freeze (session_20261213T002048Z) for forward look 2, identical design to the EXECUTE-bound PREP prereg sha256 2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d (session_20261212T110244Z), frozen before ANY December 2026 test outcome was computed. This advance re-verified the cache: backfill 1310 expected = 900 skipped-present-verified + 0 downloaded (no new cells published upstream since 2026-12-12T11:02Z; Dec-12 daily cells still 404 at 2026-12-13T00:23Z) + 410 FAILED/404 unpublished future cells; frontier incomplete only from 2026-12-12 (135 symbol-days) + funding-2026-12 missing x5; premium VALUE-check 290 cells 0 flagged (max median|close|=0.000603). Coverage/backfill/frontier/premium steps read file existence, row counts, timestamps and premium input medians only; no forward return, realized variance target, QLIKE, or December outcome of any kind was computed or read. The EXECUTE session (on/after 2027-01-08) must still freeze its own identical-design prereg BEFORE outcomes, binding the latest PREP prereg sha256 from this file's bindings, backfill the 410 remainder, and require panel_and_funding_complete=true plus premium 0 flagged over the complete panel before evaluating. Bootstrap seed 20261114 frozen. No parquet emitted.

## Bindings
```json
{
 "backfill_manifest_json_sha256": "20d2ce45a4de1dc1e00999b980fa0d9f60674fc940c16443a0ea886bf9f1f3cc",
 "backfill_manifest_md_sha256": "97c67195623e3a1284c4cef4ae13868544a429c2e86d34e3651df1bde2de63ac",
 "forward_cell": {
  "embargo": [
   "2026-11-24",
   "2026-11-30"
  ],
  "panel_end": "2027-01-07",
  "panel_start": "2026-10-15",
  "test": [
   "2026-12-01",
   "2026-12-31"
  ],
  "train": [
   "2026-10-25",
   "2026-11-23"
  ]
 },
 "frontier_recompute_json_sha256": "f312fcdc86585a7a4837f2a2b8915b1d6a5fa0299a4876908e2d827f0b357822",
 "frontier_recompute_py_sha256": "0b692ee56e8d1db9055ec7afb10ba6a81bf129b483066325e1b86a6567fb9ed3",
 "look1_campaign_id": "FCLR-VOL-FWD-01-20261212T082446Z",
 "look1_prereg_sha256": "b6a420bea57ca514a6420a0f45e7a2621a8d693c5689a7dd26fe7c1c2491a0fd",
 "premium_check_json_sha256": "84d3ba82791b21724cf8f13a5e2c9efbb730132e1b8b6a4c1b57f16cc018372b",
 "prep_advance_note": "PREP-advance coverage re-verification at 2026-12-13; zero new upstream cells since prior PREP (honest 0-download manifest); design unchanged",
 "prep_coverage_state": "panel incomplete at freeze by design (135 symbol-days from 2026-12-12 and funding 2026-12 unpublished); EXECUTE session backfills the remainder and re-verifies panel_and_funding_complete=true before outcomes",
 "prior_prep_prereg_sha256": "2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d",
 "prior_prep_session": "session_20261212T110244Z",
 "symbols": [
  "BTCUSDT",
  "ETHUSDT",
  "BNBUSDT",
  "SOLUSDT",
  "XRPUSDT"
 ]
}
```

## Design (unchanged from PREP prereg sha256 2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d)
```json
{
 "accrual_protocol": "Forward looks accrue monthly: look 1 = 2026-11 (executed NOT_SUPPORTED, k=1); look 2 = 2026-12 (k=2, alpha=0.05/(2*3)); look 3 = 2027-01 (k=3, alpha=0.05/(3*4)). Each look gets its own outcome-blind prereg frozen before its test outcomes are computed, identical estimator/features, windows shifted by one month (train 30d + embargo 7d + test calendar month + 7d maturity buffer). After >=3 forward looks, pooled forward evidence is assessed only under a further preregistered amendment; no look may be promoted on secondary horizons/contrasts.",
 "alpha_spending": "RESEARCH_PROMPT section 17 sequential rule alpha_k = 0.05/(k*(k+1)); look k=2 -> alpha_2 = 0.008333... for the single primary test (look 1 consumed alpha_1=0.025)",
 "b0_note": "B0 persistence reported as baseline only; not a contrast arm",
 "bootstrap": {
  "method": "joint time-block (UTC day) resampling across symbols, paired diffs",
  "reps": 2000,
  "seed": 20261114
 },
 "common_rows": "identical forecast origins across compared models per contrast; missing stays missing (no zero/forward fill)",
 "eps": 1e-12,
 "estimator": "corrected arm ONLY: train-only standardization + train-only smearing back-transform. Identical to FCLR-VOL-FWD-01 / FCLR-VOL-BACKFILL-01 estimator; fit_sealed forbidden for headline numbers.",
 "gate_label_ceiling": "Two sequential single-block looks (<3 claim-worthy blocks, RESEARCH_PROMPT section 14) => status ceiling FORWARD_LOOK_2_PILOT_COMPLETE; never FORECAST_GATE_PASSED or CONFIRMATORY_COMPLETE promotion from this look alone, whatever the primary result",
 "horizons_primary": [
  24
 ],
 "horizons_secondary": [
  6,
  72,
  168
 ],
 "kind": "sequential forward look 2 on a never-scored calendar month (2026-12), Binance Vision 5-symbol panel; PREP freeze, EXECUTE on/after 2027-01-08",
 "materiality_floor_rel_qlike_pct": 2.0,
 "model_features": {
  "B0": [
   "log_rv24h"
  ],
  "B1": [
   "log_rv1h",
   "log_rv24h",
   "log_rv168h"
  ],
  "C1": [
   "log_rv1h",
   "log_rv24h",
   "log_rv168h",
   "signed_funding",
   "abs_fund_pct"
  ],
  "C2": [
   "log_rv1h",
   "log_rv24h",
   "log_rv168h",
   "signed_funding",
   "abs_fund_pct",
   "premium",
   "ema_dist"
  ]
 },
 "panels": "one panel; panel_start=train_start-10d; panel_end=test_end+7d at 23:00 inclusive (target maturity for 168h secondary)",
 "premium_qc": "EXECUTE session must re-run the premium value-check (median|close|<=0.05 per cell) over the complete panel after backfill and before evaluation; any flagged cell quarantined + re-downloaded with provenance under this unchanged prereg (look-1 precedent). PREP check: 290 cells, 0 flagged, max median 0.000603.",
 "primary_contrast": "C2 vs B1 paired QLIKE at 24h (single primary test)",
 "primary_family": "1 test; Holm trivial; judged at sequential alpha_2=0.008333...",
 "reporting": "per-symbol breakdowns, leave-one-instrument-out for primary, B0/B1/C1/C2 OOS metrics, absolute+relative QLIKE diffs, bootstrap CIs; secondaries descriptive only",
 "secondary_family": "{C1 vs B1, C2 vs C1} x horizons {6h,24h,72h,168h} Holm within family; never promoted over primary",
 "targets": "rolling(h).sum().shift(-h) on squared hourly log returns of mark price, per horizon h",
 "train_note": "Train/embargo windows (2026-10-25..2026-11-30) overlap windows scored/consumed by look 1 (2026-11 test) as TRAIN/embargo history; legitimate pre-test history for a forward-origin test whose TEST month (2026-12) was never scored. No 2026-12 outcome was computed before this freeze.",
 "verdict": {
  "INCONCLUSIVE": "lineage/coverage failure (duplicate keys, embargo != 7d, empty primary frame)",
  "NOT_SUPPORTED": "complete data but SUPPORTED_FORWARD_PILOT criteria not met",
  "SUPPORTED_FORWARD_PILOT": "rel_reduction_pct>=2 AND bootstrap 95% CI upper<0 AND Holm-primary adj p < 0.008333... (alpha_2)"
 }
}
```

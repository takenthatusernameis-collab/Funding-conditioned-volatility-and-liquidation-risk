#!/usr/bin/env python3
"""FCLR-SIGNAL-EXISTENCE-02 outcome-blind prereg freeze."""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
SESSION_UTC = "20261203T144501Z"
SESSION_ID = f"session_{SESSION_UTC}"
OUT = RS / SESSION_ID

# Load panel hash from source registry
import json as _json
src_reg = OUT / f"fclr_signalexist02_source_registry_{SESSION_UTC}.json"
panel_hash = _json.loads(src_reg.read_text())["panel_hash"]

prereg = {
    "campaign": "FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z",
    "experiment_id": "FCLR-SIGNAL-EXISTENCE-02",
    "session_utc": SESSION_UTC,
    "panel_hash": panel_hash,
    "frozen_before_outcomes": True,
    "sequential_look": {
        "k": 2,
        "alpha_2": 0.05 / (2 * 3),
        "description": "Second sequential look on untouched 2025-12..2026-04 development blocks; FCLR-SIGNAL-EXISTENCE-01 was look k=1 on 2025-09..2025-11.",
    },
    "chronology": {
        "train_through": "2025-11-30T23:00:00Z",
        "test_blocks": [
            {"start": "2025-12-01T00:00:00Z", "end": "2025-12-31T23:00:00Z", "label": "2025-12"},
            {"start": "2026-01-01T00:00:00Z", "end": "2026-01-31T23:00:00Z", "label": "2026-01"},
            {"start": "2026-02-01T00:00:00Z", "end": "2026-02-28T23:00:00Z", "label": "2026-02"},
            {"start": "2026-03-01T00:00:00Z", "end": "2026-03-31T23:00:00Z", "label": "2026-03"},
            {"start": "2026-04-01T00:00:00Z", "end": "2026-04-30T23:00:00Z", "label": "2026-04"},
        ],
        "purge_embargo_hours": 48,
    },
    "estimand": {
        "description": "Bound maximum achievable out-of-sample skill of ANY funding-conditioned model across both halves: H1 next-24h RV (QLIKE) and H2 next-hour liquidation breach (Brier).",
        "half_h1": {
            "target": "next-24h realized variance (RV_{t+24})",
            "baseline_b1": "RV-only HAR (OLS on lagged RV terms: RV1h, RV5h, RV24h)",
            "candidate_c2": "cross-fitted k-NN regression upper bound (k=10, no tuning) on funding/price/OI/liq state",
            "metric": "QLIKE",
        },
        "half_h2": {
            "target": "next-hour observed liquidation breach 1{LIQ_{t+1} > train_q70}",
            "baseline_b1": "train base-rate (constant)",
            "candidate_c2": "cross-fitted k-NN classifier (k=10) on the same state",
            "metric": "Brier",
        },
    },
    "decision_rule_frozen": {
        "materiality_floor": 0.02,
        "materiality_description": ">= 2% relative reduction required",
        "ci_excluding_zero": "block-bootstrap 95% CI must exclude 0",
        "holm_across_blocks": "Holm across the declared 5 test blocks per half (10 total)",
        "alpha_2": 0.05 / (2 * 3),
        "verdict_not_supported": "C2 upper bound < 2% OR CI includes 0 OR Holm/alpha_2 fails -> NOT_SUPPORTED (structural no-signal across full development panel)",
        "verdict_supported": "C2 >= 2% AND all uncertainty conditions pass -> SUPPORTED (learnable structure in later regime); register follow-on confirmatory ID, do NOT open sealed holdout",
    },
    "multiplicity": {
        "report_raw_and_holm": True,
        "declare_all_cells": True,
        "no_post_hoc_promotion": True,
    },
    "features_frozen": [
        "f_signed",
        "abs_f",
        "premium",
        "ema_dist",
        "oi_change",
        "rv_trail24",
        "liq_trail24",
    ],
    "baseline_features_frozen": ["rv_trail24", "rv_trail5", "rv_trail1"],
    "knn_k": 10,
    "bootstrap_reps": 1000,
    "seed": 20261203,
    "sealed_holdout": "2026-05..2026-10 (DO NOT READ/SCORE)",
    "firewall": "Hyperliquid ironflow (Track A / observed) ONLY — no Binance merge; modeled != observed",
}

(OUT / f"fclr_signalexist02_prereg_{SESSION_UTC}.json").write_text(json.dumps(prereg, indent=2))

# Markdown
md = f"""# FCLR-SIGNAL-EXISTENCE-02 — Outcome-Blind Prereg

- Campaign: `FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z`
- Session: `session_{SESSION_UTC}`
- Panel hash: `{panel_hash}`
- **Frozen before outcomes:** yes (design fixed prior to execution)

## Sequential Look
- Look `k=2` for the signal-existence hypothesis
- Allocated two-sided alpha: **alpha_2 = 0.05 / (2 × 3) = 0.008333...**
- FCLR-SIGNAL-EXISTENCE-01 was look `k=1` on 2025-09..2025-11

## Chronology
- Fit using information available through 2025-11-30
- Score the five untouched monthly blocks: 2025-12, 2026-01, 2026-02, 2026-03, 2026-04
- Walk-forward origins with **48-hour purge+embargo**, no target overlap across folds

## Estimand
Bound the maximum achievable out-of-sample skill of ANY funding-conditioned model across both halves:
- **H1 (volatility)**: target RV_{{t+24}} = next-24h realized variance. B1 = RV-only HAR. C2 = cross-fitted k-NN (k=10) on funding/price/OI/liq state. Metric = QLIKE.
- **H2 (liquidation)**: target breach_{{t+1}} = 1{{LIQ_{{t+1}} > train_q70}}. B1 = train base-rate. C2 = cross-fitted k-NN classifier (k=10) on same state. Metric = Brier.

## Decision (frozen)
- Materiality floor **>= 2%** relative reduction
- Block-bootstrap 95% CI excluding 0
- Holm across the declared 10 blocks (5 per half)
- Significance must also satisfy alpha_2
- C2 < 2% -> **NOT_SUPPORTED** (structural no-signal across full development panel)
- C2 >= 2% -> **SUPPORTED** (learnable structure in later regime); register follow-on confirmatory ID, do **NOT** open sealed holdout

## Multiplicity
Report raw and Holm-adjusted results for every declared block and disclose every tested cell. Do not promote a secondary horizon or a better-looking block after inspection.
"""
(OUT / f"fclr_signalexist02_prereg_{SESSION_UTC}.md").write_text(md)
print(f"[prereg] written: panel_hash={panel_hash[:16]}")

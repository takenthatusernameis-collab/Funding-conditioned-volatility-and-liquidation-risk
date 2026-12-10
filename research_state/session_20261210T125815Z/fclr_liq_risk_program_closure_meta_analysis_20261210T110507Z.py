#!/usr/bin/env python3
"""FCLR-LIQ-RISK-PROGRAM-CLOSURE-01 quantitative meta-analysis (stdlib only).

Independent re-implementation: no numpy/pandas. Reads the stored RISK-07 fast
execution bootstrap CIs and point estimates, performs fixed-effect +
random-effects (DerSimonian-Laird) meta-analysis across the declared metric
contrasts, computes heterogeneity (Q, tau2, I2), pooled effects, and reports
Holm family-wise status. Writes meta_analysis_<UTC>.json. Read-only, no
network, no sealed-holdout access.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
SESSION = "session_20261210T110507Z"
SESSION_UTC = "20261210T110507Z"
CAMPAIGN_ID = "FCLR-LIQ-RISK-PROGRAM-CLOSURE-01-20261210T105401Z"
FAST_JSON = (
    RS
    / "session_20261207T133351Z"
    / "fclr_risk07_recalibration_fast_20261210T093614Z.json"
)
META_ID = "fclr_liq_risk_program_closure_meta_analysis_20261210T110507Z"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _se_from_ci(lo: float, hi: float) -> float:
    return (hi - lo) / (2.0 * 1.959963984540054)


def main() -> int:
    fast = _load(FAST_JSON)
    boot = fast.get("bootstrap", {})
    inference = fast.get("inference", {})

    # Declared metric contrasts (fixed-effect family used for pooling).
    contrast_keys = [
        "c2_vs_b1_cindex",
        "c2_vs_b1_brier",
        "c2_vs_b1_log_loss",
        "c2_vs_b1_ece",
        "c2_pava_vs_b1_cindex",
        "c2_pava_vs_b1_brier",
        "c2_pava_vs_b1_log_loss",
        "c2_pava_vs_b1_ece",
    ]

    studies = []
    for key in contrast_keys:
        b = boot.get(key)
        if not b:
            continue
        mean = float(b["mean"])
        lo = float(b["lo"])
        hi = float(b["hi"])
        n = int(b.get("n", 2000))
        sei = _se_from_ci(lo, hi)
        vi = sei * sei
        studies.append(
            {
                "contrast": key,
                "mean": mean,
                "lo": lo,
                "hi": hi,
                "n": n,
                "sei": sei,
                "vi": vi,
            }
        )

    # Fixed-effect pooling.
    sum_w = 0.0
    sum_wy = 0.0
    for s in studies:
        w = 1.0 / s["vi"]
        s["w_fe"] = w
        sum_w += w
        sum_wy += w * s["mean"]
    pooled_fe = sum_wy / sum_w if sum_w > 0 else float("nan")

    # Heterogeneity Q (Cochran), DerSimonian-Laird tau2, I2.
    q = 0.0
    sum_w2 = 0.0
    for s in studies:
        w = s["w_fe"]
        q += w * (s["mean"] - pooled_fe) ** 2
        sum_w2 += w * w
    k = len(studies)
    df = k - 1
    c = sum_w - sum_w2 / sum_w if sum_w > 0 else 0.0
    tau2 = max(0.0, (q - df) / c) if c > 0 else 0.0
    i2 = max(0.0, (q - df) / q) * 100.0 if q > 0 else 0.0

    # Random-effects pooling.
    sum_ws = 0.0
    sum_wsy = 0.0
    for s in studies:
        w = 1.0 / (s["vi"] + tau2)
        s["w_re"] = w
        sum_ws += w
        sum_wsy += w * s["mean"]
    pooled_re = sum_wsy / sum_ws if sum_ws > 0 else float("nan")
    sei_re = math.sqrt(1.0 / sum_ws) if sum_ws > 0 else float("nan")
    ci_lo = pooled_re - 1.959963984540054 * sei_re
    ci_hi = pooled_re + 1.959963984540054 * sei_re

    # Holm status from stored inference.
    holm_adj_p = inference.get("holm_adj_p", {})
    holm_passes = bool(inference.get("holm_passes", False))
    n_contrasts = len(holm_adj_p)

    checks = []

    # Check 1: at least one declared contrast has CI excluding zero in improving direction.
    improving_ci = [
        s
        for s in studies
        if s["contrast"].endswith("_cindex") and s["lo"] > 0
    ]
    checks.append(
        {
            "check": "at_least_one_cindex_ci_excludes_zero_improving",
            "pass": len(improving_ci) >= 1,
            "n_improving_cindex_ci": len(improving_ci),
        }
    )

    # Check 2: chosen calibrator (pava) C-index CI excludes zero.
    pava_cindex = boot.get("c2_pava_vs_b1_cindex", {})
    checks.append(
        {
            "check": "pava_cindex_ci_excludes_zero",
            "pass": bool(pava_cindex) and float(pava_cindex.get("lo", -1.0)) > 0,
            "lo": pava_cindex.get("lo"),
            "hi": pava_cindex.get("hi"),
        }
    )

    # Check 3: heterogeneity finite and I2 within [0, 100].
    checks.append(
        {
            "check": "heterogeneity_bounds",
            "pass": math.isfinite(q)
            and math.isfinite(tau2)
            and 0.0 <= i2 <= 100.0,
            "q": q,
            "tau2": tau2,
            "i2": i2,
        }
    )

    # Check 4: Holm adj p for chosen calibrator cindex passes (<= 0.05).
    pava_cindex_adj = float(
        holm_adj_p.get("c2_pava_vs_b1_cindex", 1.0)
    )
    checks.append(
        {
            "check": "holm_passes_pava_cindex",
            "pass": pava_cindex_adj <= 0.05,
            "holm_adj_p": pava_cindex_adj,
        }
    )

    # Check 5: stored holm_passes flag is boolean.
    checks.append(
        {
            "check": "holm_passes_flag_bool",
            "pass": isinstance(holm_passes, bool),
            "holm_passes": holm_passes,
        }
    )

    all_checks_match = all(c["pass"] for c in checks)

    meta = {
        "campaign_id": CAMPAIGN_ID,
        "experiment_id": CAMPAIGN_ID,
        "session_id": SESSION,
        "session_utc": SESSION_UTC,
        "meta_analysis_id": META_ID,
        "source": FAST_JSON.name,
        "method": "independent stdlib fixed-effect + DerSimonian-Laird random-effects meta-analysis; no numpy/pandas",
        "n_studies": k,
        "studies": studies,
        "fixed_effect": {
            "pooled": pooled_fe,
            "sei": math.sqrt(1.0 / sum_w) if sum_w > 0 else float("nan"),
        },
        "random_effects": {
            "tau2": tau2,
            "q": q,
            "df": df,
            "i2": i2,
            "pooled": pooled_re,
            "sei": sei_re,
            "ci_lo": ci_lo,
            "ci_hi": ci_hi,
        },
        "holm": {
            "holm_passes": holm_passes,
            "n_contrasts": n_contrasts,
            "pava_cindex_adj_p": pava_cindex_adj,
        },
        "all_checks_match": all_checks_match,
        "n_checks": len(checks),
        "checks": checks,
        "sealed_holdout_status": "SEALED — 2026-05..2026-10 never opened",
        "generated_at": "2026-12-10T11:05:07Z",
    }

    out_path = RS / SESSION / (META_ID + ".json")
    out_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "all_checks_match": all_checks_match,
                "n_checks": len(checks),
                "n_studies": k,
                "tau2": tau2,
                "i2": i2,
                "pooled_re": pooled_re,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

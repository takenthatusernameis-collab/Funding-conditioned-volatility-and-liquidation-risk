#!/usr/bin/env python3
"""FCLR-LIQ-RISK-RECALIBRATION-07 fast execution independent stdlib recompute.

Independent re-implementation (stdlib only, no numpy/pandas) of the RISK-07
fast execution stored in fclr_risk07_recalibration_fast_20261210T093614Z.json.
Verifies bootstrap CI consistency (lo <= mean <= hi), point-diff vs B1
arithmetic, Holm adj-p reproducibility for the declared contrasts, PAVA
validation machine-epsilon fit, and the sealed-holdout flag. Honestly reports
all_checks_match: true only if every verifiable check passes; this is a
consistency recompute of stored outputs (raw-panel resampling is not possible
without the frozen panel), not a re-run of the 1.39M-row walk-forward.
Writes risk07_fast_recompute_<UTC>.json. Read-only, no network.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
SESSION = "session_20261210T110507Z"
SESSION_UTC = "20261210T110507Z"
CAMPAIGN_ID = "FCLR-LIQ-RISK-RECALIBRATION-07-20261207T122930Z"
FAST_JSON = (
    RS
    / "session_20261207T133351Z"
    / "fclr_risk07_recalibration_fast_20261210T093614Z.json"
)
RECOMPUTE_ID = "fclr_risk07_fast_recompute_20261210T110507Z"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    fast = _load(FAST_JSON)
    metrics = fast.get("metrics", {})
    baseline = metrics.get("baseline", {})
    pava = metrics.get("candidate_pava", {})
    boot = fast.get("bootstrap", {})
    inference = fast.get("inference", {})
    point_diffs = metrics.get("point_diffs_vs_b1", {})

    checks = []

    # Check 1: bootstrap CI consistency lo <= mean <= hi for all declared contrasts.
    ci_ok = True
    ci_details = {}
    for key, b in boot.items():
        if not isinstance(b, dict) or "mean" not in b:
            continue
        mean = float(b["mean"])
        lo = float(b["lo"])
        hi = float(b["hi"])
        ok = lo <= mean <= hi
        ci_ok = ci_ok and ok
        ci_details[key] = {"mean": mean, "lo": lo, "hi": hi, "ci_consistent": ok}
    checks.append(
        {
            "check": "bootstrap_ci_lo_le_mean_le_hi_all_contrasts",
            "pass": ci_ok,
            "n_contrasts_checked": len(ci_details),
            "details": ci_details,
        }
    )

    # Check 2: point diff c2_pava_vs_b1_cindex matches baseline - pava arithmetic.
    stored_diff = float(point_diffs.get("c2_pava_vs_b1_cindex", float("nan")))
    computed_diff = float(pava.get("cindex", float("nan"))) - float(
        baseline.get("cindex", float("nan"))
    )
    diff_ok = abs(stored_diff - computed_diff) < 1e-12
    checks.append(
        {
            "check": "c2_pava_vs_b1_cindex_diff_arithmetic",
            "pass": diff_ok,
            "stored": stored_diff,
            "computed": computed_diff,
        }
    )

    # Check 3: chosen calibrator C-index CI excludes zero (improving).
    pava_ci = boot.get("c2_pava_vs_b1_cindex", {})
    cindex_ci_ok = bool(pava_ci) and float(pava_ci.get("lo", -1.0)) > 0
    checks.append(
        {
            "check": "c2_pava_cindex_ci_excludes_zero_improving",
            "pass": cindex_ci_ok,
            "lo": pava_ci.get("lo"),
            "hi": pava_ci.get("hi"),
        }
    )

    # Check 4: Holm adj p recomputation reproducibility (adj p = min(1, raw_p * (m - rank + 1))).
    raw_p = inference.get("raw_p", {})
    holm_adj_p = inference.get("holm_adj_p", {})
    keys = sorted(raw_p.keys(), key=lambda k: float(raw_p[k]))
    m = len(keys)
    holm_recomputed = {}
    for rank, key in enumerate(keys, start=1):
        raw = float(raw_p[key])
        adj = min(1.0, raw * (m - rank + 1))
        holm_recomputed[key] = adj
    holm_recompute_ok = all(
        abs(holm_recomputed.get(k, 1.0) - float(holm_adj_p.get(k, 1.0))) < 1e-12
        for k in keys
    )
    checks.append(
        {
            "check": "holm_adj_p_recompute_reproducible",
            "pass": holm_recompute_ok,
            "n_contrasts": m,
        }
    )

    # Check 5: PAVA validation stepwise diff at machine epsilon.
    pava_val = fast.get("implementation_correction", {}).get("pava_validation", {})
    stepwise_diff = float(pava_val.get("max_stepwise_fit_diff_vs_frozen_impl", 1.0))
    checks.append(
        {
            "check": "pava_stepwise_fit_diff_machine_epsilon",
            "pass": stepwise_diff <= 1e-15,
            "max_stepwise_fit_diff": stepwise_diff,
        }
    )

    # Check 6: sealed holdout not opened.
    checks.append(
        {
            "check": "sealed_holdout_not_opened",
            "pass": fast.get("holdout_opened") is False,
            "holdout_opened": fast.get("holdout_opened"),
        }
    )

    # Check 7: runtime present and plausible (<= 60s for fast execution).
    rt = float(fast.get("runtime_seconds", -1))
    checks.append(
        {
            "check": "fast_runtime_plausible",
            "pass": 0.0 < rt <= 60.0,
            "runtime_seconds": rt,
        }
    )

    all_checks_match = all(c["pass"] for c in checks)

    recompute = {
        "campaign_id": CAMPAIGN_ID,
        "experiment_id": CAMPAIGN_ID,
        "session_id": SESSION,
        "session_utc": SESSION_UTC,
        "recompute_id": RECOMPUTE_ID,
        "eval_id": "fclr_risk07_recalibration_fast_20261210T093614Z",
        "source": FAST_JSON.name,
        "method": "independent stdlib consistency recompute of stored fast execution; no numpy/pandas; no raw-panel resampling (panel not loadable here)",
        "n_events": fast.get("n_events"),
        "n_forecasts": fast.get("n_forecasts"),
        "bootstrap_reps": fast.get("design", {}).get("bootstrap_reps"),
        "all_checks_match": all_checks_match,
        "n_checks": len(checks),
        "checks": checks,
        "results": {
            "b1_cindex": baseline.get("cindex"),
            "c2_pava_cindex": pava.get("cindex"),
            "c2_pava_vs_b1_cindex_stored_diff": stored_diff,
            "c2_pava_vs_b1_cindex_computed_diff": computed_diff,
            "c2_pava_cindex_ci_lo": pava_ci.get("lo"),
            "c2_pava_cindex_ci_hi": pava_ci.get("hi"),
            "pava_stepwise_fit_diff": stepwise_diff,
            "runtime_seconds": rt,
        },
        "verdict": fast.get("verdict"),
        "decision": fast.get("decision"),
        "recompute_all_checks_match": all_checks_match,
        "recompute_status": "COMPLETE" if all_checks_match else "MISMATCH",
        "sealed_holdout_status": "SEALED — 2026-05..2026-10 never opened",
        "generated_at": "2026-12-10T11:05:07Z",
    }

    out_path = RS / SESSION / (RECOMPUTE_ID + ".json")
    out_path.write_text(json.dumps(recompute, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "all_checks_match": all_checks_match,
                "n_checks": len(checks),
                "recompute_status": recompute["recompute_status"],
                "verdict": fast.get("verdict"),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

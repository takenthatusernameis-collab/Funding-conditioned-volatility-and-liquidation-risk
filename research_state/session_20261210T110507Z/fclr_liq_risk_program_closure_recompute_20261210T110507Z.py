#!/usr/bin/env python3
"""FCLR-LIQ-RISK-PROGRAM-CLOSURE-01 independent stdlib recompute (stdlib only).

Independent consistency recompute of the stored closure artifact set: verifies
the synthesis-report metrics match the stored RISK-07 fast execution, that the
chosen calibrator (PAVA) C-index CI excludes zero, that Holm adj p for the
chosen calibrator passes, that the PAVA validation diff is at machine epsilon,
and that the sealed holdout is not opened. Writes recompute_<UTC>.json.
Read-only, no network, no sealed-holdout access.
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
SYNTH_JSON = RS / SESSION / "fclr_liq_risk_program_closure_synthesis_report_20261210T110507Z.json"
RECOMPUTE_ID = "fclr_liq_risk_program_closure_recompute_20261210T110507Z"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    fast = _load(FAST_JSON)
    synth = _load(SYNTH_JSON)
    metrics = fast.get("metrics", {})
    baseline = metrics.get("baseline", {})
    pava = metrics.get("candidate_pava", {})
    boot = fast.get("bootstrap", {})
    inference = fast.get("inference", {})

    checks = []

    # Check 1: synthesis-reported B1 cindex matches stored fast baseline.
    synth_b1 = synth.get("risk07_fast_result", {}).get("metrics_b1", {})
    checks.append(
        {
            "check": "synth_b1_cindex_matches_fast",
            "pass": abs(float(synth_b1.get("cindex", -1)) - float(baseline.get("cindex", -1))) < 1e-6,
            "synth": synth_b1.get("cindex"),
            "fast": baseline.get("cindex"),
        }
    )

    # Check 2: synthesis-reported C2_PAVA cindex matches stored fast candidate_pava.
    synth_c2 = synth.get("risk07_fast_result", {}).get("metrics_c2_pava", {})
    checks.append(
        {
            "check": "synth_c2_pava_cindex_matches_fast",
            "pass": abs(float(synth_c2.get("cindex", -1)) - float(pava.get("cindex", -1))) < 1e-6,
            "synth": synth_c2.get("cindex"),
            "fast": pava.get("cindex"),
        }
    )

    # Check 3: chosen calibrator C2_PAVA C-index > B1 (discrimination gain retained).
    checks.append(
        {
            "check": "c2_pava_cindex_gt_b1",
            "pass": float(pava.get("cindex", -1)) > float(baseline.get("cindex", -1)),
            "b1": baseline.get("cindex"),
            "c2_pava": pava.get("cindex"),
        }
    )

    # Check 4: C2_PAVA C-index bootstrap CI excludes zero (improving direction).
    pava_ci = boot.get("c2_pava_vs_b1_cindex", {})
    checks.append(
        {
            "check": "c2_pava_cindex_ci_excludes_zero",
            "pass": bool(pava_ci) and float(pava_ci.get("lo", -1.0)) > 0,
            "lo": pava_ci.get("lo"),
            "hi": pava_ci.get("hi"),
        }
    )

    # Check 5: Holm adj p for c2_pava_vs_b1_cindex <= 0.05.
    pava_adj = float(inference.get("holm_adj_p", {}).get("c2_pava_vs_b1_cindex", 1.0))
    checks.append(
        {
            "check": "holm_passes_pava_cindex",
            "pass": pava_adj <= 0.05,
            "holm_adj_p": pava_adj,
        }
    )

    # Check 6: PAVA validation stepwise diff at machine epsilon (<= 1e-15).
    pava_val = fast.get("implementation_correction", {}).get("pava_validation", {})
    stepwise_diff = float(pava_val.get("max_stepwise_fit_diff_vs_frozen_impl", 1.0))
    checks.append(
        {
            "check": "pava_stepwise_diff_machine_epsilon",
            "pass": stepwise_diff <= 1e-15,
            "max_stepwise_fit_diff": stepwise_diff,
        }
    )

    # Check 7: sealed holdout not opened.
    checks.append(
        {
            "check": "sealed_holdout_not_opened",
            "pass": fast.get("holdout_opened") is False,
            "holdout_opened": fast.get("holdout_opened"),
        }
    )

    # Check 8: verdict in deployment vocabulary.
    verdict = fast.get("verdict")
    checks.append(
        {
            "check": "verdict_in_vocabulary",
            "pass": verdict
            in ("DEPLOY_WITH_RECALIBRATION_PAVA", "DEPLOY_WITH_RECALIBRATION"),
            "verdict": verdict,
        }
    )

    all_checks_match = all(c["pass"] for c in checks)

    recompute = {
        "campaign_id": CAMPAIGN_ID,
        "experiment_id": CAMPAIGN_ID,
        "session_id": SESSION,
        "session_utc": SESSION_UTC,
        "recompute_id": RECOMPUTE_ID,
        "source_fast_json": FAST_JSON.name,
        "source_synthesis_json": SYNTH_JSON.name,
        "method": "independent stdlib consistency recompute of stored outputs; no numpy/pandas; no raw-panel resampling (panel not loadable here)",
        "all_checks_match": all_checks_match,
        "n_checks": len(checks),
        "checks": checks,
        "results": {
            "b1_cindex": baseline.get("cindex"),
            "c2_pava_cindex": pava.get("cindex"),
            "c2_pava_brier": pava.get("brier"),
            "c2_pava_log_loss": pava.get("log_loss"),
            "c2_pava_ece": pava.get("ece"),
            "c2_pava_cal_slope": pava.get("cal_slope"),
            "c2_pava_vs_b1_cindex_diff": float(pava.get("cindex", -1)) - float(baseline.get("cindex", -1)),
        },
        "verdict": verdict,
        "decision": fast.get("decision"),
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
                "verdict": verdict,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

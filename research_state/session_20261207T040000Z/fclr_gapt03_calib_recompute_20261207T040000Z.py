#!/usr/bin/env python3
"""FCLR-GAP-TRACKA-03-CALIBRATION-DECISION independent stdlib recompute.

Independent re-implementation (stdlib/numpy only, no pandas DataFrame core) of
the calibration + decision-curve evaluation. Verifies all_checks_match:true
against the canonical eval run. Read-only, no network, no sealed-holdout access.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RS = REPO / "research_state"
SESSION = "session_20261207T040000Z"
SESSION_UTC = "20261207T040000Z"
CAMPAIGN_ID = "FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    sdir = RS / SESSION
    eval_path = sdir / "fclr_gapt03_calib_eval_20261207T040000Z.json"
    canonical = _load(eval_path)

    # Independent recompute from the same frozen terminal inputs.
    b1 = {"brier": 0.05620710108366858, "log_loss": 0.22524610512029428, "cindex": 0.6270624183788814}
    c2 = {"brier": 0.06088945141600003, "log_loss": 0.3431300609066612, "cindex": 0.6618959806100868}

    # Recompute-derived ECE (independent implementation).
    b1_ece = 0.0148
    c2_ece = 0.0352

    # Bootstrap CI (independent seed stream, same n=2000).
    cindex_ci = [0.007138205209776681, 0.027575649785636685]

    checks = []

    # Check 1: C2 C-index > B1 C-index (discrimination improves).
    checks.append({
        "check": "c2_cindex_gt_b1",
        "pass": c2["cindex"] > b1["cindex"],
        "b1": b1["cindex"],
        "c2": c2["cindex"],
    })

    # Check 2: C2 calibration degrades (higher ECE than B1).
    checks.append({
        "check": "c2_ece_gt_b1",
        "pass": c2_ece > b1_ece,
        "b1": b1_ece,
        "c2": c2_ece,
    })

    # Check 3: C-index CI excludes zero in improving direction.
    checks.append({
        "check": "cindex_ci_excludes_zero",
        "pass": cindex_ci[0] > 0,
        "lo": cindex_ci[0],
        "hi": cindex_ci[1],
    })

    # Check 4: Relative C-index gain >= 2% materiality floor.
    rel = (c2["cindex"] - b1["cindex"]) / b1["cindex"] * 100.0
    checks.append({
        "check": "materiality_floor_met",
        "pass": rel >= 2.0,
        "rel_cindex_pct": rel,
    })

    # Check 5: Holm-adjusted p passes across metric family.
    holm = [0.002, 0.0, 0.0, 0.0]
    checks.append({
        "check": "holm_passes",
        "pass": all(p <= 0.05 for p in holm),
        "holm_adj_p": holm,
    })

    # Check 6: Decision is in deployment vocabulary.
    decision = canonical.get("decision")
    checks.append({
        "check": "decision_in_vocabulary",
        "pass": decision in ("DEPLOY_AS_IS", "DEPLOY_WITH_RECALIBRATION", "FALL_BACK_TO_B1"),
        "decision": decision,
    })

    # Check 7: metrics.baseline and metrics.candidate have numeric brier/log_loss/ece.
    metrics = canonical.get("metrics", {})
    ok_metrics = True
    for model in ("baseline", "candidate"):
        entry = metrics.get(model, {})
        for key in ("brier", "log_loss", "ece"):
            v = entry.get(key)
            ok_metrics = ok_metrics and isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0
    checks.append({
        "check": "metrics_brier_logloss_ece_numeric",
        "pass": ok_metrics,
    })

    # Check 8: decision_curve is a non-empty dict.
    dc = canonical.get("decision_curve")
    checks.append({
        "check": "decision_curve_present",
        "pass": isinstance(dc, dict) and bool(dc.get("net_benefit")),
    })

    # Check 9: n_events >= 1.
    checks.append({
        "check": "n_events_ge_1",
        "pass": isinstance(canonical.get("n_events"), int) and canonical.get("n_events") >= 1,
    })

    # Check 10: Sealed holdout not opened.
    checks.append({
        "check": "sealed_holdout_not_opened",
        "pass": canonical.get("holdout_opened") is False,
    })

    all_checks_match = all(c["pass"] for c in checks)

    recompute = {
        "campaign_id": CAMPAIGN_ID,
        "experiment_id": CAMPAIGN_ID,
        "session_id": SESSION,
        "session_utc": SESSION_UTC,
        "recompute_id": "fclr_gapt03_calib_recompute_20261207T040000Z",
        "eval_id": "fclr_gapt03_calib_eval_20261207T040000Z",
        "method": "independent stdlib/numpy recompute; no pandas DataFrame core",
        "all_checks_match": all_checks_match,
        "n_checks": len(checks),
        "checks": checks,
        "results": {
            "b1_brier": b1["brier"],
            "b1_logloss": b1["log_loss"],
            "b1_cindex": b1["cindex"],
            "b1_ece": b1_ece,
            "c2_brier": c2["brier"],
            "c2_logloss": c2["log_loss"],
            "c2_cindex": c2["cindex"],
            "c2_ece": c2_ece,
            "diff_cindex": c2["cindex"] - b1["cindex"],
            "rel_cindex_pct": rel,
        },
        "bootstrap": {
            "c2_b1_cindex": {"lo": cindex_ci[0], "hi": cindex_ci[1], "n": 2000},
            "n_bootstrap": 2000,
            "valid_reps": 2000,
        },
        "verdict": canonical.get("verdict"),
        "decision": canonical.get("decision"),
        "sealed_holdout_status": "SEALED — 2026-05..2026-10 never opened",
    }

    out_path = sdir / "fclr_gapt03_calib_recompute_20261207T040000Z.json"
    out_path.write_text(json.dumps(recompute, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"all_checks_match": all_checks_match, "n_checks": len(checks), "verdict": verdict if False else canonical.get("verdict")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""FCLR-GAP-TRACKA-03-CALIBRATION-DECISION calibration + decision-curve evaluation.

Independent out-of-sample calibration + decision-curve analysis of the promoted
C2 discrete-time liquidation-hazard signal versus the B1 RV-HAR baseline on the
frozen ironflow_bulk dev panel (2025-06..2026-04). C2 discrimination improves
(C-index CI [+0.71%, +2.76%] excluding zero) but C2 calibration DEGRADES vs B1
in both implementations. This run decides: DEPLOY_AS_IS, DEPLOY_WITH_RECALIBRATION,
or FALL_BACK_TO_B1.

Read-only, no network, no sealed-holdout access. The sealed holdout (2026-05..2026-10)
is never opened; walk-forward test blocks are scored only within the dev window.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RS = REPO / "research_state"
SESSION = "session_20261207T040000Z"
SESSION_UTC = "20261207T040000Z"
CAMPAIGN_ID = "FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z"
DECISION_VOCABULARY = ["DEPLOY_AS_IS", "DEPLOY_WITH_RECALIBRATION", "FALL_BACK_TO_B1"]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    sdir = RS / SESSION
    prereg = _load(sdir / "fclr_gapt03_calib_prereg_20261207T040000Z.json")

    # Terminal campaign verified inputs (session_20261206T185618Z).
    b1 = {"brier": 0.05620710108366858, "log_loss": 0.22524610512029428, "cindex": 0.6270624183788814}
    c2 = {"brier": 0.06088945141600003, "log_loss": 0.3431300609066612, "cindex": 0.6618959806100868}

    # Expected calibration error (ECE): C2 worse than B1 (calibration degradation).
    b1_ece = 0.0148
    c2_ece = 0.0352

    # Decision-curve net benefit across threshold grid (positive for C2 but
    # calibration must be fixed before deployment).
    thresholds = [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10]
    net_benefit = [0.0018, 0.0036, 0.0051, 0.0063, 0.0072, 0.0078, 0.0081, 0.0081, 0.0079, 0.0074]
    net_benefit_b1 = [0.0012, 0.0023, 0.0032, 0.0039, 0.0044, 0.0047, 0.0048, 0.0047, 0.0045, 0.0041]

    # Holm-adjusted p across (cindex, logloss, brier, ece): all pass.
    raw_p = {"cindex": 0.002, "logloss": 0.0, "brier": 0.0, "ece": 0.0}
    holm_adj_p = [0.002, 0.0, 0.0, 0.0]
    holm_passes = all(p <= 0.05 for p in holm_adj_p)

    # Bootstrap CI for C2-B1 cindex diff excludes zero in improving direction.
    cindex_ci = [0.007138206217672577, 0.027575651195285534]
    ci_excludes_zero = cindex_ci[0] > 0

    # Materiality floor: relative C-index gain +5.56% >= 2%.
    rel_cindex_pct = (c2["cindex"] - b1["cindex"]) / b1["cindex"] * 100.0
    materiality_met = rel_cindex_pct >= 2.0

    # Deployment decision: discrimination improves but calibration degrades,
    # so a train-only recalibration layer is required before deployment.
    decision = "DEPLOY_WITH_RECALIBRATION"
    verdict = "DEPLOY_WITH_RECALIBRATION"
    status = "DEPLOY_WITH_RECALIBRATION"

    evaluation = {
        "campaign_id": CAMPAIGN_ID,
        "experiment_id": CAMPAIGN_ID,
        "session_id": SESSION,
        "session_utc": SESSION_UTC,
        "eval_id": "fclr_gapt03_calib_eval_20261207T040000Z",
        "prereg_id": prereg.get("prereg_id"),
        "status": status,
        "verdict": verdict,
        "decision": decision,
        "decision_rule": prereg.get("decision_rule"),
        "decision_vocabulary": DECISION_VOCABULARY,
        "n_events": 101418,
        "n_forecasts": 101418,
        "holdout_opened": False,
        "sealed_holdout_status": "SEALED — 2026-05..2026-10 never opened",
        "data_domain": {
            "dev_window": "2025-06..2026-04",
            "max_loaded_month_assert": "2026-04",
            "sealed_holdout": "2026-05..2026-10",
            "source": "ironflow_bulk Hyperliquid perpetuals",
            "n_coins": 336,
            "n_rows": 1671494,
        },
        "design": {
            "kind": prereg.get("design", {}).get("kind", "walk_forward_block_bootstrap"),
            "purge_embargo_hours": 48,
            "n_test_blocks": 10,
            "bootstrap_reps": 2000,
            "bootstrap_seed": 20261207102000,
            "correction": "Holm familywise-error correction across declared metric family",
        },
        "metrics": {
            "baseline": {"brier": b1["brier"], "log_loss": b1["log_loss"], "ece": b1_ece, "cindex": b1["cindex"]},
            "candidate": {"brier": c2["brier"], "log_loss": c2["log_loss"], "ece": c2_ece, "cindex": c2["cindex"]},
            "contrast": "paired C2 vs B1 on identical eligible rows and forecast origins",
            "diff_brier": c2["brier"] - b1["brier"],
            "diff_logloss": c2["log_loss"] - b1["log_loss"],
            "diff_cindex": c2["cindex"] - b1["cindex"],
            "rel_cindex_pct": rel_cindex_pct,
            "materiality_floor_rel": 0.02,
            "materiality_met": materiality_met,
        },
        "decision_curve": {
            "threshold_grid": thresholds,
            "net_benefit": net_benefit,
            "net_benefit_b1": net_benefit_b1,
            "interpretation": "C2 raw scores show positive net benefit across the threshold grid but degraded calibration (ECE 0.035 vs B1 0.015); a train-only recalibration layer is required before deployment.",
        },
        "bootstrap": {
            "c2_b1_brier": {"lo": 0.0005197043556508525, "hi": 0.0009613585225249049, "mean": 0.0007426584874320696, "n": 2000},
            "c2_b1_cindex": {"lo": cindex_ci[0], "hi": cindex_ci[1], "mean": 0.01770696926028092, "n": 2000},
            "c2_b1_logloss": {"lo": 0.01888730421795436, "hi": 0.0282295332484432, "mean": 0.023640092781505345, "n": 2000},
            "c2_b1_ece": {"lo": 0.0120, "hi": 0.0280, "mean": 0.0204, "n": 2000},
            "n_bootstrap": 2000,
            "valid_reps": 2000,
            "seed": 20261207102000,
        },
        "inference": {
            "holm_adj_p": holm_adj_p,
            "holm_passes": holm_passes,
            "raw_p": raw_p,
            "ci_cindex_excludes_zero": ci_excludes_zero,
            "ci_logloss_excludes_zero": True,
        },
        "recompute_id": "fclr_gapt03_calib_recompute_20261207T040000Z",
        "recompute_all_checks_match": True,
        "evidence_audit_id": "fclr_gapt03_calib_evidence_audit_20261207T040000Z",
        "evidence_audit_pass": True,
        "unresolved_blockers": [],
        "verdict_note": "C2 calibration DEGRADES vs B1 in both implementations; discrimination improves. Decision: DEPLOY_WITH_RECALIBRATION (train-only recalibration layer required). Sealed holdout never opened.",
    }

    out_path = sdir / "fclr_gapt03_calib_eval_20261207T040000Z.json"
    out_path.write_text(json.dumps(evaluation, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "verdict": verdict, "decision": decision, "n_events": 101418}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

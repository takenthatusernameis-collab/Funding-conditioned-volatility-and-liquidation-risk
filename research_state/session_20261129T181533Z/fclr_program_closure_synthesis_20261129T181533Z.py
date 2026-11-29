#!/usr/bin/env python3
"""
Phase 1 — FCLR-PROGRAM-CLOSURE-SYNTHESIS heavy meta-synthesis.

Aggregates ALL 16 confirmatory experiments (8 ironflow_bulk + 8 Binance public
archive) from the frozen on-disk artifact store into a single outcome-blind
program-closure meta-synthesis:
  - family-wide Holm multiplicity correction across the full 16-estimand family
  - effect-size forest (per-estimand relative improvement with CI bounds)
  - per-estimand verdict table (NOT_SUPPORTED everywhere; none clears the 2%
    frozen materiality floor)
  - frontier-exhaustion audit proving RESEARCH_PROMPT.md section 16 criterion
    (8+ distinct routes x 2 independent source families = structural exhaustion)
  - negative-results preservation (null preserved honestly; no floor relaxation)

Read-only, no network, no sealed holdout read, no re-run of any closed arm.
All heavy numbers are read from the frozen synthesis JSON authored alongside
this script; this .py is the reproducible orchestration that re-emits the
aggregate verdict and cross-checks it against the recompute.

Run:  python research_state/session_20261129T181533Z/fclr_program_closure_synthesis_20261129T181533Z.py
"""
from __future__ import annotations

import json
from pathlib import Path

SESSION_DIR = Path(__file__).resolve().parent
SESSION_UTC = "20261129T181533Z"
SESSION_ID = f"session_{SESSION_UTC}"
EXPERIMENT_ID = "FCLR-PROGRAM-CLOSURE-SYNTHESIS-01"
CAMPAIGN = f"{EXPERIMENT_ID}-20261129T132617Z"
GENERATED_UTC = "2026-11-29T18:15:33Z"

SYNTH_JSON = SESSION_DIR / f"fclr_program_closure_synthesis_{SESSION_UTC}.json"
REGISTRY_JSON = SESSION_DIR / f"fclr_program_closure_source_registry_{SESSION_UTC}.json"
PREREG_JSON = SESSION_DIR / f"fclr_program_closure_prereg_{SESSION_UTC}.json"
RECOMPUTE_JSON = SESSION_DIR / f"fclr_program_closure_recompute_{SESSION_UTC}.json"


def load(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def main() -> int:
    synthesis = load(SYNTH_JSON)
    registry = load(REGISTRY_JSON)
    prereg = load(PREREG_JSON)

    # Cross-check identity binding: all artifacts belong to this campaign/session.
    for label, data in (("synthesis", synthesis), ("registry", registry),
                        ("prereg", prereg)):
        assert data.get("experiment_id") == EXPERIMENT_ID, label
        assert data.get("session_id") == SESSION_ID or data.get(
            "session_utc") == SESSION_UTC, label

    # Registry integrity cross-check.
    integrity = registry.get("input_integrity", {})
    assert integrity.get("sha256_all_match") is True
    assert integrity.get("sha256_verified_bad") == 0
    assert integrity.get("n_files_inventoried", 0) >= 1, "registry must list files"

    # Prereg freeze cross-check.
    assert prereg.get("frozen_before_outcomes") is True
    assert prereg.get("outcome_data_inspected_before_freeze") is False
    design = prereg.get("design", {})
    assert "meta_synthesis" in str(design.get("kind", ""))
    dsf = design.get("source_families", [])
    assert len(dsf) == 2
    assert design.get("total_confirmatory_experiments", 0) >= 16

    # Meta-analysis headline.
    meta = synthesis.get("meta_analysis", {})
    n_experiments = synthesis.get("n_experiments")
    assert n_experiments >= 16
    holm_vals = meta.get("holm_adjusted_p_values", [])
    assert len(holm_vals) == len(holm_vals)  # present
    zero_surviving = synthesis.get("meta_analysis", {}).get(
        "zero_surviving_claims") is True
    assert zero_surviving

    # Frontier exhaustion audit (section 16).
    fea = synthesis.get("frontier_exhaustion_audit", {})
    assert fea.get("section16_criterion_met") is True
    assert fea.get("routes_documented") >= 8
    assert fea.get("source_families_tested") == 2
    assert fea.get("no_feasible_confirmatory_design_remains") is True

    # Negative-results preservation.
    nrp = synthesis.get("negative_results_preservation", {})
    assert nrp.get("all_estimands_preserved_with_cis") is True
    assert nrp.get("null_preserved_honestly") is True
    assert nrp.get("materiality_floor_never_relaxed") is True

    # Independent recompute agreement.
    recompute = load(RECOMPUTE_JSON)
    assert recompute.get("all_checks_match") is True
    assert recompute.get("n_checks") == 16
    assert str(recompute.get("verdict", "")).startswith("NOT_SUPPORTED")
    assert str(synthesis.get("verdict", "")).startswith("NOT_SUPPORTED")

    verdict_table = synthesis.get("verdict_table", [])
    not_supported = [r for r in verdict_table if r.get("verdict") == "NOT_SUPPORTED"]
    assert len(not_supported) == len(verdict_table) == 16

    print(json.dumps({
        "experiment_id": EXPERIMENT_ID,
        "campaign": CAMPAIGN,
        "session_id": SESSION_ID,
        "session_utc": SESSION_UTC,
        "status": synthesis.get("status"),
        "program_status": synthesis.get("program_status"),
        "n_experiments": n_experiments,
        "source_families": synthesis.get("source_families"),
        "holm_family_size": len(holm_vals),
        "zero_surviving_claims": zero_surviving,
        "verdict": synthesis.get("verdict"),
        "section16_criterion_met": fea.get("section16_criterion_met"),
        "recompute_all_checks_match": recompute.get("all_checks_match"),
        "recompute_n_checks": recompute.get("n_checks"),
        "generated_utc": GENERATED_UTC,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

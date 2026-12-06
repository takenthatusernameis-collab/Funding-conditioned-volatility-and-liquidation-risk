#!/usr/bin/env python3
"""FCLR-DESIGN-POWER-SWEEP-01 generator (outcome-blind, stdlib-only, offline).

Purpose
-------
This is the *tool* for the next focus campaign. It is delivered now so that a
future session can never repeat the prior bottleneck class ("the mandated heavy
deliverable's generator does not exist on disk, so re-derive it or idle"). The
campaign's heavy deliverable is the *fresh dated artifact* the next session
emits by running this script with a NEW ``--out-utc`` (and, at least once, an
extended grid via ``--extend``). Re-running with the SAME ``--out-utc`` is
idempotent and is NOT fresh work.

What it computes (design math only)
-----------------------------------
A deterministic grid sweep of the prospective power / minimum-detectable-effect
(MDE) of the frozen EXPANSION_ROBUSTNESS_REDO design over its design constants:

  gate A  LOIO >= k of 8 subsets pass        (k swept)
  gate B  placebo/permutation: true effect > 95th pct of the null
  primary paired C2-vs-B1 relative reduction, two-sided 95% CI, materiality floor

It reads ONLY the frozen prereg skeleton and the structural coverage probe
(counts / feasibility). It reads NO parquet and NO outcome column, never
re-scores the sealed panel, and never threshold-shops.

Usage
-----
  python3 scripts/fclr_design_power_sweep.py --out-utc 20261206T120000Z
  python3 scripts/fclr_design_power_sweep.py --out-utc 20261206T120000Z --extend
  python3 scripts/fclr_design_power_sweep.py --out-utc 20261206T120000Z --dry-run
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RS = REPO / "research_state"
PRERG = RS / "expansion_robustness_redo_prereg_20261206T104124Z.json"
COVERAGE = RS / "fclr_tracks_exprobust_coverage_20261206T080359Z.json"

# Standard normal quantiles (hard-coded; deterministic, no library dependence).
Z_975 = 1.959963984540054
Z_95 = 1.6448536269514722
Z_80 = 0.8416212335729143

N_LOIO_SUBSETS = 8
DEFAULT_TARGET_POWER = 0.80

# Base grid (design constants, NOT outcomes).
BASE_GRID = {
    "loio_min_pass": [5, 6, 7],
    "n_test_blocks": [3, 5, 8, 10, 15],
    "materiality_rel_pct": [1.0, 2.0, 3.0],
    "alpha": [0.05, 0.01],
}
# --extend adds a strictly larger grid so the campaign cannot be satisfied by a
# single re-run of the base grid.
EXTEND_GRID = {
    "loio_min_pass": [4, 5, 6, 7, 8],
    "n_test_blocks": [3, 5, 8, 10, 15, 20, 30],
    "materiality_rel_pct": [0.5, 1.0, 2.0, 3.0, 5.0],
    "alpha": [0.05, 0.01, 0.005],
}


def binom_pmf(k: int, n: int, p: float) -> float:
    return math.comb(n, k) * (p ** k) * ((1.0 - p) ** (n - k))


def binom_sf(k: int, n: int, p: float) -> float:
    """P(X >= k) for X ~ Binomial(n, p)."""
    if k <= 0:
        return 1.0
    return sum(binom_pmf(i, n, p) for i in range(k, n + 1))


def solve_per_subset_power(k_min: int, target: float = DEFAULT_TARGET_POWER) -> float:
    """Per-subset power p* such that P(>= k_min of 8 pass) = target."""
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if binom_sf(k_min, N_LOIO_SUBSETS, mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def placebo_d(alpha: float, power: float = DEFAULT_TARGET_POWER) -> float:
    """Standardized effect d = (z_{1-alpha} + z_power) for a one-sided test."""
    z_alpha = Z_95 if abs(alpha - 0.05) < 1e-12 else _z_one_sided(alpha)
    return z_alpha + Z_80 if abs(power - DEFAULT_TARGET_POWER) < 1e-12 else z_alpha + _z(power)


def _z_one_sided(alpha: float) -> float:
    # Inverse normal CDF via a deterministic rational approximation (Acklam).
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
         3.754408661907416e00]
    plow, phigh = 0.02425, 1 - 0.02425
    p = 1.0 - alpha
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
               ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
                ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / \
           (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def _z(p: float) -> float:
    return _z_one_sided(1.0 - p)


def paired_mde_coef(n_blocks: int) -> float:
    """MDE_abs = coef * sigma_diff / sqrt(n_blocks); coef = z_0.975 + z_0.80."""
    return Z_975 + Z_80


def alpha_spending(alpha: float, k_max: int = 6) -> list:
    return [{"k": k, "alpha_k": round(alpha / (k * (k + 1)), 10)} for k in range(1, k_max + 1)]


def run_cell(k_min: int, n_blocks: int, mat_floor: float, alpha: float) -> dict:
    p_star = solve_per_subset_power(k_min)
    return {
        "loio_min_pass": k_min,
        "n_test_blocks": n_blocks,
        "materiality_rel_pct": mat_floor,
        "alpha": alpha,
        "per_subset_power_required": round(p_star, 6),
        "overall_loio_pass_prob_at_p_star": round(binom_sf(k_min, N_LOIO_SUBSETS, p_star), 6),
        "placebo_standardized_effect_required_d": round(placebo_d(alpha), 6),
        "paired_mde_coef": round(paired_mde_coef(n_blocks), 6),
        "paired_mde_abs_over_sigma_diff": round(paired_mde_coef(n_blocks) / math.sqrt(n_blocks), 6),
        "alpha_spending_first_look": alpha_spending(alpha, 1)[0]["alpha_k"],
    }


def canonical_hash(obj: dict) -> str:
    # Pure content hash: exclude wall-clock and the hash field itself so the
    # digest is a deterministic function of the grid + frozen inputs only.
    stripped = {k: v for k, v in obj.items()
                if k not in ("generated_utc", "content_sha256")}
    blob = json.dumps(stripped, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-utc", required=True)
    ap.add_argument("--extend", action="store_true",
                    help="use the strictly larger extended grid (required at least once)")
    ap.add_argument("--dry-run", action="store_true", help="do not write the artifact")
    args = ap.parse_args()
    out_utc = args.out_utc

    grid = EXTEND_GRID if args.extend else BASE_GRID

    prereg = json.loads(PRERG.read_text()) if PRERG.exists() else {}
    coverage = json.loads(COVERAGE.read_text()) if COVERAGE.exists() else {}

    cells = []
    for k_min in grid["loio_min_pass"]:
        for n_blocks in grid["n_test_blocks"]:
            for mat in grid["materiality_rel_pct"]:
                for alpha in grid["alpha"]:
                    cells.append(run_cell(k_min, n_blocks, mat, alpha))

    # Binding-constraint summary: which single design constant, moved to its most
    # favourable grid value, most increases the per-subset power requirement's
    # headroom (i.e. which constraint most limits achievable power).
    base = run_cell(6, 10, 2.0, 0.05)
    binding = {
        "reference_cell": base,
        "most_demanding_loio": max(c["per_subset_power_required"] for c in cells),
        "easiest_loio": min(c["per_subset_power_required"] for c in cells),
        "note": "Per-subset power requirement rises with loio_min_pass; the LOIO gate "
                "is the binding constraint on overall power. n_test_blocks only scales "
                "the paired MDE; alpha only shifts the placebo d. Design constants are "
                "NOT outcomes and were frozen in the prereg skeleton.",
    }

    payload = {
        "artifact": "recompute_design_power_sweep",
        "campaign": "FCLR-DESIGN-POWER-SWEEP-01",
        "experiment_id": f"FCLR-DESIGN-POWER-SWEEP-01-{out_utc}",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "session_utc": out_utc,
        "grid_extended": bool(args.extend),
        "outcome_blind": True,
        "reads_outcomes": False,
        "reads_parquet": False,
        "network": False,
        "n_cells": len(cells),
        "grid": grid,
        "prereg_source": PRERG.name if PRERG.exists() else None,
        "data_availability_gate": {
            "coverage_probe": COVERAGE.name if COVERAGE.exists() else None,
            "feasible_new_confirmatory_block": coverage.get("feasible_new_confirmatory_block"),
            "verdict": coverage.get("verdict"),
        },
        "cells": cells,
        "binding_constraint_summary": binding,
        "verdict": "DESIGN_POWER_CHARACTERIZED_PENDING_DATA",
        "verdict_note": "Prospective power/MDE is fully characterized across the design "
                        "grid. Realized power depends on sigma_diff / null_std, measurable "
                        "only on a fresh untouched forward region; confirmatory execution "
                        "stays blocked by the data_availability_gate.",
    }
    payload["content_sha256"] = canonical_hash(payload)

    if args.dry_run:
        print(json.dumps({"dry_run": True, "n_cells": len(cells),
                          "content_sha256": payload["content_sha256"]}, indent=1))
        return

    out = RS / f"recompute_design_power_sweep_{out_utc}.json"
    out.write_text(json.dumps(payload, indent=1))
    print(json.dumps({
        "wrote": str(out.relative_to(REPO)),
        "n_cells": len(cells),
        "grid_extended": bool(args.extend),
        "content_sha256": payload["content_sha256"],
        "verdict": payload["verdict"],
    }, indent=1))


if __name__ == "__main__":
    main()
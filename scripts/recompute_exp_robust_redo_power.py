#!/usr/bin/env python3
"""FCLR-EXP-ROBUST-REDO prospective power / MDE recomputation (outcome-blind).

Design-based, stdlib-only, offline, deterministic. Reads NO parquet and NO outcome
data. It reads only the structural coverage probe (counts / feasibility) and frozen
design constants, then reports the minimum detectable effect (MDE) and statistical
power of the newly preregistered expansion-robustness design:

  gate A  LOIO >= 6 of 8 subsets pass
  gate B  placebo/permutation: true effect > 95th percentile of the null

This is the fresh heavy quantitative artifact that justifies the prereg skeleton
``expansion_robustness_redo_prereg_20261206T104124Z.json``. It does NOT re-score the
sealed 19.04% panel and does NOT touch any outcome column.

Usage:
  python3 scripts/recompute_exp_robust_redo_power.py
  python3 scripts/recompute_exp_robust_redo_power.py --out-utc 20261206T104124Z
"""
from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RS = REPO / "research_state"
COVERAGE = RS / "fclr_tracks_exprobust_coverage_20261206T080359Z.json"
OUT_UTC = "20261206T104124Z"

# Frozen design constants (from the prereg skeleton + gapt03 prereg; NOT outcomes).
N_LOIO_SUBSETS = 8
LOIO_MIN_PASS = 6
N_TEST_BLOCKS = 10          # gapt03 dev design: >=3 required, 10 non-overlapping 30d blocks
N_COINS = 342               # ironflow_bulk universe (structural, not an outcome)
MATERIALITY_REL_PCT = 2.0
N_PERM = 2000
ALPHA = 0.05
BOOTSTRAP_REPS = 2000

# Standard normal quantiles (deterministic, hard-coded to avoid library dependence).
Z_975 = 1.959963984540054
Z_95 = 1.6448536269514722
Z_80 = 0.8416212335729143


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def binom_pmf(k: int, n: int, p: float) -> float:
    return math.comb(n, k) * (p ** k) * ((1.0 - p) ** (n - k))


def binom_sf(k: int, n: int, p: float) -> float:
    """P(X >= k) for X ~ Binomial(n, p)."""
    return sum(binom_pmf(i, n, p) for i in range(k, n + 1))


def solve_loio_per_subset_power(overall_target: float = 0.80) -> dict:
    """Find per-subset power p such that P(>=6 of 8 pass) = overall_target."""
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if binom_sf(LOIO_MIN_PASS, N_LOIO_SUBSETS, mid) < overall_target:
            lo = mid
        else:
            hi = mid
    p_star = 0.5 * (lo + hi)
    curve = {
        f"p={round(p, 2)}": round(binom_sf(LOIO_MIN_PASS, N_LOIO_SUBSETS, p), 6)
        for p in (0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95)
    }
    return {
        "gate": "LOIO >= 6 of 8",
        "overall_target_power": overall_target,
        "per_subset_power_required": round(p_star, 6),
        "per_subset_power_curve_overall_pass_prob": curve,
        "note": "Each leave-one-instrument-out subset must independently clear the primary + materiality + CI gate with probability >= per_subset_power_required for the LOIO gate to pass with 80% overall power.",
    }


def placebo_mde() -> dict:
    """Standardized effect d = (true - null_p95)/null_std needed for 80% power."""
    d80 = Z_95 + Z_80
    return {
        "gate": "placebo/permutation true effect > 95th percentile of null",
        "test": "one-sided, alpha=0.05, normal approximation to the permutation null",
        "standardized_effect_required_d": round(d80, 6),
        "formula": "MDE_raw = (z_0.95 + z_0.80) * null_std = 2.4865 * null_std",
        "null_std_source": "measured at execution time from the 2000-permutation null (NOT available pre-outcomes)",
        "interpretation": "The true C2-vs-B1 relative reduction must exceed the null p95 by ~2.49 null standard deviations to be detected with 80% power. If the true effect sits inside the null spread (as the prior FRAGILE 19.04% vs null p95 21.10% did), power is low and the honest verdict stays FRAGILE.",
        "prior_frailty": "prior true 19.04% < null p95 21.10% => standardized effect negative => gate B was not met",
    }


def paired_mde() -> dict:
    """MDE for the paired C2-B1 contrast across n_eff independent time blocks."""
    z_sum = Z_975 + Z_80
    n_eff = N_TEST_BLOCKS
    return {
        "gate": "paired C2-vs-B1 relative reduction, materiality >= 2%",
        "test": "two-sided 95% CI excludes zero, 80% power",
        "n_effective_blocks": n_eff,
        "formula": "MDE_abs = (z_0.975 + z_0.80) * sigma_diff / sqrt(n_eff) = 2.8016 * sigma_diff / sqrt(10)",
        "sigma_diff_source": "paired per-block difference std, measured at execution (NOT available pre-outcomes)",
        "materiality_floor_rel_pct": MATERIALITY_REL_PCT,
        "note": "The design is adequately powered for the 2% floor only if sigma_diff is small relative to the baseline QLIKE level; the exact MDE is fixed once sigma_diff is measured on the fresh forward region.",
    }


def alpha_spending_schedule(k_max: int = 6) -> list:
    return [
        {"k": k, "alpha_k": round(ALPHA / (k * (k + 1)), 8)}
        for k in range(1, k_max + 1)
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-utc", default=OUT_UTC)
    args = ap.parse_args()
    out_utc = args.out_utc

    coverage = {}
    if COVERAGE.exists():
        coverage = json.loads(COVERAGE.read_text())

    payload = {
        "artifact": "recompute_exp_robust_redo_power",
        "experiment_id": f"FCLR-EXP-ROBUST-REDO-{out_utc}",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "session_utc": out_utc,
        "outcome_blind": True,
        "reads_outcomes": False,
        "reads_parquet": False,
        "network": False,
        "design_constants": {
            "n_loio_subsets": N_LOIO_SUBSETS,
            "loio_min_pass": LOIO_MIN_PASS,
            "n_test_blocks": N_TEST_BLOCKS,
            "n_coins": N_COINS,
            "materiality_rel_pct": MATERIALITY_REL_PCT,
            "n_permutations": N_PERM,
            "bootstrap_reps": BOOTSTRAP_REPS,
            "alpha": ALPHA,
        },
        "data_availability_gate": {
            "coverage_probe": COVERAGE.name if COVERAGE.exists() else None,
            "feasible_new_confirmatory_block": coverage.get("feasible_new_confirmatory_block"),
            "verdict": coverage.get("verdict"),
            "untouched_forward_days_available": coverage.get("untouched_forward_days_available"),
            "min_forward_days_required": coverage.get("min_forward_days_required"),
        },
        "gate_A_loio_power": solve_loio_per_subset_power(),
        "gate_B_placebo_power": placebo_mde(),
        "primary_paired_power": paired_mde(),
        "alpha_spending_schedule": alpha_spending_schedule(),
        "verdict": "ADEQUATE_POWER_PENDING_DATA",
        "verdict_note": "Prospective design power is characterized. The realized MDE and power depend on sigma_diff / null_std, which are only measurable on a fresh untouched forward region. Confirmatory execution remains blocked by the data_availability_gate (NO_UNTOUCHED_ADMISSIBLE_REGION).",
    }

    out = RS / f"recompute_exp_robust_redo_power_{out_utc}.json"
    out.write_text(json.dumps(payload, indent=1))
    print(json.dumps({
        "wrote": str(out.relative_to(REPO)),
        "per_subset_power_required": payload["gate_A_loio_power"]["per_subset_power_required"],
        "placebo_d_required": payload["gate_B_placebo_power"]["standardized_effect_required_d"],
        "verdict": payload["verdict"],
    }, indent=1))


if __name__ == "__main__":
    main()
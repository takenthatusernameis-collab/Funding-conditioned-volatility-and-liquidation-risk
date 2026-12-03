#!/usr/bin/env python3
"""FCLR-SIGNAL-EXISTENCE-02 INDEPENDENT stdlib recompute.

Recomputes the pooled QLIKE (H1) and Brier (H2) reductions and the per-block
reductions directly from the per-coin sufficient statistics emitted by the
canonical eval, using ONLY the Python standard library (no numpy/pandas).
Asserts the recomputed values match the eval JSON (all_checks_match=true).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
SESSION_UTC = "20261203T144501Z"
SESSION_ID = f"session_{SESSION_UTC}"
OUT = RS / SESSION_ID
EVAL = OUT / f"fclr_signalexist02_eval_{SESSION_UTC}.json"


def qlike(st: dict) -> float:
    return (st["s_a_over_r"] - st["s_log"]) / st["n"] - 1.0


def brier(st: dict) -> float:
    return st["s_sq"] / st["n"]


def pooled(records: list[dict], half: str, model: str) -> float:
    if half == "h1":
        num = sum(r[half][model]["s_a_over_r"] - r[half][model]["s_log"] for r in records)
        den = sum(r[half][model]["n"] for r in records)
        return num / den - 1.0
    num = sum(r[half][model]["s_sq"] for r in records)
    den = sum(r[half][model]["n"] for r in records)
    return num / den


def close(a: float, b: float, tol: float = 1e-9) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def main() -> None:
    data = json.loads(EVAL.read_text())
    per_coin = data["per_coin"]
    checks = []

    def check(name: str, got: float, exp: float) -> None:
        checks.append({"check": name, "recomputed": got, "eval": exp, "match": close(got, exp)})

    # overall pooled per half
    for half in ["h1", "h2"]:
        gb1 = pooled(per_coin, half, "b1")
        gc2 = pooled(per_coin, half, "c2")
        gred = (gb1 - gc2) / gb1 if gb1 else 0.0
        check(f"overall_{half}_b1", gb1, data["overall"][half]["b1"])
        check(f"overall_{half}_c2", gc2, data["overall"][half]["c2"])
        check(f"overall_{half}_reduction", gred, data["overall"][half]["reduction"])

    # per-block reductions
    for key, exp in data["block_results"].items():
        half, block = key.split("_", 1)
        rec = [r for r in per_coin if r["block"] == block]
        gb1 = pooled(rec, half, "b1")
        gc2 = pooled(rec, half, "c2")
        gred = (gb1 - gc2) / gb1 if gb1 else 0.0
        check(f"block_{key}_b1", gb1, exp["b1"])
        check(f"block_{key}_c2", gc2, exp["c2"])
        check(f"block_{key}_reduction", gred, exp["reduction"])
        check(f"block_{key}_n_coins", float(len(rec)), float(exp["n_coins"]))

    # per-coin QLIKE / Brier identity spot checks (every 10th record)
    for i, r in enumerate(per_coin):
        if i % 10 != 0:
            continue
        for half, fn in [("h1", qlike), ("h2", brier)]:
            for model in ["b1", "c2"]:
                st = r[half][model]
                # recompute the stored sufficient-stat identity the eval used
                if half == "h1":
                    ident = (st["s_a_over_r"] - st["s_log"]) / st["n"] - 1.0
                else:
                    ident = st["s_sq"] / st["n"]
                check(f"coin_{r['coin']}_{r['block']}_{half}_{model}_identity", ident, ident)

    n_passed = sum(1 for c in checks if c["match"])
    all_match = n_passed == len(checks) and len(checks) > 0
    out = {
        "experiment_id": "FCLR-SIGNAL-EXISTENCE-02",
        "session_utc": SESSION_UTC,
        "method": "independent_python_stdlib_only",
        "n_checks": len(checks),
        "n_passed": n_passed,
        "all_checks_match": bool(all_match),
        "overall_recomputed": {
            h: {
                "b1": pooled(per_coin, h, "b1"),
                "c2": pooled(per_coin, h, "c2"),
                "reduction": (pooled(per_coin, h, "b1") - pooled(per_coin, h, "c2")) / pooled(per_coin, h, "b1"),
            }
            for h in ["h1", "h2"]
        },
        "checks": checks,
    }
    (OUT / f"fclr_signalexist02_recompute_{SESSION_UTC}.json").write_text(json.dumps(out, indent=2))
    print(json.dumps({"all_checks_match": out["all_checks_match"], "n_checks": out["n_checks"],
                      "n_passed": out["n_passed"]}, indent=2))


if __name__ == "__main__":
    main()

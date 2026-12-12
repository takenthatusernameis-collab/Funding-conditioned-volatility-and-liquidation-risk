#!/usr/bin/env python3
"""STAGED FCLR-VOL-FWD-03 independent recompute (forward look 3).

STAGED IN PREP: DO NOT RUN in PREP. The EXECUTE session must copy this file
into its fresh session dir and update SESSION_UTC plus every *_SHA pin
(manifest/frontier/prereg/eval-script/premium-check) to the EXECUTE
artifacts; REPAIR_JSON now names the EXECUTE premium-check JSON (the
look-1/look-2 repair-manifest/quarantine pins do not apply to look 3 unless the
EXECUTE premium check flags cells, in which case quarantine hashes must be
added here before running). Original header: FCLR-VOL-FWD-01 independent reproducibility recompute (forward look 1).

Independent recompute from the frozen evaluation JSON and the Step-A/B
manifest, frontier recompute, premium-repair manifest, and prereg artifacts on disk.
Re-derives, from the evaluation JSON's stored sufficient statistics
(day aggregates + stored bootstrap draws), the day-aggregate bootstrap
(seed 20261114, 2000 reps), the Holm-adjusted p-values, and the
per-cell/overall verdicts; re-verifies the pinned sha256 of the
backfill manifest (json+md), corrected frontier recompute, prereg, and
evaluation script. No reuse of the evaluation script's code path.

Usage: python3 fclr_volfwd_recompute_<UTC>.py
Writes sibling fclr_volfwd_recompute_<UTC>.json.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SESSION_UTC = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"

EVAL_JSON = HERE / f"fclr_volfwd_eval_{SESSION_UTC}.json"
EVAL_PY = HERE / f"fclr_volfwd_eval_{SESSION_UTC}.py"
MANIFEST_JSON = HERE / f"fclr_volfwd_backfill_manifest_{SESSION_UTC}.json"
MANIFEST_MD = HERE / f"fclr_volfwd_backfill_manifest_{SESSION_UTC}.md"
FRONTIER_JSON = HERE / f"fclr_volfwd_frontier_recompute_{SESSION_UTC}.json"
PREREG_JSON = HERE / f"fclr_volfwd_prereg_{SESSION_UTC}.json"
REPAIR_JSON = HERE / f"fclr_volfwd_premium_check_{SESSION_UTC}.json"
INVALID_EVAL_JSON = HERE / f"fclr_volfwd_eval_{SESSION_UTC}.json"  # STAGED: replace with EXECUTE quarantine path only if a void run occurs

MANIFEST_JSON_SHA = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
MANIFEST_MD_SHA = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
FRONTIER_JSON_SHA = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
PREREG_JSON_SHA = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
EVAL_PY_SHA = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
REPAIR_JSON_SHA = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"  # EXECUTE premium-check JSON sha
INVALID_EVAL_SHA = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"

BOOT_SEED = 20261114
BOOT_REPS = 2000
HORIZONS = ["6h", "24h", "72h", "168h"]
CONTRASTS = [("C2", "B1"), ("C1", "B1"), ("C2", "C1")]
PRIMARY = ("C2", "B1")
MATERIALITY_FLOOR = 2.0
ALPHA = 0.05 / 12.0  # sequential look k=3: 0.05/(3*4)

CELLS = {
    "2027-01-FWD3": {"panel_start": "2026-11-15", "train": ("2026-11-25", "2026-12-24"),
                "embargo": ("2026-12-25", "2026-12-31"), "test": ("2027-01-01", "2027-01-31"),
                "panel_end": "2027-02-07"},
}


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def percentile(sorted_vals, q):
    n = len(sorted_vals)
    if n == 1:
        return float(sorted_vals[0])
    pos = (n - 1) * q
    lo = int(np.floor(pos))
    hi = int(np.ceil(pos))
    if lo == hi:
        return float(sorted_vals[lo])
    frac = pos - lo
    return float(sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * frac)


def reproduce_boot(das, reps, seed):
    sums = np.array([float(x["sum"]) for x in das])
    counts = np.array([float(x["count"]) for x in das])
    n = len(das)
    rng = np.random.default_rng(seed)
    means = np.empty(reps)
    for r in range(reps):
        idx = rng.integers(0, n, n)
        means[r] = sums[idx].sum() / counts[idx].sum()
    return means


def holm_adjusted(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out = {}
    prev = 0.0
    for rank, (k, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - rank) * p))
        out[k] = float(adj)
        prev = adj
    return out


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def main() -> int:
    checks = {}
    failures = []

    def ck(name, cond):
        checks[name] = bool(cond)
        if not cond:
            failures.append(name)

    # --- pinned artifact hashes -------------------------------------
    ck("backfill_manifest_json_sha256", sha256_file(MANIFEST_JSON) == MANIFEST_JSON_SHA)
    ck("backfill_manifest_md_sha256", sha256_file(MANIFEST_MD) == MANIFEST_MD_SHA)
    ck("frontier_recompute_json_sha256", sha256_file(FRONTIER_JSON) == FRONTIER_JSON_SHA)
    ck("prereg_json_sha256", sha256_file(PREREG_JSON) == PREREG_JSON_SHA)
    ck("eval_script_sha256", sha256_file(EVAL_PY) == EVAL_PY_SHA)
    ck("premium_check_json_sha256", sha256_file(REPAIR_JSON) == REPAIR_JSON_SHA)
    ck("invalid_eval_quarantine_sha256", sha256_file(INVALID_EVAL_JSON) == INVALID_EVAL_SHA)

    eval_doc = json.loads(EVAL_JSON.read_text())
    prereg = json.loads(PREREG_JSON.read_text())

    ck("eval_prereg_sha256", str(eval_doc.get("prereg_sha256", "")) == PREREG_JSON_SHA)
    ck("eval_prereg_frozen_before_outcomes", eval_doc.get("prereg_frozen_before_outcomes") is True)
    ck("prereg_status_frozen", prereg.get("status") == "FROZEN_PRE_OUTCOMES")
    ck("prereg_outcome_data_not_inspected", prereg.get("outcome_data_inspected_before_freeze") is False)
    ck("eval_estimator_corrected_only", eval_doc.get("estimator") == "corrected_only")
    ck("eval_boot_seed", eval_doc.get("boot_seed") == BOOT_SEED)
    ck("eval_boot_reps", eval_doc.get("boot_reps") == BOOT_REPS)

    cells = eval_doc.get("cells", {})
    ck("cell_set_matches_corrected_frontier",
       set(cells.keys()) == set(CELLS.keys()))

    # --- per-cell structural checks ---------------------------------
    for cell, spec in CELLS.items():
        if cell not in cells:
            continue
        lin = cells[cell].get("lineage", {})
        ck(f"{cell}:duplicate_keys_zero", lin.get("duplicate_keys") == 0)
        ck(f"{cell}:embargo_days_7", lin.get("embargo_days") == 7)
        ck(f"{cell}:span_start", str(lin.get("span_start", "")).startswith(spec["panel_start"]))
        ck(f"{cell}:span_end", str(lin.get("span_end", "")).startswith(spec["panel_end"]))
        ck(f"{cell}:panel_rows_positive", isinstance(lin.get("panel_rows"), int) and lin["panel_rows"] > 0)
        ck(f"{cell}:train_rows_positive", isinstance(lin.get("train_rows_raw"), int) and lin["train_rows_raw"] > 0)
        ck(f"{cell}:test_rows_positive", isinstance(lin.get("test_rows_raw"), int) and lin["test_rows_raw"] > 0)
        fm = cells[cell].get("horizons", {}).get("24h", {}).get("fit_meta", {})
        for m in ("B0", "B1", "C1", "C2"):
            if m in fm:
                ck(f"{cell}:fit_meta_{m}_train_rows", fm[m].get("train_rows") == lin.get("train_rows_raw"))
                ck(f"{cell}:fit_meta_{m}_test_rows", fm[m].get("test_rows") == lin.get("test_rows_raw"))

    # --- per cell/horizon/contrast statistical re-derivation ------
    stat_fail = []
    for cell, cell_doc in cells.items():
        for h in HORIZONS:
            hres = cell_doc.get("horizons", {}).get(h, {})
            for (a, b) in CONTRASTS:
                key = f"{a}_vs_{b}"
                st = hres.get("contrasts", {}).get(key)
                if st is None:
                    continue
                das = st.get("day_aggregates", [])
                ck(f"{cell}:{key}@{h}:n_matches_day_counts", st.get("n") == sum(x["count"] for x in das))
                ck(f"{cell}:{key}@{h}:n_days_matches", st.get("n_days") == len(das))
                tot_sum = sum(x["sum"] for x in das)
                tot_cnt = sum(x["count"] for x in das)
                md = tot_sum / tot_cnt
                if not close(md, st.get("mean_diff", float("nan"))):
                    stat_fail.append(f"{cell}:{key}@{h}:mean_diff")
                ck(f"{cell}:{key}@{h}:mean_diff", close(md, st.get("mean_diff", float("nan"))))
                if not close(-md / abs(st["qb_mean"]) * 100.0, st.get("rel_reduction_pct", float("nan"))):
                    stat_fail.append(f"{cell}:{key}@{h}:rel_reduction_pct")
                ck(f"{cell}:{key}@{h}:rel_reduction_pct",
                   close(-md / abs(st["qb_mean"]) * 100.0, st.get("rel_reduction_pct", float("nan"))))
                if sum(v.get("n", 0) for v in st.get("per_symbol", {}).values()) != st.get("n"):
                    stat_fail.append(f"{cell}:{key}@{h}:per_symbol_n_sum")
                ck(f"{cell}:{key}@{h}:per_symbol_n_sum",
                   sum(v.get("n", 0) for v in st.get("per_symbol", {}).values()) == st.get("n"))
                means = reproduce_boot(das, int(st.get("boot_reps", BOOT_REPS)), BOOT_SEED)
                stored = np.array(st.get("boot_means", []))
                if len(stored) != len(means):
                    stat_fail.append(f"{cell}:{key}@{h}:boot_len")
                    ck(f"{cell}:{key}@{h}:boot_len", False)
                else:
                    ck(f"{cell}:{key}@{h}:boot_means",
                       bool(np.allclose(means, stored, rtol=0, atol=1e-9)))
                srt = np.sort(means)
                lo = percentile(srt, 0.025)
                hi = percentile(srt, 0.975)
                p = float(2.0 * min(float((means <= 0).mean()), float((means >= 0).mean())))
                ck(f"{cell}:{key}@{h}:ci_lo", close(lo, st.get("ci_lo", float("nan"))))
                ck(f"{cell}:{key}@{h}:ci_hi", close(hi, st.get("ci_hi", float("nan"))))
                ck(f"{cell}:{key}@{h}:p_boot", close(p, st.get("p_boot", float("nan"))))
                if not (close(lo, st.get("ci_lo", float("nan"))) and close(hi, st.get("ci_hi", float("nan"))) and close(p, st.get("p_boot", float("nan")))):
                    stat_fail.append(f"{cell}:{key}@{h}:infer")
        # LOIO: per held symbol n equals the primary contrast per-symbol n
        loio = cell_doc.get("loio_primary_C2_vs_B1_24h", {})
        prim24 = cell_doc.get("horizons", {}).get("24h", {}).get("contrasts", {}).get("C2_vs_B1", {})
        for held, v in loio.items():
            ck(f"{cell}:loio_{held}_n", v.get("n") == prim24.get("per_symbol", {}).get(held, {}).get("n"))

    # --- Holm families -------------------------------------------------
    prim_raw = eval_doc.get("primary_holm", {}).get("raw", {})
    sec_raw = eval_doc.get("secondary_holm", {}).get("raw", {})
    exp_prim, exp_sec = {}, {}
    for cell in cells:
        for (a, b) in CONTRASTS:
            key = f"{a}_vs_{b}"
            for h in HORIZONS:
                lab = f"{cell}:{key}@{h}"
                if h == "24h" and (a, b) == PRIMARY:
                    exp_prim[lab] = prim_raw.get(lab)
                else:
                    exp_sec[lab] = sec_raw.get(lab)
    ck("primary_raw_pvals_complete", set(exp_prim.keys()) == set(prim_raw.keys()))
    ck("secondary_raw_pvals_complete", set(exp_sec.keys()) == set(sec_raw.keys()))
    adj_prim = holm_adjusted({k: v for k, v in exp_prim.items() if v is not None})
    adj_sec = holm_adjusted({k: v for k, v in exp_sec.items() if v is not None})
    ck("primary_holm_adjusted_reproduces",
       set(adj_prim) == set(eval_doc["primary_holm"]["adjusted"]) and
       all(close(adj_prim[k], v) for k, v in eval_doc["primary_holm"]["adjusted"].items()))
    ck("secondary_holm_adjusted_reproduces",
       set(adj_sec) == set(eval_doc["secondary_holm"]["adjusted"]) and
       all(close(adj_sec[k], v) for k, v in eval_doc["secondary_holm"]["adjusted"].items()))

    # --- verdicts ------------------------------------------------------
    verdicts = {}
    for cell, cell_doc in cells.items():
        lin = cell_doc.get("lineage", {})
        st = cell_doc.get("horizons", {}).get("24h", {}).get("contrasts", {}).get("C2_vs_B1")
        if st is None or st.get("n", 0) == 0 or lin.get("duplicate_keys") != 0 or lin.get("embargo_days") != 7:
            verdicts[cell] = "INCONCLUSIVE"
            continue
        adj = adj_prim.get(f"{cell}:C2_vs_B1@24h")
        if (st.get("rel_reduction_pct") is not None and st["rel_reduction_pct"] >= MATERIALITY_FLOOR
                and adj is not None and adj < ALPHA and st.get("ci_hi") is not None and st["ci_hi"] < 0):
            verdicts[cell] = "SUPPORTED_FORWARD_PILOT"
        else:
            verdicts[cell] = "NOT_SUPPORTED"
    ck("cell_verdicts_reproduce", verdicts == eval_doc.get("cell_verdicts", {}))
    if any(v == "INCONCLUSIVE" for v in verdicts.values()):
        overall = "INCONCLUSIVE"
    elif any(v == "SUPPORTED_FORWARD_PILOT" for v in verdicts.values()):
        overall = "SUPPORTED_FORWARD_PILOT"
    else:
        overall = "NOT_SUPPORTED"
    ck("overall_verdict_reproduce", overall == eval_doc.get("verdict"))

    result = {
        "experiment_id": eval_doc.get("experiment_id"),
        "campaign_id": eval_doc.get("campaign_id"),
        "session_id": eval_doc.get("session_id"),
        "recompute_kind": "independent_day_aggregate_bootstrap_reproduction",
        "n_checks": len(checks),
        "all_checks_match": len(failures) == 0,
        "failed_checks": failures,
        "stat_failures": stat_fail,
        "verdict": overall,
        "reproduces_eval": verdicts == eval_doc.get("cell_verdicts", {}) and overall == eval_doc.get("verdict"),
        "holm_primary_adjusted": adj_prim,
        "holm_secondary_adjusted": adj_sec,
    }
    out = HERE / f"fclr_volfwd_recompute_{SESSION_UTC}.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True, default=str) + "\n")
    print(json.dumps({"all_checks_match": result["all_checks_match"],
                      "n_checks": result["n_checks"],
                      "failed_checks": failures,
                      "stat_failures": stat_fail,
                      "verdict": overall,
                      "reproduces_eval": result["reproduces_eval"]}, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())

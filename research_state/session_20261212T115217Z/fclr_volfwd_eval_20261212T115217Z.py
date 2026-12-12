#!/usr/bin/env python3
"""STAGED forward look 3 evaluation for FCLR-VOL-FWD-03 (2027-01 cell).

STAGED IN PREP (session_20261212T115217Z): DO NOT RUN in PREP. The EXECUTE
session (on/after 2027-02-08) must copy this file into its fresh session
dir and update: EXPERIMENT_ID session/campaign constants below already
name look 3; replace SESSION_ID/SESSION_UTC with the EXECUTE session,
PREREG_NAME/PREREG_SHA256 with the EXECUTE prereg (frozen pre-outcomes,
binding this PREP prereg sha256), and MANIFEST/FRONTIER sha pins with the
EXECUTE backfill/frontier artifacts. Placeholder pins below intentionally
fail the sha asserts if run unstaged. Original header: forward look 1 evaluation for FCLR-VOL-FWD-01 (2026-11 cell).

Adapted from scripts/fclr_fwd_vol_2024_disjoint_2024_06.py (loaders that
handle the nested backfill layout via _find_kline_csv) generalized per the
frozen preregistration: per-cell panels, corrected estimator only,
multi-horizon targets, per-cell slices with utc=True.

Prereg (frozen before outcomes):
  fclr_volfwd_prereg_20261212T110244Z.json (look-2 PREP template)
  sha256 2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d

Usage: python3 fclr_volfwd_eval_20261212T115217Z.py
Writes sibling .json/.md evaluation artifacts (no parquet).
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CACHE = REPO / "research_state" / "data_cache"
UTC = timezone.utc

EXPERIMENT_ID = "FCLR-VOL-FWD-03-20261212T115217Z"
SESSION_ID = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
SESSION_UTC = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
PREREG_NAME = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION.json"
PREREG_SHA256 = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
MANIFEST_JSON_SHA256 = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
FRONTIER_JSON_SHA256 = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
SEQUENTIAL_LOOK_K = 3
SEQUENTIAL_ALPHA = 0.05 / (SEQUENTIAL_LOOK_K * (SEQUENTIAL_LOOK_K + 1))

SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
EPS = 1e-12
MODEL_FEATURES = {
    "B0": ["log_rv24h"],
    "B1": ["log_rv1h", "log_rv24h", "log_rv168h"],
    "C1": ["log_rv1h", "log_rv24h", "log_rv168h", "signed_funding", "abs_fund_pct"],
    "C2": ["log_rv1h", "log_rv24h", "log_rv168h", "signed_funding", "abs_fund_pct", "premium", "ema_dist"],
}
CONTRASTS = [("C2", "B1"), ("C1", "B1"), ("C2", "C1")]
HORIZONS = [6, 24, 72, 168]
PRIMARY_HORIZON = 24
BOOT_REPS = 2000
BOOT_SEED = 20261114
CELLS = {
    "2027-01-FWD3": {"panel_start": "2026-11-15", "train": ("2026-11-25", "2026-12-24"),
                "embargo": ("2026-12-25", "2026-12-31"), "test": ("2027-01-01", "2027-01-31"),
                "panel_end": "2027-02-07"},
}


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ts(d: str, hour: int = 0) -> pd.Timestamp:
    return pd.Timestamp(f"{d}T{hour:02d}:00:00Z")


def month_dir(sym: str, ym: str) -> Path:
    return CACHE / f"{sym}_{ym.replace('-', '_')}"


def find_kline_csv(base: Path, prefix: str, ds: str, sym: str) -> Path | None:
    candidates = [
        base / f"{prefix}-{ds}" / f"{sym}-1h-{ds}.csv",
        base / f"{prefix}-{ds}" / f"{sym}-1h-{ds}" / f"{sym}-1h-{ds}.csv",
    ]
    for c in candidates:
        if c.exists():
            return c
    day_dir = base / f"{prefix}-{ds}"
    if day_dir.exists():
        hits = sorted(day_dir.glob(f"**/{sym}-1h-{ds}.csv"))
        if hits:
            return hits[0]
    return None


def read_close_csv(path: Path) -> pd.DataFrame | None:
    try:
        df = pd.read_csv(path)
    except Exception:
        return None
    if "open_time" not in df.columns or "close" not in df.columns or df.empty:
        return None
    out = pd.DataFrame({
        "ts": pd.to_datetime(df["open_time"], unit="ms", utc=True),
        "close": pd.to_numeric(df["close"], errors="coerce"),
    }).dropna()
    return out if not out.empty else None


def load_series(sym: str, prefix: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.Series:
    frames = []
    for d in pd.date_range(start.floor("D"), end.floor("D"), freq="D", tz=UTC):
        ds = d.strftime("%Y-%m-%d")
        p = find_kline_csv(month_dir(sym, ds[:7]), prefix, ds, sym)
        df = read_close_csv(p) if p else None
        if df is not None:
            frames.append(df)
    if not frames:
        return pd.Series(dtype=float, name=prefix)
    out = pd.concat(frames).drop_duplicates("ts").sort_values("ts").set_index("ts")["close"]
    return out[~out.index.duplicated()]


def load_funding(sym: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    frames = []
    for ym in sorted({d.strftime("%Y-%m") for d in pd.date_range(start.floor("D"), end.floor("D"), freq="D", tz=UTC)}):
        base = month_dir(sym, ym)
        hits = sorted(base.glob(f"**/{sym}-fundingRate-{ym}.csv")) if base.exists() else []
        p = hits[0] if hits else None
        if p is None:
            continue
        try:
            df = pd.read_csv(p, usecols=["calc_time", "last_funding_rate"])
        except Exception:
            continue
        if df.empty:
            continue
        df["ts"] = pd.to_datetime(df["calc_time"], unit="ms", utc=True).dt.floor("h")
        df["funding_rate"] = pd.to_numeric(df["last_funding_rate"], errors="coerce")
        frames.append(df[["ts", "funding_rate"]].dropna().drop_duplicates("ts").sort_values("ts"))
    if not frames:
        return pd.DataFrame(columns=["ts", "funding_rate"])
    return pd.concat(frames).drop_duplicates("ts").sort_values("ts")


def build_symbol(sym: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    mark = load_series(sym, "markPriceKlines", start, end)
    prem = load_series(sym, "premiumIndexKlines", start, end)
    idx = load_series(sym, "indexPriceKlines", start, end)
    fund = load_funding(sym, start - pd.Timedelta(days=120), end)
    grid = pd.date_range(start, end, freq="1h", tz=UTC)
    df = pd.DataFrame(index=grid)
    df.index.name = "ts"
    df["mark"] = mark.reindex(grid)
    df["premium_src"] = prem.reindex(grid)
    df["index"] = idx.reindex(grid)
    if not fund.empty:
        merged = pd.merge_asof(pd.DataFrame({"ts": grid}), fund.sort_values("ts"), on="ts", direction="backward")
        df["funding_rate"] = merged["funding_rate"].values
    else:
        df["funding_rate"] = np.nan
    df["ret"] = np.log(df["mark"]).diff()
    df["r2"] = df["ret"] ** 2
    df["rv1h"] = df["r2"]
    df["rv24h"] = df["r2"].rolling(24, min_periods=24).sum()
    df["rv168h"] = df["r2"].rolling(168, min_periods=168).sum()
    df["log_rv1h"] = np.log(df["rv1h"] + EPS)
    df["log_rv24h"] = np.log(df["rv24h"] + EPS)
    df["log_rv168h"] = np.log(df["rv168h"] + EPS)
    df["signed_funding"] = df["funding_rate"]
    df["premium"] = df["premium_src"].where(df["premium_src"].notna(), df["mark"] / df["index"] - 1.0)
    ema24 = df["mark"].ewm(span=24, adjust=False).mean()
    df["ema_dist"] = df["mark"] / ema24 - 1.0
    if not fund.empty:
        f = fund.dropna().drop_duplicates("ts").sort_values("ts")
        ft = pd.to_datetime(f["ts"], utc=True).values.astype("datetime64[ns]")
        fa = f["funding_rate"].abs().values
        ts_all = df.index.values.astype("datetime64[ns]")
        latest = np.searchsorted(ft, ts_all, side="right") - 1
        pct = np.full(len(df), np.nan)
        for i in range(len(df)):
            j = latest[i]
            if j < 0:
                continue
            lo = np.searchsorted(ft, ts_all[i] - np.timedelta64(90, "D"), side="left")
            hist = fa[lo:j]
            if len(hist) >= 30:
                pct[i] = np.count_nonzero(hist <= fa[j]) / len(hist)
        df["abs_fund_pct"] = pct
    else:
        df["abs_fund_pct"] = np.nan
    for h in HORIZONS:
        df[f"target_{h}h"] = df["r2"].rolling(h, min_periods=h).sum().shift(-h)
    df["symbol"] = sym
    return df.reset_index()


def finite_mask(df: pd.DataFrame, cols: list[str]) -> np.ndarray:
    ok = np.ones(len(df), dtype=bool)
    for c in cols:
        ok = ok & np.isfinite(df[c].values.astype(float))
    return ok


def fit_corrected(train: pd.DataFrame, feats: list[str], target_col: str) -> dict:
    Xtr = train[feats].values.astype(float)
    ytr = np.log(train[target_col].values.astype(float) + EPS)
    mu = Xtr.mean(axis=0)
    sd = Xtr.std(axis=0)
    sd = np.where(sd == 0, 1.0, sd)
    Xs = (Xtr - mu) / sd
    A = np.column_stack([np.ones(len(Xs)), Xs])
    beta, *_ = np.linalg.lstsq(A, ytr, rcond=None)
    resid = ytr - A @ beta
    smear = float(np.mean(np.exp(resid)))
    return {"beta": beta, "feats": feats, "mu": mu, "sd": sd, "smear": smear}


def predict(model: dict, test: pd.DataFrame, target_col: str) -> pd.DataFrame:
    X = test[model["feats"]].values.astype(float)
    y = test[target_col].values.astype(float)
    Xs = (X - model["mu"]) / model["sd"]
    A = np.column_stack([np.ones(len(Xs)), Xs])
    yhat = np.exp(A @ model["beta"]) * model["smear"]
    q = np.where((y > 0) & (yhat > 0), y / yhat - np.log(y / yhat) - 1.0, np.nan)
    return pd.DataFrame({"ts": test["ts"].values, "symbol": test["symbol"].values,
                         "y": y, "yhat": yhat, "qlike": q})


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, model_name: str, target_col: str):
    feats = MODEL_FEATURES[model_name]
    cols = feats + [target_col]
    tr = train[finite_mask(train, cols)].copy()
    te = test[finite_mask(test, cols)].copy()
    if len(tr) == 0 or len(te) == 0:
        return pd.DataFrame(columns=["ts", "symbol", "y", "yhat", "qlike"]), {"train_rows": len(tr), "test_rows": len(te)}
    fit = fit_corrected(tr, feats, target_col)
    pred = predict(fit, te, target_col)
    return pred, {"train_rows": int(len(tr)), "test_rows": int(len(te)), "smear": float(fit["smear"])}


def bootstrap_diff(M: pd.DataFrame, reps: int = BOOT_REPS, seed: int = BOOT_SEED):
    """Joint UTC-day block bootstrap across symbols (precedent semantics).

    Resampled mean computed from per-day sums/counts (identical statistic);
    replicate means stored for the independent stdlib recompute.
    """
    if M.empty:
        return None
    M = M.copy()
    M["day"] = pd.to_datetime(M["ts"], utc=True).dt.floor("D")
    groups = [(str(day.date()), float(g["diff"].sum()), int(len(g)))
              for day, g in M.groupby("day")]
    sums = np.array([g[1] for g in groups])
    counts = np.array([g[2] for g in groups], dtype=float)
    n = len(groups)
    rng = np.random.default_rng(seed)
    means = np.empty(reps)
    for r in range(reps):
        idx = rng.integers(0, n, n)
        means[r] = sums[idx].sum() / counts[idx].sum()
    lo, hi = np.percentile(means, [2.5, 97.5])
    mean = float(M["diff"].mean())
    p = float(2.0 * min((means <= 0).mean(), (means >= 0).mean()))
    qb_mean = float(M["qb"].mean())
    qa_mean = float(M["qa"].mean())
    rel = float(-mean / abs(qb_mean) * 100.0) if qb_mean else None
    per_symbol = {}
    for sym, g in M.groupby("symbol"):
        per_symbol[sym] = {"n": int(len(g)), "mean_diff": float(g["diff"].mean()),
                           "qa_mean": float(g["qa"].mean()), "qb_mean": float(g["qb"].mean())}
    return {
        "mean_diff": mean, "qa_mean": qa_mean, "qb_mean": qb_mean,
        "ci_lo": float(lo), "ci_hi": float(hi), "p_boot": p,
        "n": int(len(M)), "n_days": int(n), "rel_reduction_pct": rel,
        "mae_a": float((M["ya"] - M["yhat_a"]).abs().mean()),
        "mae_b": float((M["yb"] - M["yhat_b"]).abs().mean()),
        "per_symbol": per_symbol,
        "day_aggregates": [{"day": d, "sum": s, "count": c} for d, s, c in groups],
        "boot_means": [round(float(x), 10) for x in means],
        "boot_reps": int(reps), "boot_seed": int(seed),
    }


def holm(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, prev = {}, 0.0
    for rank, (k, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - rank) * p))
        out[k] = float(adj)
        prev = adj
    return out


def contrast_frame(frames: dict, a: str, b: str) -> pd.DataFrame:
    A = frames[a][["ts", "symbol", "y", "yhat", "qlike"]].rename(
        columns={"qlike": "qa", "y": "ya", "yhat": "yhat_a"})
    B = frames[b][["ts", "symbol", "y", "yhat", "qlike"]].rename(
        columns={"qlike": "qb", "y": "yb", "yhat": "yhat_b"})
    M = A.merge(B, on=["ts", "symbol"], how="inner").dropna(subset=["qa", "qb"])
    M["diff"] = M["qa"] - M["qb"]
    return M


def main() -> int:
    prereg_path = HERE / PREREG_NAME
    assert sha256_file(prereg_path) == PREREG_SHA256, "prereg sha mismatch -- freeze violated"
    prereg = json.loads(prereg_path.read_text())
    assert prereg["status"] == "FROZEN_PRE_OUTCOMES" and prereg["frozen_before_outcomes"] is True
    assert prereg["outcome_data_inspected_before_freeze"] is False
    assert prereg["bindings"]["backfill_manifest_json_sha256"] == MANIFEST_JSON_SHA256
    assert prereg["bindings"]["frontier_recompute_json_sha256"] == FRONTIER_JSON_SHA256

    results = {}
    primary_pvals = {}
    secondary_pvals = {}
    for cell, spec in CELLS.items():
        p_start, p_end = ts(spec["panel_start"]), ts(spec["panel_end"], 23)
        panels = [build_symbol(s, p_start, p_end) for s in SYMBOLS]
        panel = pd.concat(panels, ignore_index=True)
        panel["ts"] = pd.to_datetime(panel["ts"], utc=True)
        panel = panel.sort_values(["symbol", "ts"]).reset_index(drop=True)
        tr_s, tr_e = ts(spec["train"][0]), ts(spec["train"][1], 23)
        te_s, te_e = ts(spec["test"][0]), ts(spec["test"][1], 23)
        train = panel[(panel["ts"] >= tr_s) & (panel["ts"] <= tr_e)].copy()
        test = panel[(panel["ts"] >= te_s) & (panel["ts"] <= te_e)].copy()
        cell_res = {
            "spec": spec,
            "lineage": {
                "panel_rows": int(len(panel)),
                "duplicate_keys": int(panel.duplicated(["symbol", "ts"]).sum()),
                "train_rows_raw": int(len(train)), "test_rows_raw": int(len(test)),
                "embargo_days": int((te_s - tr_e).days),
                "span_start": str(panel["ts"].min()), "span_end": str(panel["ts"].max()),
            },
            "horizons": {},
        }
        for h in HORIZONS:
            tcol = f"target_{h}h"
            frames, meta = {}, {}
            for m in MODEL_FEATURES:
                pred, mt = fit_predict(train, test, m, tcol)
                frames[m] = pred
                meta[m] = mt
            cons = {}
            for a, b in CONTRASTS:
                key = f"{a}_vs_{b}"
                M = contrast_frame(frames, a, b)
                st = bootstrap_diff(M)
                cons[key] = st
                p = st["p_boot"] if st else 1.0
                if h == PRIMARY_HORIZON and (a, b) == ("C2", "B1"):
                    primary_pvals[f"{cell}:{key}@{h}h"] = p
                else:
                    secondary_pvals[f"{cell}:{key}@{h}h"] = p
            cell_res["horizons"][f"{h}h"] = {"fit_meta": meta, "contrasts": cons}
        # LOIO for the primary contrast (train excl. symbol, test on symbol)
        loio = {}
        tcol = f"target_{PRIMARY_HORIZON}h"
        for held in SYMBOLS:
            frames = {}
            for m in ("B1", "C2"):
                pred, _ = fit_predict(train[train["symbol"] != held],
                                      test[test["symbol"] == held], m, tcol)
                frames[m] = pred
            M = contrast_frame(frames, "C2", "B1")
            loio[held] = bootstrap_diff(M)
        cell_res["loio_primary_C2_vs_B1_24h"] = loio
        results[cell] = cell_res
        print(f"cell {cell} done", flush=True)

    primary_holm = holm(primary_pvals)
    secondary_holm = holm(secondary_pvals)
    verdicts = {}
    for cell, cell_res in results.items():
        st = cell_res["horizons"]["24h"]["contrasts"]["C2_vs_B1"]
        lin = cell_res["lineage"]
        if st is None or st["n"] == 0 or lin["duplicate_keys"] != 0 or lin["embargo_days"] != 7:
            verdicts[cell] = "INCONCLUSIVE"
            continue
        adj = primary_holm[f"{cell}:C2_vs_B1@24h"]
        st["holm_primary_adj_p"] = adj
        if (st["rel_reduction_pct"] is not None and st["rel_reduction_pct"] >= 2.0
                and adj < SEQUENTIAL_ALPHA and st["ci_hi"] < 0):
            verdicts[cell] = "SUPPORTED_FORWARD_PILOT"
        else:
            verdicts[cell] = "NOT_SUPPORTED"
        st["cell_verdict"] = verdicts[cell]
    # attach secondary holm
    for cell, cell_res in results.items():
        for h, hres in cell_res["horizons"].items():
            for key, st in hres["contrasts"].items():
                if st is not None:
                    lab = f"{cell}:{key}@{h}"
                    if lab in secondary_holm:
                        st["holm_secondary_adj_p"] = secondary_holm[lab]
    if any(v == "INCONCLUSIVE" for v in verdicts.values()):
        overall = "INCONCLUSIVE"
    elif any(v == "SUPPORTED_FORWARD_PILOT" for v in verdicts.values()):
        overall = "SUPPORTED_FORWARD_PILOT"
    else:
        overall = "NOT_SUPPORTED"

    summary = {
        "experiment_id": EXPERIMENT_ID,
        "campaign_id": EXPERIMENT_ID,
        "session_id": SESSION_ID,
        "generated_utc": now_utc(),
        "status": "FORWARD_LOOK_3_PILOT_COMPLETE" if overall != "INCONCLUSIVE" else "INCONCLUSIVE",
        "sequential_look_k": SEQUENTIAL_LOOK_K, "sequential_alpha": SEQUENTIAL_ALPHA,
        "prereg": PREREG_NAME,
        "prereg_sha256": PREREG_SHA256,
        "prereg_frozen_before_outcomes": True,
        "estimator": "corrected_only",
        "boot_reps": BOOT_REPS, "boot_seed": BOOT_SEED,
        "materiality_floor_rel_pct": 2.0,
        "primary_holm": {"raw": primary_pvals, "adjusted": primary_holm},
        "secondary_holm": {"raw": secondary_pvals, "adjusted": secondary_holm},
        "cell_verdicts": verdicts,
        "verdict": overall,
        "disclosure": "Sequential forward look k=3 (alpha_3=0.05/(3*4)=0.0041667; look 1 alpha_1=0.025 consumed by 2026-11 NOT_SUPPORTED; look 2 alpha_2 consumed by the 2026-12 EXECUTE session): status ceiling FORWARD_LOOK_3_PILOT_COMPLETE; pooled promotion requires >=3 looks under a further preregistered amendment. Secondary horizons/contrasts never promoted over primary.",
        "cells": results,
        "software": {"numpy": np.__version__, "pandas": pd.__version__},
    }
    jp = HERE / f"fclr_volfwd_eval_{SESSION_UTC}.json"
    jp.write_text(json.dumps(summary, indent=2, sort_keys=True, default=str))
    md = [f"# Evaluation — {EXPERIMENT_ID}", "",
          f"- Generated: {summary['generated_utc']} | Session: {SESSION_ID}",
          f"- Prereg sha256: `{PREREG_SHA256}` (frozen before outcomes)",
          f"- Overall verdict (primary C2 vs B1 @24h, look k=3 alpha=0.0041667): **{overall}**",
          f"- Disclosure: {summary['disclosure']}", ""]
    for cell in CELLS:
        st = results[cell]["horizons"]["24h"]["contrasts"]["C2_vs_B1"]
        md.append(f"## Cell {cell} — verdict {verdicts[cell]}")
        if st:
            md.append(f"- C2 vs B1 @24h: mean_diff={st['mean_diff']:.6g} rel_reduction_pct={st['rel_reduction_pct']:.4g} "
                      f"CI=[{st['ci_lo']:.6g},{st['ci_hi']:.6g}] p_boot={st['p_boot']:.4g} holm_primary_adj={st.get('holm_primary_adj_p')} n={st['n']} days={st['n_days']}")
            md.append(f"- qa(C2) mean={st['qa_mean']:.6g} qb(B1) mean={st['qb_mean']:.6g} MAE C2={st['mae_a']:.6g} B1={st['mae_b']:.6g}")
            md.append(f"- per-symbol mean_diff: " + ", ".join(f"{s}={v['mean_diff']:.4g}(n={v['n']})" for s, v in st["per_symbol"].items()))
        md.append("")
    md.append("## Secondary horizons (descriptive, Holm within secondary family; never promoted)")
    for cell in CELLS:
        for h in ("6h", "72h", "168h"):
            for key in ("C1_vs_B1", "C2_vs_C1"):
                st = results[cell]["horizons"][h]["contrasts"][key]
                if st:
                    md.append(f"- {cell} {key} @{h}: rel={st['rel_reduction_pct']:.4g}% CI=[{st['ci_lo']:.4g},{st['ci_hi']:.4g}] p={st['p_boot']:.4g} holm_sec={st.get('holm_secondary_adj_p')}")
    md.append("")
    md.append(f"## Overall verdict: **{overall}**")
    mp = HERE / f"fclr_volfwd_eval_{SESSION_UTC}.md"
    mp.write_text("\n".join(md) + "\n")
    print(json.dumps({"verdict": overall, "cell_verdicts": verdicts,
                      "eval_json": jp.name}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

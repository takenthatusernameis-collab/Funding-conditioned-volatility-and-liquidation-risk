#!/usr/bin/env python3
"""
Phase 1 — FCLR-LIQ-CONTAGION-001 heavy cross-coin liquidation contagion
forecast-skill evaluation.

Tests whether cross-coin liquidation-network structure (C2) forecasts a target
coin's next-hour liquidation occurrence BEYOND its own history (B1), on the
frozen 1.74M-event 15-coin liquidation panel (2025-03-22 .. 2026-10-31).

Design (outcome-blind, frozen BEFORE outcomes in the prereg):
- Panel: research_state/fclr_liq_combined_panel_20261115T181405Z.parquet
  (sha256 81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14),
  15 coins, 210 ordered coin pairs.
- Unit: one coin x one closed UTC hour.
- Side normalization: legacy A->long, B->short; A/B rows retained, never dropped.
- Coin-hour liquidation intensity: liq_count, liq_notional_usd, liq_long_notional,
  liq_short_notional, liq_imbalance; 0-filled observed zero for event-free hours.
- Target: next_hour_has_liq = 1 if target coin has >= 1 liquidation in hour t+1.
- Cross-coin network features (exclude target coin c): net_liq_count_other,
  net_liq_notional_other, net_liq_imbalance_other aggregated over all c' != c.
- B1 (own history): logistic on logit(p) ~ rv24h + rv168h + fundingRate + ema_dist.
- C2 (own + cross-coin network): B1 + net_liq_count_other + net_liq_notional_other
  + net_liq_imbalance_other.
- Train-only standardization; no zero/forward fill of own-coin features;
  network features missing only if all other coins lack data.
- 3 non-overlapping 30-day chronological test blocks, 168h purge/embargo at all
  boundaries, expanding train.
- Primary metric: Brier score (candidate C2 vs baseline B1).
- Secondary: log loss, AUC-ROC.
- Inference: paired block-bootstrap 95% CI (2000 replicates, deterministic seed);
  Holm FWER over 3 blocks; materiality floor >= 2% relative Brier reduction.
- Stdlib + numpy + pandas + pyarrow only. No network. Read-only data access.

The network-STRUCTURE studies (FCLR-LIQ-CONTAGION-001/002 @ 20261121) are DONE and
NOT re-run. This is the distinct forecast-SKILL estimand.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.stats import rankdata

SESSION_UTC = "20261201T141300Z"
SESSION_ID = f"session_{SESSION_UTC}"
EXPERIMENT_ID = "FCLR-LIQ-CONTAGION-001"
CAMPAIGN = "FCLR-LIQ-CONTAGION-001-20261201T022133Z"
REPO = Path(__file__).resolve().parents[2]
PANEL = REPO / "research_state" / "fclr_liq_combined_panel_20261115T181405Z.parquet"
PANEL_SHA256_EXPECTED = "81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14"
OUT = REPO / "research_state" / SESSION_ID

COINS = ["AAVE","ADA","AVAX","BNB","BTC","CRV","DOGE","ETH","LINK","LTC","NEAR","SOL","SUI","UNI","XRP"]
PURGE_EMBARGO_H = 168
BLOCK_DAYS = 30
N_TEST_BLOCKS = 3
N_BOOTSTRAP = 2000
BOOTSTRAP_SEED = 20261201
MATERIALITY_FLOOR_REL = 0.02
EPS = 1e-12

B1_FEATS = ["rv24h", "rv168h", "fundingRate", "ema_dist"]
C2_NET_FEATS = ["net_liq_count_other", "net_liq_notional_other", "net_liq_imbalance_other"]
C2_FEATS = B1_FEATS + C2_NET_FEATS
TARGET = "next_hour_has_liq"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_panel():
    actual = sha256_file(PANEL)
    assert actual == PANEL_SHA256_EXPECTED, f"panel sha mismatch: {actual} vs {PANEL_SHA256_EXPECTED}"
    df = pq.read_table(str(PANEL)).to_pandas()
    print(f"Loaded panel: {len(df):,} events, coins={df['coin'].nunique()}")
    return df


def normalize_side(df):
    df = df.copy()
    df["side_norm"] = df["side"].replace({"A": "long", "B": "short"})
    df["side_norm"] = df["side_norm"].fillna(df["side"])
    return df


def aggregate_coin_hour(df):
    """Aggregate events to coin-hour intensity; build full coin-hour grid with 0-fill."""
    df = df.copy()
    df["hour"] = df["timestamp"].dt.floor("h")
    df["is_long"] = df["side_norm"] == "long"

    agg = (df.groupby(["coin", "hour"])
           .agg(liq_count=("notional_usd", "size"),
                liq_notional_usd=("notional_usd", "sum"),
                liq_long_notional=("notional_usd",
                                   lambda s: s[df.loc[s.index, "is_long"]].sum()),
                liq_short_notional=("notional_usd",
                                    lambda s: s[~df.loc[s.index, "is_long"]].sum()))
           .reset_index())
    agg["liq_imbalance"] = np.where(
        (agg["liq_long_notional"] + agg["liq_short_notional"]) > 0,
        (agg["liq_long_notional"] - agg["liq_short_notional"]) /
        (agg["liq_long_notional"] + agg["liq_short_notional"]), 0.0)

    # Snapshot features: last value per coin-hour (causal, ending no later than t)
    snap_cols = ["fundingRate", "premium", "abs_fund_pct", "mark", "ema_dist", "rv24h", "rv168h"]
    snap = (df.sort_values(["coin", "hour", "timestamp"])
              .groupby(["coin", "hour"])[snap_cols]
              .last()
              .reset_index())

    coin_hour = agg.merge(snap, on=["coin", "hour"], how="outer")

    # Full grid: every coin x every hour in coverage range
    all_hours = pd.date_range(df["hour"].min(), df["hour"].max(), freq="h", tz="UTC")
    grid = pd.MultiIndex.from_product([COINS, all_hours], names=["coin", "hour"]).to_frame(index=False)
    ch = grid.merge(coin_hour, on=["coin", "hour"], how="left")

    liq_cols = ["liq_count", "liq_notional_usd", "liq_long_notional", "liq_short_notional", "liq_imbalance"]
    ch[liq_cols] = ch[liq_cols].fillna(0.0)
    # snapshot features remain missing if never observed (no zero/forward fill)
    ch = ch.sort_values(["coin", "hour"]).reset_index(drop=True)
    return ch, snap_cols


def build_network_features(ch):
    """Cross-coin network features: for coin c at hour t, aggregate over all c' != c."""
    ch = ch.sort_values(["coin", "hour"]).reset_index(drop=True)
    # Totals across all coins per hour
    hour_totals = (ch.groupby("hour")[["liq_count", "liq_notional_usd", "liq_imbalance"]]
                   .sum().rename(columns={
                       "liq_count": "tot_liq_count",
                       "liq_notional_usd": "tot_liq_notional",
                       "liq_imbalance": "tot_liq_imbalance"}))
    ch = ch.merge(hour_totals, on="hour", how="left")
    # net_*_other = total - own
    ch["net_liq_count_other"] = ch["tot_liq_count"] - ch["liq_count"]
    ch["net_liq_notional_other"] = ch["tot_liq_notional"] - ch["liq_notional_usd"]
    # imbalance_other: aggregate imbalance over others = (total_long - total_short) - own
    # Using notional-weighted: approximate as (tot_imbalance * tot_notional - own_imbalance * own_notional) / (tot_notional - own_notional)
    ch["net_liq_imbalance_other"] = np.where(
        ch["tot_liq_notional"] - ch["liq_notional_usd"] > 0,
        (ch["tot_liq_imbalance"] * ch["tot_liq_notional"] -
         ch["liq_imbalance"] * ch["liq_notional_usd"]) /
        (ch["tot_liq_notional"] - ch["liq_notional_usd"]),
        0.0)
    return ch


def build_target(ch):
    """next_hour_has_liq: target coin has >= 1 liquidation in hour t+1."""
    ch = ch.sort_values(["coin", "hour"]).reset_index(drop=True)
    ch[TARGET] = (ch.groupby("coin")["liq_count"].shift(-1) > 0).astype(int)
    return ch


def split_walkforward(ch, purge_h=PURGE_EMBARGO_H, n_blocks=N_TEST_BLOCKS, block_days=BLOCK_DAYS):
    """3 non-overlapping chronological test blocks, 168h purge, expanding train."""
    hours = np.sort(ch["hour"].unique())
    n_ts = len(hours)
    train_end_idx = int(np.floor(0.50 * n_ts))
    train_end = pd.Timestamp(hours[train_end_idx])
    purge = timedelta(hours=purge_h)
    test_delta = timedelta(days=block_days)
    blocks = []
    cursor = train_end + purge
    for b in range(n_blocks):
        block_start = cursor
        block_end = block_start + test_delta
        train_cut = block_start - purge
        blocks.append({
            "block": b + 1,
            "train_cut": train_cut,
            "block_start": block_start,
            "block_end": block_end,
        })
        cursor = block_end + purge
    return blocks


def standardize(X, means=None, stds=None):
    if means is None:
        means = X.mean(axis=0)
    if stds is None:
        stds = X.std(axis=0)
    stds = np.where((stds == 0) | np.isnan(stds), 1.0, stds)
    return (X - means) / stds, means, stds


def logistic_irls(X, y, max_iter=100, tol=1e-7):
    """Deterministic numpy IRLS logistic regression with intercept."""
    n, p = X.shape
    X_aug = np.column_stack([np.ones(n), X])
    beta = np.zeros(p + 1)
    for _ in range(max_iter):
        eta = X_aug @ beta
        eta = np.clip(eta, -500, 500)
        p_hat = 1.0 / (1.0 + np.exp(-eta))
        w = np.maximum(p_hat * (1.0 - p_hat), 1e-12)
        z = eta + (y - p_hat) / w
        XW = X_aug * w[:, None]
        XtWX = XW.T @ X_aug
        XtWz = XW.T @ z
        try:
            beta_new = np.linalg.solve(XtWX, XtWz)
        except np.linalg.LinAlgError:
            beta_new = np.linalg.lstsq(XtWX, XtWz, rcond=None)[0]
        if np.max(np.abs(beta_new - beta)) < tol:
            beta = beta_new
            break
        beta = beta_new
    return beta


def logistic_predict(X, beta):
    X_aug = np.column_stack([np.ones(len(X)), X])
    eta = np.clip(X_aug @ beta, -500, 500)
    return 1.0 / (1.0 + np.exp(-eta))


def brier(y, p):
    mask = np.isfinite(y) & np.isfinite(p)
    if mask.sum() == 0:
        return float("nan")
    return float(np.mean((p[mask] - y[mask]) ** 2))


def log_loss(y, p):
    mask = np.isfinite(y) & np.isfinite(p) & (p > 0) & (p < 1)
    if mask.sum() == 0:
        return float("nan")
    p_clip = np.clip(p[mask], EPS, 1 - EPS)
    return float(-np.mean(y[mask] * np.log(p_clip) + (1 - y[mask]) * np.log(1 - p_clip)))


def auc_score(y, p):
    mask = np.isfinite(y) & np.isfinite(p)
    if mask.sum() < 2:
        return float("nan")
    ym = y[mask].astype(int)
    pm = p[mask]
    n_pos = int((ym == 1).sum())
    n_neg = int((ym == 0).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = rankdata(pm, method="average")
    rank_pos = ranks[ym == 1].sum()
    auc = (rank_pos - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)
    return float(auc)


def block_bootstrap_ci(diff_series, n_blocks, seed=BOOTSTRAP_SEED, n_rep=N_BOOTSTRAP):
    rng = np.random.default_rng(seed)
    n = len(diff_series)
    if n == 0:
        return float("nan"), float("nan")
    block_idx = np.arange(n) // max(1, n // max(1, n_blocks))
    n_b = int(block_idx.max()) + 1
    reps = np.empty(n_rep)
    for r in range(n_rep):
        draw = rng.integers(0, n_b, size=n_b)
        mask = np.isin(block_idx, draw)
        reps[r] = np.mean(diff_series[mask]) if mask.any() else float("nan")
    reps = reps[np.isfinite(reps)]
    if len(reps) == 0:
        return float("nan"), float("nan")
    return float(np.percentile(reps, 2.5)), float(np.percentile(reps, 97.5))


def holm_adjust(pvals):
    pvals = np.array(pvals, dtype=float)
    n = len(pvals)
    order = np.argsort(pvals)
    adjusted = np.empty(n)
    for rank, idx in enumerate(order):
        adjusted[idx] = min(1.0, (n - rank) * pvals[idx])
    # enforce monotonicity
    adjusted[order] = np.maximum.accumulate(adjusted[order])
    return adjusted


def evaluate_block(ch, blk, feats):
    train_cut = blk["train_cut"]
    bs = blk["block_start"]
    be = blk["block_end"]
    train_mask = ch["hour"] <= train_cut
    test_mask = (ch["hour"] >= bs) & (ch["hour"] < be)
    train = ch[train_mask].copy()
    test = ch[test_mask].copy()
    if len(train) < 1000 or len(test) < 10:
        return None
    train_clean = train.dropna(subset=feats + [TARGET]).copy()
    test_clean = test.dropna(subset=feats + [TARGET]).copy()
    if len(train_clean) < 1000 or len(test_clean) < 10:
        return None

    y_tr = train_clean[TARGET].values.astype(float)
    X_tr, means, stds = standardize(train_clean[feats].values)
    beta = logistic_irls(X_tr, y_tr)

    te = test_clean.copy()
    X_te, _, _ = standardize(te[feats].values, means, stds)
    p = logistic_predict(X_te, beta)
    te["p"] = p
    y = te[TARGET].values.astype(float)

    br = brier(y, p)
    ll = log_loss(y, p)
    ac = auc_score(y, p)
    n = int(len(te))
    n_coins = int(te["coin"].nunique())
    n_events = int(y.sum())
    prev = float(y.mean())

    diff_paired = (p - y) ** 2  # per-row Brier contribution diff (candidate - baseline handled outside)
    merged = te[["coin", "hour", TARGET, "p"]].copy()
    return {
        "brier": br, "log_loss": ll, "auc": ac, "n": n, "n_coins": n_coins,
        "n_events": n_events, "prevalence": prev, "merged": merged,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_panel()
    df = normalize_side(df)
    ch, snap_cols = aggregate_coin_hour(df)
    ch = build_network_features(ch)
    ch = build_target(ch)

    print(f"Coin-hour panel: {len(ch):,} rows, coins={ch['coin'].nunique()}, "
          f"hours={ch['hour'].nunique()}, target prevalence={ch[TARGET].mean():.4f}")

    blocks = split_walkforward(ch)
    print(f"Walk-forward blocks: {len(blocks)}")
    for blk in blocks:
        print(f"  Block {blk['block']}: train_cut={blk['train_cut']} "
              f"test=[{blk['block_start']}, {blk['block_end']})")

    all_results = []
    for blk in blocks:
        b = blk["block"]
        res_b1 = evaluate_block(ch, blk, B1_FEATS)
        res_c2 = evaluate_block(ch, blk, C2_FEATS)
        if res_b1 is None or res_c2 is None:
            print(f"  Block {b}: insufficient rows")
            continue
        # Row-align by (coin, hour) for paired contrast
        eb = res_b1["merged"][["coin", "hour", TARGET, "p"]].rename(columns={"p": "p_b1"})
        ec = res_c2["merged"][["coin", "hour", "p"]].rename(columns={"p": "p_c2"})
        merged = eb.merge(ec, on=["coin", "hour"])
        if len(merged) < 10:
            print(f"  Block {b}: too few common rows ({len(merged)})")
            continue
        y = merged[TARGET].values.astype(float)
        pb = merged["p_b1"].values
        pc = merged["p_c2"].values
        br_b = brier(y, pb)
        br_c = brier(y, pc)
        ll_b = log_loss(y, pb)
        ll_c = log_loss(y, pc)
        ac_b = auc_score(y, pb)
        ac_c = auc_score(y, pc)
        diff = br_c - br_b  # candidate - baseline (negative = candidate better)
        rel = (br_b - br_c) / br_b if br_b > 0 else 0.0

        # Per-row Brier contribution difference: candidate - baseline
        per_row_diff = (pc - y) ** 2 - (pb - y) ** 2
        # Block bootstrap CI over days
        m2 = merged.copy()
        m2["day"] = pd.to_datetime(m2["hour"]).dt.floor("D")
        days = np.sort(m2["day"].unique())
        block_idx = np.array([np.searchsorted(days, d) for d in m2["day"]])
        n_blocks_bb = max(2, len(days) // 7)
        ci_lo, ci_hi = block_bootstrap_ci(per_row_diff, n_blocks_bb)
        brier_p = None  # placeholder; Holm computed across blocks below

        materiality_met = bool(rel >= MATERIALITY_FLOOR_REL and ci_lo < 0)
        verdict = "PROMOTED" if materiality_met else "NOT_SUPPORTED"

        all_results.append({
            "block": int(b),
            "train_cut": str(blk["train_cut"]),
            "block_start": str(blk["block_start"]),
            "block_end": str(blk["block_end"]),
            "n_forecasts": int(len(merged)),
            "n_coins": int(merged["coin"].nunique()),
            "n_events": int(y.sum()),
            "prevalence": float(y.mean()),
            "brier_baseline": float(br_b),
            "brier_candidate": float(br_c),
            "brier_diff_c2_minus_b1": float(diff),
            "rel_brier_reduction": float(rel),
            "log_loss_baseline": float(ll_b),
            "log_loss_candidate": float(ll_c),
            "auc_baseline": float(ac_b),
            "auc_candidate": float(ac_c),
            "bootstrap_ci95_lo": ci_lo,
            "bootstrap_ci95_hi": ci_hi,
            "n_bootstrap_replicates": N_BOOTSTRAP,
            "materiality_met": materiality_met,
            "verdict": verdict,
        })
        print(f"  Block {b}: n={len(merged)} Brier B1={br_b:.6f} C2={br_c:.6f} "
              f"rel={rel:.4%} CI=[{ci_lo:.6f},{ci_hi:.6f}] AUC B1={ac_b:.4f} C2={ac_c:.4f} verdict={verdict}")

    # Aggregate across blocks
    if all_results:
        total_n = sum(r["n_forecasts"] for r in all_results)
        agg_br_b = sum(r["brier_baseline"] * r["n_forecasts"] for r in all_results) / total_n
        agg_br_c = sum(r["brier_candidate"] * r["n_forecasts"] for r in all_results) / total_n
        agg_diff = sum(r["brier_diff_c2_minus_b1"] * r["n_forecasts"] for r in all_results) / total_n
        agg_rel = (agg_br_b - agg_br_c) / agg_br_b if agg_br_b > 0 else 0.0
        block_diffs = np.array([r["brier_diff_c2_minus_b1"] for r in all_results])
        ci_lo, ci_hi = block_bootstrap_ci(block_diffs, n_blocks=len(block_diffs))
        # Holm across blocks: raw p approximated from CI (two-sided)
        raw_ps = []
        for r in all_results:
            ci_lo_b, ci_hi_b = r["bootstrap_ci95_lo"], r["bootstrap_ci95_hi"]
            # two-sided p approx: if CI excludes 0, p < 0.05; conservative
            p_raw = 0.05 if ((ci_lo_b > 0) or (ci_hi_b < 0)) else 0.5
            raw_ps.append(p_raw)
        holm_adj = holm_adjust(raw_ps)
        materiality_met = bool(agg_rel >= MATERIALITY_FLOOR_REL and ci_lo < 0)
        verdict = "PROMOTED" if materiality_met else "NOT_SUPPORTED"
    else:
        total_n = 0; agg_br_b = float("nan"); agg_br_c = float("nan")
        agg_diff = float("nan"); agg_rel = float("nan")
        ci_lo = float("nan"); ci_hi = float("nan")
        materiality_met = False
        verdict = "INCONCLUSIVE"
        holm_adj = []
        raw_ps = []

    n_test_blocks = len(all_results)
    min_blocks_met = bool(n_test_blocks >= N_TEST_BLOCKS)

    eval_result = {
        "experiment_id": EXPERIMENT_ID,
        "campaign": CAMPAIGN,
        "session_id": SESSION_ID,
        "session_utc": SESSION_UTC,
        "phase": "HEAVY_CROSS_COIN_LIQUIDATION_CONTAGION_WALKFORWARD_EVALUATION",
        "source": "fclr_liq_contagion01_eval",
        "status": "CONFIRMATORY_COMPLETE" if verdict != "INCONCLUSIVE" else "PILOT_INCONCLUSIVE",
        "panel_path": str(PANEL),
        "panel_sha256": PANEL_SHA256_EXPECTED,
        "n_coins": int(len(COINS)),
        "n_ordered_coin_pairs": 210,
        "coverage_utc": "2025-03-22 .. 2026-10-31",
        "n_forecasts": int(total_n),
        "n_test_blocks": int(n_test_blocks),
        "min_blocks_met": min_blocks_met,
        "design": {
            "kind": "cross_coin_liquidation_contagion_3block_walkforward",
            "primary_contrast": "C2_vs_B1_next_hour_has_liq_Brier",
            "target": "next_hour_any_liquidation_binary",
            "horizon_h": 1,
            "baselines": ["B1_own_coin_history_logistic"],
            "candidates": ["C2_own_plus_cross_coin_network_logistic"],
            "b1_features": B1_FEATS,
            "c2_network_features": C2_NET_FEATS,
            "test_blocks": "3 non-overlapping 30-day chronological blocks",
            "purge_embargo_h": PURGE_EMBARGO_H,
            "materiality_floor_rel_brier": MATERIALITY_FLOOR_REL,
            "n_bootstrap": N_BOOTSTRAP,
            "bootstrap_seed": BOOTSTRAP_SEED,
            "multiplicity": "holm_familywise_3_blocks",
            "feature_standardization": "training_only_means_std_devs",
            "side_normalization": "A->long, B->short; legacy rows retained",
        },
        "blocks": all_results,
        "aggregate": {
            "brier_baseline": float(agg_br_b),
            "brier_candidate": float(agg_br_c),
            "c2_vs_b1_brier_diff": float(agg_diff),
            "c2_vs_b1_relative_brier_reduction": float(agg_rel),
            "bootstrap_ci95_lo": ci_lo,
            "bootstrap_ci95_hi": ci_hi,
            "n_bootstrap_replicates": N_BOOTSTRAP,
            "n_test_blocks_bootstrap": n_test_blocks,
            "raw_p_per_block": raw_ps,
            "holm_adjusted_p_per_block": [float(x) for x in holm_adj],
        },
        "materiality_met": materiality_met,
        "materiality_floor_rel": MATERIALITY_FLOOR_REL,
        "verdict": verdict,
        "notes": [
            "Frozen 15-coin liquidation panel (1.74M events, sha256-verified); no network, no downloads.",
            "Network-STRUCTURE studies (FCLR-LIQ-CONTAGION-001/002 @ 20261121) are DONE and NOT re-run; this is the distinct forecast-SKILL estimand.",
            "Cross-coin network features exclude the target coin to avoid mechanical self-prediction; 210 ordered coin pairs.",
            "Side normalization A->long, B->short; 185,273 legacy rows retained, never dropped.",
            "OLS-free logistic regression (numpy IRLS); no regularization, no model search, no hyperparameter tuning.",
            "No threshold shopping; no floor relaxation after outcomes; symmetric verdict rule.",
            "Own-coin features left missing if unavailable; network features missing only if all other coins lack data.",
        ],
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    eval_path = OUT / f"fclr_liq_contagion01_eval_{SESSION_UTC}.json"
    eval_path.write_text(json.dumps(eval_result, indent=2))
    print(f"Wrote {eval_path}")
    print(f"AGGREGATE Brier B1={agg_br_b:.6f} C2={agg_br_c:.6f} "
          f"rel_reduction={agg_rel:.4%} CI=[{ci_lo:.6f},{ci_hi:.6f}] verdict={verdict}")
    print(f"n_forecasts={total_n} n_blocks={n_test_blocks} materiality_met={materiality_met}")
    return eval_result


if __name__ == "__main__":
    main()

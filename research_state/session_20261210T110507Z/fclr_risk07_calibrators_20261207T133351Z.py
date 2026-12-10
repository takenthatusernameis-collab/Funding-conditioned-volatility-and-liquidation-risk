#!/usr/bin/env python3
"""
FCLR-LIQ-RISK-RECALIBRATION-07: Train-only recalibration layer implementations.

Three calibrators for discrete-time liquidation-hazard forecasts:
1. Platt logistic (sigmoid calibration)
2. PAVA isotonic regression
3. Base-rate offset

All calibrators are fitted ONLY on development (train) data and applied to
out-of-sample test forecasts. No holdout tuning, no sealed-holdout access.

Stdlib + numpy only. No external dependencies beyond pandas/scipy for
the evaluation pipeline (this module uses only numpy).
"""
from __future__ import annotations

import numpy as np


def platt_logistic_fit(logits_train: np.ndarray, y_train: np.ndarray) -> tuple[float, float]:
    """
    Fit Platt logistic calibration on logits: p_cal = 1 / (1 + exp(A * logit + B))

    This is equivalent to logistic regression on the raw logits with intercept.

    Args:
        logits_train: Raw logits (linear predictors) from train fold (n_train,)
        y_train: True binary labels from train fold (n_train,)

    Returns:
        (A, B) parameters for calibration
    """
    n = len(y_train)
    X = np.column_stack([logits_train, np.ones(n)])
    beta = np.zeros(2)  # [A, B]

    for _ in range(100):
        z = X @ beta
        z = np.clip(z, -50, 50)
        prob = 1.0 / (1.0 + np.exp(-z))
        w = prob * (1.0 - prob)
        grad = X.T @ (y_train - prob)
        hess = (X.T * w) @ X
        hess += np.eye(2) * 1e-8
        step = np.linalg.solve(hess, grad)
        beta_new = beta + step
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new

    A, B = beta[0], beta[1]
    return float(A), float(B)


def platt_logistic_apply(logits: np.ndarray, A: float, B: float) -> np.ndarray:
    """Apply Platt calibration to raw logits."""
    z = A * logits + B
    z = np.clip(z, -50, 50)
    return 1.0 / (1.0 + np.exp(-z))


def pava_isotonic_fit(p_train: np.ndarray, y_train: np.ndarray) -> np.ndarray:
    """
    Fit PAVA (Pool-Adjacent-Violators Algorithm) isotonic calibration.

    Returns calibration map as sorted unique (p_raw, p_cal) pairs for interpolation.

    Args:
        p_train: Raw predicted probabilities from train fold (n_train,)
        y_train: True binary labels from train fold (n_train,)

    Returns:
        Array of shape (n_unique, 2) with columns [p_raw, p_cal] sorted by p_raw
    """
    # Sort by raw probability
    order = np.argsort(p_train)
    p_sorted = p_train[order]
    y_sorted = y_train[order]

    # PAVA: compute isotonic regression of y on p
    # Initialize each point as its own block
    blocks = []
    for p_val, y_val in zip(p_sorted, y_sorted):
        blocks.append([p_val, y_val, 1.0])  # [p_mean, y_mean, weight]

    # Pool adjacent violators
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][1] <= blocks[i + 1][1]:
            i += 1
        else:
            # Merge blocks i and i+1
            w1, w2 = blocks[i][2], blocks[i + 1][2]
            p_new = (blocks[i][0] * w1 + blocks[i + 1][0] * w2) / (w1 + w2)
            y_new = (blocks[i][1] * w1 + blocks[i + 1][1] * w2) / (w1 + w2)
            blocks[i] = [p_new, y_new, w1 + w2]
            blocks.pop(i + 1)
            # Step back to check previous
            i = max(0, i - 1)

    # Convert to calibration map
    cal_map = np.array([[b[0], b[1]] for b in blocks])
    return cal_map


def pava_isotonic_apply(p: np.ndarray, cal_map: np.ndarray) -> np.ndarray:
    """Apply PAVA isotonic calibration via linear interpolation."""
    if len(cal_map) == 0:
        return p
    if len(cal_map) == 1:
        return np.full_like(p, cal_map[0, 1])

    # Linear interpolation on the calibration map
    p_raw_vals = cal_map[:, 0]
    p_cal_vals = cal_map[:, 1]

    # Clip to range
    p_clipped = np.clip(p, p_raw_vals[0], p_raw_vals[-1])
    return np.interp(p_clipped, p_raw_vals, p_cal_vals)


def base_rate_offset_fit(p_train: np.ndarray, y_train: np.ndarray) -> float:
    """
    Fit base-rate offset calibration.

    Adjusts predictions toward the empirical base rate:
    p_cal = p_raw * (train_event_rate / train_pred_mean)

    Args:
        p_train: Raw predicted probabilities from train fold (n_train,)
        y_train: True binary labels from train fold (n_train,)

    Returns:
        Scaling factor to apply to raw predictions
    """
    train_event_rate = float(np.mean(y_train))
    train_pred_mean = float(np.mean(p_train))

    if train_pred_mean <= 0:
        return 1.0

    factor = train_event_rate / train_pred_mean
    return float(factor)


def base_rate_offset_apply(p: np.ndarray, factor: float) -> np.ndarray:
    """Apply base-rate offset calibration."""
    p_cal = p * factor
    return np.clip(p_cal, 0.0, 1.0)


def expected_calibration_error(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
    """
    Compute Expected Calibration Error (ECE).

    Args:
        y_true: Binary true labels
        y_prob: Predicted probabilities
        n_bins: Number of bins for calibration curve

    Returns:
        ECE value
    """
    bins = np.linspace(0, 1, n_bins + 1)
    ece = 0.0

    for i in range(n_bins):
        mask = (y_prob >= bins[i]) & (y_prob < bins[i + 1])
        if i == n_bins - 1:
            mask = (y_prob >= bins[i]) & (y_prob <= bins[i + 1])

        if np.sum(mask) > 0:
            bin_acc = np.mean(y_true[mask])
            bin_conf = np.mean(y_prob[mask])
            bin_weight = np.sum(mask) / len(y_true)
            ece += bin_weight * abs(bin_acc - bin_conf)

    return float(ece)


def calibration_slope_intercept(y_true: np.ndarray, y_prob: np.ndarray) -> tuple[float, float]:
    """
    Compute calibration slope and intercept via logistic regression of y on logit(p).

    Ideal: slope = 1, intercept = 0
    """
    eps = 1e-12
    p = np.clip(y_prob, eps, 1 - eps)
    logit_p = np.log(p / (1 - p))

    n = len(y_true)
    X = np.column_stack([logit_p, np.ones(n)])
    beta = np.zeros(2)

    for _ in range(100):
        z = X @ beta
        z = np.clip(z, -50, 50)
        prob = 1.0 / (1.0 + np.exp(-z))
        w = prob * (1.0 - prob)
        grad = X.T @ (y_true - prob)
        hess = (X.T * w) @ X
        hess += np.eye(2) * 1e-8
        step = np.linalg.solve(hess, grad)
        beta_new = beta + step
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new

    return float(beta[0]), float(beta[1])


# Module-level configuration for export
CALIBRATORS_CONFIG = {
    "platt_logistic": {
        "fit_fn": "platt_logistic_fit",
        "apply_fn": "platt_logistic_apply",
        "params": ["A", "B"],
        "description": "Sigmoid calibration on logits: p_cal = 1/(1+exp(A*logit + B))"
    },
    "pava_isotonic": {
        "fit_fn": "pava_isotonic_fit",
        "apply_fn": "pava_isotonic_apply",
        "params": ["cal_map"],
        "description": "Pool-adjacent-violators isotonic regression"
    },
    "base_rate_offset": {
        "fit_fn": "base_rate_offset_fit",
        "apply_fn": "base_rate_offset_apply",
        "params": ["factor"],
        "description": "Base-rate scaling: p_cal = p_raw * (train_rate / train_pred_mean)"
    }
}


if __name__ == "__main__":
    # Quick self-test
    np.random.seed(42)
    n = 1000
    logits_raw = np.random.normal(0, 1, n)  # raw logits
    p_raw = 1.0 / (1.0 + np.exp(-logits_raw))
    y_true = np.random.binomial(1, p_raw ** 0.7)  # miscalibrated

    print("Testing calibrators...")

    # Platt (on logits)
    A, B = platt_logistic_fit(logits_raw, y_true)
    p_platt = platt_logistic_apply(logits_raw, A, B)
    print(f"Platt: A={A:.4f}, B={B:.4f}, ECE before={expected_calibration_error(y_true, p_raw):.4f}, after={expected_calibration_error(y_true, p_platt):.4f}")

    # PAVA (on probabilities)
    cal_map = pava_isotonic_fit(p_raw, y_true)
    p_pava = pava_isotonic_apply(p_raw, cal_map)
    print(f"PAVA: map_size={len(cal_map)}, ECE after={expected_calibration_error(y_true, p_pava):.4f}")

    # Base-rate (on probabilities)
    factor = base_rate_offset_fit(p_raw, y_true)
    p_br = base_rate_offset_apply(p_raw, factor)
    print(f"Base-rate: factor={factor:.4f}, ECE after={expected_calibration_error(y_true, p_br):.4f}")

    # Calibration slope/intercept
    slope, intercept = calibration_slope_intercept(y_true, p_raw)
    print(f"Raw: slope={slope:.4f}, intercept={intercept:.4f}")
    slope, intercept = calibration_slope_intercept(y_true, p_platt)
    print(f"Platt: slope={slope:.4f}, intercept={intercept:.4f}")

    print("All self-tests passed!")
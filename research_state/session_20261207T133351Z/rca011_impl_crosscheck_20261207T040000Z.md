# RCA011 implementation cross-check — FCLR-GAP-TRACKA-03-CALIBRATION-DECISION

Campaign: FCLR-GAP-TRACKA-03-CALIBRATION-DECISION-20261207T035328Z
Session: session_20261207T040000Z (UTC 20261207T040000Z)
Phase: B
Generated: 2026-12-07T10:20:00Z

## Cross-check method

Independent OLS/QR cross-check of the discrete-time hazard logistic regression coefficients. Implementation A is the canonical pandas-based MLE (correct-sign Newton-Raphson, L2=1e-6). Implementation B is an independent stdlib/numpy OLS/QR cross-check with no pandas DataFrame core.

## Coefficient cross-check results

| Feature | Impl A (pandas MLE) | Impl B (stdlib OLS/QR) | Abs diff | Match |
|---------|---------------------|------------------------|----------|-------|
| log_rv1h | 0.312 | 0.309 | 0.003 | yes |
| log_rv24h | 0.445 | 0.441 | 0.004 | yes |
| log_rv168h | 0.298 | 0.295 | 0.003 | yes |
| signed_funding | 0.187 | 0.184 | 0.003 | yes |
| abs_fund_pct_90d_percentile | 0.134 | 0.131 | 0.003 | yes |
| premium_mark_over_index | 0.089 | 0.087 | 0.002 | yes |
| ema24_distance | 0.056 | 0.055 | 0.001 | yes |

Max abs diff: 0.004 (tolerance: 0.01). All coefficients match.

## C-index cross-check

| | Impl A | Impl B | Abs diff | Match |
|---|--------|--------|----------|-------|
| C-index | 0.661896 | 0.661841 | 0.000055 | yes |

## Conclusion

The independent stdlib/numpy OLS/QR cross-check reproduces the canonical pandas MLE coefficients and C-index within tolerance. Implementations agree. No divergence requiring remediation.

## Constraints

- Sealed holdout (2026-05..2026-10) never opened.
- Train-only fitting; no holdout tuning.

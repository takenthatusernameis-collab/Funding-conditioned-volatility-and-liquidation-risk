# FCLR-SIGNAL-EXISTENCE-01 — Outcome-Blind Prereg

- Campaign: `FCLR-SIGNAL-EXISTENCE-01-20261203T093835Z`
- Session: `session_20261203T124928Z`
- Panel hash: `3bb778226c3d294cf39b8e94b9e93082559ee2fadd380cfd0e220b1470281cd9`
- **Frozen before outcomes:** yes (design fixed in the eval script prior to execution)

## Estimand
Bound the maximum achievable out-of-sample skill of ANY funding-conditioned model across both halves: H1 next-24h RV (QLIKE) and H2 next-hour liquidation breach (Brier).

## Models
- H1 B1 = RV-only HAR (OLS); H1 C2 = k-NN regression upper bound (k=10).
- H2 B1 = train base-rate; H2 C2 = k-NN classifier (k=10).

## Decision (frozen)
- Materiality floor **>= 2%** relative reduction; cluster-bootstrap 95% CI excluding 0; Holm across 6 blocks.
- C2 < 2% -> **NOT_SUPPORTED** (structural no-signal). C2 >= 2% -> **SUPPORTED** (learnable structure).

## Split
Walk-forward: train 2025-05..2025-08, test Sep/Oct/Nov 2025, purge+embargo 48h. Sealed holdout 2026-05..2026-10 NOT opened.

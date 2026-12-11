# Preregistration — FCLR-VOL-BACKFILL-01-20261210T133410Z

- Frozen (UTC): 2026-12-11T20:55:37Z
- Session: session_20261211T205004Z
- Status: FROZEN_PRE_OUTCOMES (before any test-month outcome computed or read)

- Backfill manifest json sha256: `6b65643c6b7baa678699ad1ff956496b116752079bfdc2b53ee3892b3bf7b943`
- Backfill manifest md sha256: `fee0e43bf17a67ffab90f9e7836c9445fc2a673d52d3dbda7b55bef89141d7ae`
- Corrected frontier recompute json sha256: `217ecc04f3f4065c8237f3b651f6ab39faa0d1d9f9e76bf3614b2636a25777bf`

## Design (pinned)
- Per-cell panels: panel_start=train_start-10d, panel_end=test_end+7d 23:00 incl.; never one global panel (2024-10 gap).
- Cells: 2024-03, 2024-04, 2024-05, 2025-01 (train 30d + 7d embargo + test month; see JSON).
- B0:[log_rv24h] (baseline only), B1:[log_rv1h,log_rv24h,log_rv168h], C1:B1+[signed_funding,abs_fund_pct], C2:C1+[premium,ema_dist]; EPS=1e-12.
- Estimator: corrected arm only (train-only standardization + smearing). fit_sealed forbidden.
- Primary: C2 vs B1 paired QLIKE @24h per cell; >=2% rel. materiality; joint day-block bootstrap 2000 reps, seed 20261114; Holm primary family = 4 cells.
- Secondary: {C1vsB1,C2vsC1} x horizons {6,24,72,168}h (32 tests), Holm; never promoted over primary. Targets rolling(h).sum().shift(-h) on squared hourly log returns.
- Verdict per cell SUPPORTED iff rel>=2% AND Holm-primary adj p<0.05 AND CI upper<0; overall SUPPORTED iff >=3/4 cells SUPPORTED. Train-adjacency disclosed; no pooled non-overlap claim.

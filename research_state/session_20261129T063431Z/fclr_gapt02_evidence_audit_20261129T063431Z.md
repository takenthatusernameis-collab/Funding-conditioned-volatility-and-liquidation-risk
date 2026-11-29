# FCLR-GAP-TRACKA-02 — Phase 4 Evidence Audit (session_20261129T063431Z)

**Experiment:** FCLR-GAP-TRACKA-02 — cross-sectional, open-interest-conditioned funding signal for next-24h observed liquidation intensity (rank-IC across the 9-coin universe) vs an RV + open-interest baseline.
**Session:** session_20261129T063431Z (UTC 20261129T063431Z)
**Audit pass:** true
**Unresolved blockers:** none
**Verdict:** NOT_SUPPORTED (matches eval)

## Reconciliation
- Phase 0 prereg `fclr_gapt02_prereg_20261129T063431Z.json`: frozen_before_outcomes=true, outcome_data_inspected_before_freeze=false, design.kind=walk_forward_cross_sectional_rankic_3block.
- Phase 2 eval `fclr_gapt02_eval_20261129T063431Z.json`: status CONFIRMATORY_COMPLETE, holdout_opened=true, n_forecasts=2160, 3 test blocks, 9 coins.
- Phase 3 recompute `fclr_gapt02_recompute_20261129T063431Z.json`: all_checks_match=true (10/10), sealed_holdout_read=false.

## Headline
- Baseline mean rank-IC: 0.8153601275435255
- Candidate mean rank-IC: 0.8153949629996733
- Difference (cand − base): 3.4835e-05 (floor +0.005) → materiality NOT met.
- Paired block-bootstrap 95% CI: [-5.40e-05, 1.39e-04] → includes 0.
- Holm FWER: no block rejected. Temporal stability: not stable.

## Conclusion
The open-interest-conditioned funding signal does not materially improve out-of-sample cross-sectional rank-IC for next-24h observed liquidation intensity beyond the RV+OI baseline. Honest verdict NOT_SUPPORTED preserved; no fabrication; sealed 2026-05..2026-10 holdout never read.
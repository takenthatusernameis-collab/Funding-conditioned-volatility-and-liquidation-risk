# Evidence Audit — FCLR-VOL-BACKFILL-01-20261210T133410Z

- Generated: 2026-12-12T08:10:00Z | Session: session_20261211T205004Z
- Campaign: FCLR-VOL-BACKFILL-01-20261210T133410Z (rank 0, READY_EXECUTE/ACTIVE)
- Gate binder: FCLR-VOL-BACKFILL-01 (added this session; post-start sessions fail closed)

## Artifact inventory

| Artifact | SHA-256 (json) | SHA-256 (md) |
|---|---|---|
| fclr_volbackfill01_backfill_manifest_20261211T205004Z | `6b65643c6b7baa678699ad1ff956496b116752079bfdc2b53ee3892b3bf7b943` | `fee0e43bf17a67ffab90f9e7836c9445fc2a673d52d3dbda7b55bef89141d7ae` |
| fclr_volbackfill01_frontier_recompute_20261211T205004Z | `217ecc04f3f4065c8237f3b651f6ab39faa0d1d9f9e76bf3614b2636a25777bf` | — |
| fclr_volbackfill01_prereg_20261211T205004Z | `493bc94f7d93175c92b623193bab05698c7d9ca57fb0f5e127ecf56e18a4ff4e` | — |
| fclr_volbackfill01_eval_20261211T205004Z | `4273983cb95a9db00b7bbf3e43870ab417732f76572a4c7d523dc782a184b340` | — |

## Backfill

- Expected files: 565 (15 fundingRate monthly + 550 premium/index daily 1h)
- Downloaded + verified: 565; skipped present + verified: 0; failed / unverified: 0
- All verified: True
- No failures. Manifest sidecars (.zip.sha256 / .csv.sha256) present.

## Corrected frontier recompute

- Method: recursive `**/*.csv` discovery (`_find_kline_csv` logic); file existence + row counts only
- No test-month outcome computed or read
- Never-tested cells: ['2024-03', '2024-04', '2024-05', '2025-01'] (n=4 ≥ 3 → confirmatory branch)
- Buffer weeks complete: all True; Warmups complete: all True
- Supersedes Step-B per-cell verdicts (flat-path counting bug)

## Preregistration

- Frozen (UTC): 2026-12-11T20:55:37Z
- Status: FROZEN_PRE_OUTCOMES (before any test-month outcome computed or read)
- Design: train-only standardization + smearing; fit_sealed forbidden; never one global panel (2024-10 gap)
- Primary: C2 vs B1 paired QLIKE @24h per cell; ≥2% rel. materiality; joint day-block bootstrap 2000 reps, seed 20261114; Holm primary family = 4 cells

## Eval results (all cells NOT_SUPPORTED)

| Cell | verdict | C2 vs B1 @24h holm_primary_adj p |
|---|---|---|
| 2024-03 | NOT_SUPPORTED | 0.324 |
| 2024-04 | NOT_SUPPORTED | 0.276 |
| 2024-05 | NOT_SUPPORTED | 0.369 |
| 2025-01 | NOT_SUPPORTED | 0.324 |

Overall verdict: NOT_SUPPORTED (primary C2 vs B1 @24h, ≥3/4 cells required)

## Independent recompute

- Recompute kind: independent_day_aggregate_bootstrap_reproduction
- n_checks: 531
- all_checks_match: true
- reproduces_eval: true
- Verdict: NOT_SUPPORTED
- Failed checks: []; stat failures: []

## Holdout / outcome integrity

- Holdout opened: false
- Outcome data read: false
- Fee sources read: false
- Prereg frozen before outcomes: true

## Conclusion

All Step A–D artifacts are present, verified, and internally consistent. The independent recompute reproduces the eval (all_checks_match=true). No holdout was opened and no outcome data was read before prereg freeze. Step E evidence audit is complete.

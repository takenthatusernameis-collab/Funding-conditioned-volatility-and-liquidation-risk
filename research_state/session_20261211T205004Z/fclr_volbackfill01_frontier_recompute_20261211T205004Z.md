# Frontier Recompute (corrected) — FCLR-VOL-BACKFILL-01

- Generated: 2026-12-11T20:54:40Z
- Campaign-feasible never-tested cells: ['2024-03', '2024-04', '2024-05', '2025-01'] (n=4)
- Buffer weeks complete: {'2024-03': True, '2024-04': True, '2024-05': True, '2025-01': True}
- Warmups complete: {'2024-03': True, '2024-04': True, '2024-05': True, '2025-01': True}
- Prior (buggy flat-path) frontier json sha256 actual: 1916daf2be80f64baa22c461fe47c42479c356cfb1117bc8e1ae10d11a6b0d4a

Method: recursive `**/*.csv` discovery (`_find_kline_csv` logic); file existence + row counts only. No test-month outcome computed or read.

This corrected recount supersedes the Step-B per-cell verdicts (flat-path counting bug); the aggregate feasible set agrees with `next_campaign_status.py`.

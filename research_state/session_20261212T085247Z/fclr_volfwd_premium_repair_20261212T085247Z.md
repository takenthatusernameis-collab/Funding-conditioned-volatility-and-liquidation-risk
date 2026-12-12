# Premium-cell quarantine + source repair — FCLR-VOL-FWD-01 (session_20261212T085247Z)

- Started: 2026-12-12T09:11:25Z  Finished: 2026-12-12T09:11:39Z
- Finding: pre-existing premiumIndexKlines 2026-11-01..07 cells (5 syms) held price-level closes (median |close| >> 0.05); upstream zips at identical URLs hold correct premium rates; row/ts-only backfill verify had skipped them
- Cells scanned: 420; corrupt/missing: 35; mark<=0 rows: 0; index<=0 rows: 0
- All repaired+verified: True
- Invalid pre-repair eval quarantined (json sha256 b45fd2ce…): its verdict is void.

Quarantined files moved to quarantine_corrupt_premium_<UTC>/ with sha256 in JSON; replacements re-downloaded from Binance Vision and value-verified (24 rows, median |close| <= 0.05).

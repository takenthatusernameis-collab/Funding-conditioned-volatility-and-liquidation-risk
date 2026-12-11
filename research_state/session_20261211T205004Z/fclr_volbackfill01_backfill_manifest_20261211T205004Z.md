# Backfill Manifest — FCLR-VOL-BACKFILL-01 (session_20261211T063849Z)

- Started: 2026-12-11T06:39:07Z  Finished: 2026-12-11T06:41:12Z
- Source: Binance Vision public archive (unauthenticated) (unauthenticated, sequential, 30s timeout, <=2 tries/file)
- Expected files: 565 (15 fundingRate monthly + 550 premium/index daily 1h)
- Downloaded+verified: 565; skipped present+verified: 0; failed/unverified: 0
- All verified: True

Layout mirrors existing cache cells: zip + extracted csv + bare-hex .zip.sha256/.csv.sha256 sidecars.
Every zip testzip-verified; CSV rows/timestamp-in-month checked per file (see JSON).

No failures.

# Preregistration — FCLR-VOL-FWD-02-20261212T091813Z (forward look 2, PREP freeze)

- Frozen: 2026-12-12T11:13:17Z, before any 2026-12 outcome computation (test month incomplete at freeze)
- Prereg JSON sha256: `2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d`
- Session: session_20261212T110244Z (PREP phase; EXECUTE session re-freezes identical design binding this sha)
- Forward cell: train 2026-10-25..2026-11-23, embargo 2026-11-24..30, test 2026-12-01..31, panel 2026-10-15..2027-01-07
- Estimator: corrected arm only (identical to look 1), eps 1e-12, train-only standardization + smearing
- Primary: C2 vs B1 paired QLIKE @24h, single test, sequential alpha_2 = 0.05/(2*3) = 0.008333...
- Materiality floor: >= 2% relative QLIKE reduction; bootstrap 2000 reps, seed 20261114, joint UTC-day blocks
- Verdicts: SUPPORTED_FORWARD_PILOT (all criteria) / NOT_SUPPORTED / INCONCLUSIVE (lineage failure)
- Status ceiling: FORWARD_LOOK_2_PILOT_COMPLETE — sequential single-blocks cannot pass the forecast gate (<3 blocks); pooled assessment only under a further preregistered amendment after >=3 looks
- Accrual: look 1 = 2026-11 EXECUTED NOT_SUPPORTED (alpha_1=0.025); look 3 = 2027-01 (k=3), own pre-outcome prereg

Bindings: backfill manifest json `10c6a44f…`, frontier json `79e9e82d…` py `0b692ee5…`, premium-check json `b413728c…`, look-1 prereg `b6a420be…`.

PREP state at freeze: backfill 1310 expected = 840 skipped-present-verified + 60 downloaded-verified (2026-12-08..11) + 410 FAILED/404 (27 future days x 15 + funding 2026-12 x5, unpublished); frontier incomplete from 2026-12-12 (135 symbol-days) + funding-2026-12 missing; premium value-check 290 cells, 0 flagged. No December target/outcome computed.

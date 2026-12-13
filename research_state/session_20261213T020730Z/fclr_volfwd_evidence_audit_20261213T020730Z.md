# Evidence Audit — FCLR-VOL-FWD-02-20261212T091813Z (session_20261213T020730Z)

- Generated: 2026-12-13T02:09:49Z | all_checks_match=True | phase=PREP (no outcomes)

## Checks

- Backfill remainder probe: expected=1310 skipped=900 downloaded=0 failed(404 remainder)=410
- Frontier: complete=False incomplete_symbol_days=135 funding_missing=['BTCUSDT:2026-12', 'ETHUSDT:2026-12', 'BNBUSDT:2026-12', 'SOLUSDT:2026-12', 'XRPUSDT:2026-12']
- Premium: checked=290 flagged=0 max_median|close|=0.000602775
- Prereg: FROZEN_PRE_OUTCOMES frozen_utc=2026-12-13T02:09:16Z sha256=5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0
- EXECUTE driver self-test: all_checks_match=True (10 checks)
- Staging helper self-test: all_checks_match=True (7 checks)

Next: EXECUTE forward look 2 in ONE fresh session on/after 2027-01-08 via fclr_volfwd_execute_driver (deps preflight -> backfill remainder -> frontier complete=true -> premium 0-flagged over 425 -> driver --build-prereg EXECUTE -> stage eval -> run eval -> driver recompute_pins -> stage+run recompute all_checks_match=true -> audit+trigger+frontier+handoff)

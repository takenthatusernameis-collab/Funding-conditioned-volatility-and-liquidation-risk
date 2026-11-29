# FCLR-FINAL-HOLDOUT-01 Outcome-Blind Prereg

**Session:** session_20261129T212047Z (20261129T212047Z)
**Campaign:** FCLR-FINAL-HOLDOUT-01-20261129T201453Z
**Frozen before outcomes:** true
**Outcome data inspected before freeze:** false
**Design:** confirmatory_holdout — next-24h RV forecast; primary C2 vs B1 on 24h QLIKE; secondaries C1 vs B1 and C2 vs C1; frozen 2% relative QLIKE materiality floor; Holm FWER alpha=0.05; paired circular block bootstrap (2000 reps, block=24h, seed=12345).
Train-only standardization fitted on dev 2025-05..2026-04; test on the sealed holdout 2026-05..2026-10 opened exactly once in phase 1. No network, no risk overlay, no re-run of closed arms.

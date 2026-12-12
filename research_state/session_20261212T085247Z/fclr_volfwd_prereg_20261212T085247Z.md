# Preregistration — FCLR-VOL-FWD-01-20261212T082446Z (forward look 1)

- Frozen: 2026-12-12T09:01:05Z, before any 2026-11 outcome computation
- Prereg JSON sha256: `b6a420bea57ca514a6420a0f45e7a2621a8d693c5689a7dd26fe7c1c2491a0fd`
- Session: session_20261212T085247Z
- Forward cell: train 2026-09-25..2026-10-24, embargo 2026-10-25..31, test 2026-11-01..30, panel 2026-09-15..2026-12-07
- Estimator: corrected arm only (identical to the retired disjoint-block campaign), eps 1e-12, train-only standardization + smearing
- Primary: C2 vs B1 paired QLIKE @24h, single test, sequential alpha_1 = 0.05/(1*2) = 0.025 (RESEARCH_PROMPT §17)
- Materiality floor: >= 2% relative QLIKE reduction; bootstrap 2000 reps, seed 20261114, joint UTC-day blocks
- Verdicts: SUPPORTED_FORWARD_PILOT (all criteria) / NOT_SUPPORTED / INCONCLUSIVE (lineage failure)
- Status ceiling: FORWARD_LOOK_1_PILOT_COMPLETE — one block cannot pass the forecast gate (<3 blocks)
- Accrual: look 2 = 2026-12 (k=2), look 3 = 2027-01 (k=3), each under its own pre-outcome prereg freeze

Bindings: backfill manifest json `0c3b506c…`, md `6d6d4b22…`; frontier recompute json `951217e3…`, py `d3ab3700…`.

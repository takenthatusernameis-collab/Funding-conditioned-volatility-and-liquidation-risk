# Evaluation — FCLR-VOL-FWD-01-20261212T082446Z

- Generated: 2026-12-12T09:05:51Z | Session: session_20261212T085247Z
- Prereg sha256: `b6a420bea57ca514a6420a0f45e7a2621a8d693c5689a7dd26fe7c1c2491a0fd` (frozen before outcomes)
- Overall verdict (primary C2 vs B1 @24h, look k=1 alpha=0.025): **NOT_SUPPORTED**
- Disclosure: Single forward look (k=1, alpha=0.025): status ceiling FORWARD_LOOK_1_PILOT_COMPLETE; one block cannot pass the forecast gate. Secondary horizons/contrasts never promoted over primary.

## Cell 2026-11-FWD1 — verdict NOT_SUPPORTED
- C2 vs B1 @24h: mean_diff=1.93168e+17 rel_reduction_pct=-4.497e+19 CI=[1.07229e+16,4.77232e+17] p_boot=0.001 holm_primary_adj=0.001 n=2928 days=30
- qa(C2) mean=1.93168e+17 qb(B1) mean=0.429539 MAE C2=0.000787435 B1=0.00079917
- per-symbol mean_diff: BNBUSDT=-0.06817(n=552), BTCUSDT=-0.04688(n=552), ETHUSDT=-0.03726(n=552), SOLUSDT=-0.05399(n=552), XRPUSDT=7.856e+17(n=720)

## Secondary horizons (descriptive, Holm within secondary family; never promoted)
- 2026-11-FWD1 C1_vs_B1 @6h: rel=0.6498% CI=[-0.02267,0.01111] p=0.546 holm_sec=0.546
- 2026-11-FWD1 C2_vs_C1 @6h: rel=-3.106e+139% CI=[3.769e+135,6.732e+137] p=0.001 holm_sec=0.009000000000000001
- 2026-11-FWD1 C1_vs_B1 @72h: rel=-2.036% CI=[-0.0008226,0.01121] p=0.089 holm_sec=0.178
- 2026-11-FWD1 C2_vs_C1 @72h: rel=-6.74e+82% CI=[3.792e+76,5.301e+80] p=0.001 holm_sec=0.009000000000000001
- 2026-11-FWD1 C1_vs_B1 @168h: rel=-1.691% CI=[0.0006009,0.01089] p=0.033 holm_sec=0.132
- 2026-11-FWD1 C2_vs_C1 @168h: rel=-7.903e+87% CI=[4.479e+81,9.137e+85] p=0 holm_sec=0.0

## Overall verdict: **NOT_SUPPORTED**

# Evaluation — FCLR-VOL-FWD-01-20261212T082446Z

- Generated: 2026-12-12T09:11:46Z | Session: session_20261212T085247Z
- Prereg sha256: `b6a420bea57ca514a6420a0f45e7a2621a8d693c5689a7dd26fe7c1c2491a0fd` (frozen before outcomes)
- Overall verdict (primary C2 vs B1 @24h, look k=1 alpha=0.025): **NOT_SUPPORTED**
- Disclosure: Single forward look (k=1, alpha=0.025): status ceiling FORWARD_LOOK_1_PILOT_COMPLETE; one block cannot pass the forecast gate. Secondary horizons/contrasts never promoted over primary.

## Cell 2026-11-FWD1 — verdict NOT_SUPPORTED
- C2 vs B1 @24h: mean_diff=-0.014949 rel_reduction_pct=3.344 CI=[-0.0904311,0.043398] p_boot=0.731 holm_primary_adj=0.731 n=3600 days=30
- qa(C2) mean=0.432113 qb(B1) mean=0.447062 MAE C2=0.000725227 B1=0.000736668
- per-symbol mean_diff: BNBUSDT=-0.05028(n=720), BTCUSDT=-0.009875(n=720), ETHUSDT=0.01804(n=720), SOLUSDT=-0.01842(n=720), XRPUSDT=-0.0142(n=720)

## Secondary horizons (descriptive, Holm within secondary family; never promoted)
- 2026-11-FWD1 C1_vs_B1 @6h: rel=0.6498% CI=[-0.02267,0.01111] p=0.546 holm_sec=1.0
- 2026-11-FWD1 C2_vs_C1 @6h: rel=3.129% CI=[-0.1152,0.05953] p=0.58 holm_sec=1.0
- 2026-11-FWD1 C1_vs_B1 @72h: rel=-2.036% CI=[-0.0008226,0.01121] p=0.089 holm_sec=0.8009999999999999
- 2026-11-FWD1 C2_vs_C1 @72h: rel=7.986% CI=[-0.05021,0.005533] p=0.133 holm_sec=1.0
- 2026-11-FWD1 C1_vs_B1 @168h: rel=-1.691% CI=[0.0006009,0.01089] p=0.033 holm_sec=0.363
- 2026-11-FWD1 C2_vs_C1 @168h: rel=-0.8005% CI=[-0.02298,0.0279] p=0.792 holm_sec=1.0

## Overall verdict: **NOT_SUPPORTED**

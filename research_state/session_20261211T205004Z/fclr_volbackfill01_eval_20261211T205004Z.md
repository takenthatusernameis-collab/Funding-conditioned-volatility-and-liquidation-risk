# Evaluation — FCLR-VOL-BACKFILL-01-20261210T133410Z

- Generated: 2026-12-11T21:22:28Z | Session: session_20261211T205004Z
- Prereg sha256: `493bc94f7d93175c92b623193bab05698c7d9ca57fb0f5e127ecf56e18a4ff4e` (frozen before outcomes)
- Overall verdict (primary C2 vs B1 @24h, >=3/4 cells): **NOT_SUPPORTED**
- Disclosure: Cells are independent evaluations; windows are train-adjacent (e.g. 2024-04 train overlaps 2024-03 test) -- no pooled non-overlap claim. Secondary horizons/contrasts never promoted over primary.

## Cell 2024-03 — verdict NOT_SUPPORTED
- C2 vs B1 @24h: mean_diff=-0.0206005 rel_reduction_pct=4.768 CI=[-0.054146,0.0020452] p_boot=0.114 holm_primary_adj=0.324 n=3720 days=31
- qa(C2) mean=0.411493 qb(B1) mean=0.432094 MAE C2=0.00141813 B1=0.00141518
- per-symbol mean_diff: BNBUSDT=-0.03006(n=744), BTCUSDT=-0.01182(n=744), ETHUSDT=-0.01981(n=744), SOLUSDT=-0.01782(n=744), XRPUSDT=-0.02349(n=744)

## Cell 2024-04 — verdict NOT_SUPPORTED
- C2 vs B1 @24h: mean_diff=0.041292 rel_reduction_pct=-10.48 CI=[-0.0014265,0.0998971] p_boot=0.069 holm_primary_adj=0.276 n=3600 days=30
- qa(C2) mean=0.435187 qb(B1) mean=0.393895 MAE C2=0.00152466 B1=0.00148911
- per-symbol mean_diff: BNBUSDT=0.1595(n=720), BTCUSDT=0.02489(n=720), ETHUSDT=0.02212(n=720), SOLUSDT=-0.008049(n=720), XRPUSDT=0.007997(n=720)

## Cell 2024-05 — verdict NOT_SUPPORTED
- C2 vs B1 @24h: mean_diff=-0.0216453 rel_reduction_pct=4.571 CI=[-0.0624816,0.0328581] p_boot=0.369 holm_primary_adj=0.369 n=3720 days=31
- qa(C2) mean=0.451875 qb(B1) mean=0.47352 MAE C2=0.000664729 B1=0.000767038
- per-symbol mean_diff: BNBUSDT=-0.04038(n=744), BTCUSDT=-0.04845(n=744), ETHUSDT=0.02709(n=744), SOLUSDT=0.003948(n=744), XRPUSDT=-0.05043(n=744)

## Cell 2025-01 — verdict NOT_SUPPORTED
- C2 vs B1 @24h: mean_diff=0.0233216 rel_reduction_pct=-6.517 CI=[-0.00475978,0.0556423] p_boot=0.108 holm_primary_adj=0.324 n=3720 days=31
- qa(C2) mean=0.381199 qb(B1) mean=0.357877 MAE C2=0.00115768 B1=0.00114052
- per-symbol mean_diff: BNBUSDT=-0.003849(n=744), BTCUSDT=-0.007069(n=744), ETHUSDT=0.001277(n=744), SOLUSDT=0.08671(n=744), XRPUSDT=0.03954(n=744)

## Secondary horizons (descriptive, Holm within secondary family; never promoted)
- 2024-03 C1_vs_B1 @6h: rel=1.784% CI=[-0.03334,0.00365] p=0.388 holm_sec=1.0
- 2024-03 C2_vs_C1 @6h: rel=-0.6955% CI=[0.0007285,0.008566] p=0.018 holm_sec=0.63
- 2024-03 C1_vs_B1 @72h: rel=2.006% CI=[-0.01334,-0.00187] p=0.003 holm_sec=0.108
- 2024-03 C2_vs_C1 @72h: rel=0.3726% CI=[-0.01604,0.01357] p=0.949 holm_sec=1.0
- 2024-03 C1_vs_B1 @168h: rel=-23.84% CI=[0.033,0.09467] p=0 holm_sec=0.0
- 2024-03 C2_vs_C1 @168h: rel=1.855% CI=[-0.01393,0.0008005] p=0.1 holm_sec=1.0
- 2024-04 C1_vs_B1 @6h: rel=-6.264% CI=[-0.01107,0.1126] p=0.152 holm_sec=1.0
- 2024-04 C2_vs_C1 @6h: rel=2.378% CI=[-0.04231,0.002326] p=0.101 holm_sec=1.0
- 2024-04 C1_vs_B1 @72h: rel=-3.266% CI=[-0.04457,0.08694] p=0.707 holm_sec=1.0
- 2024-04 C2_vs_C1 @72h: rel=-0.3791% CI=[-0.002863,0.007205] p=0.527 holm_sec=1.0
- 2024-04 C1_vs_B1 @168h: rel=2.15% CI=[-0.08815,0.08381] p=0.886 holm_sec=1.0
- 2024-04 C2_vs_C1 @168h: rel=-0.8188% CI=[-0.0006247,0.006315] p=0.138 holm_sec=1.0
- 2024-05 C1_vs_B1 @6h: rel=0.3378% CI=[-0.01228,0.01225] p=0.634 holm_sec=1.0
- 2024-05 C2_vs_C1 @6h: rel=-4.379% CI=[-0.02775,0.118] p=0.52 holm_sec=1.0
- 2024-05 C1_vs_B1 @72h: rel=5.519% CI=[-0.03255,-0.01254] p=0 holm_sec=0.0
- 2024-05 C2_vs_C1 @72h: rel=5.887% CI=[-0.04381,-0.003443] p=0.022 holm_sec=0.748
- 2024-05 C1_vs_B1 @168h: rel=10.08% CI=[-0.05372,-0.03796] p=0 holm_sec=0.0
- 2024-05 C2_vs_C1 @168h: rel=5.423% CI=[-0.04381,0.0006629] p=0.055 holm_sec=1.0
- 2025-01 C1_vs_B1 @6h: rel=-0.007852% CI=[-0.004204,0.004523] p=0.992 holm_sec=1.0
- 2025-01 C2_vs_C1 @6h: rel=-1.175% CI=[-0.01149,0.02986] p=0.554 holm_sec=1.0
- 2025-01 C1_vs_B1 @72h: rel=-0.7123% CI=[-0.01191,0.02379] p=0.823 holm_sec=1.0
- 2025-01 C2_vs_C1 @72h: rel=-4.651% CI=[0.001842,0.03712] p=0.025 holm_sec=0.8
- 2025-01 C1_vs_B1 @168h: rel=-25.7% CI=[0.04395,0.1699] p=0 holm_sec=0.0
- 2025-01 C2_vs_C1 @168h: rel=0.133% CI=[-0.005252,0.00356] p=0.769 holm_sec=1.0

## Overall verdict: **NOT_SUPPORTED**

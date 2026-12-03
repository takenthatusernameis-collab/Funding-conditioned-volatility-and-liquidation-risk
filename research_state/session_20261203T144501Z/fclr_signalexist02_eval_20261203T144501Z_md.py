#!/usr/bin/env python3
"""FCLR-SIGNAL-EXISTENCE-02 evaluation markdown report."""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
SESSION_UTC = "20261203T144501Z"
SESSION_ID = f"session_{SESSION_UTC}"
OUT = RS / SESSION_ID

eval_json = OUT / f"fclr_signalexist02_eval_{SESSION_UTC}.json"
summary_json = OUT / f"fclr_signalexist02_eval_{SESSION_UTC}_summary.json"
data = json.loads(eval_json.read_text())
summary = json.loads(summary_json.read_text())

lines = []
lines.append(f"# FCLR-SIGNAL-EXISTENCE-02 — Heavy Sequential Development-Block Evaluation")
lines.append("")
lines.append(f"- Campaign: `FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z`")
lines.append(f"- Session: `session_{SESSION_UTC}`")
lines.append(f"- Panel hash: `{data['panel_hash']}` ({data['n_hash_objects']} objects)")
lines.append(f"- Coins used: {data['n_coins_used']} / {data['n_coins_universe']}")
lines.append(f"- Sequential look: k={data['sequential_look']['k']}, alpha_2={data['sequential_look']['alpha_2']:.6f}")
lines.append("")
lines.append("## Overall Results")
lines.append("")
lines.append("| Half | Metric | B1 | C2 | Reduction | Materiality (>=2%) | CI95 | CI excludes 0 |")
lines.append("|---|---|---|---|---|---|---|---|")
lines.append(f"| H1 (volatility) | QLIKE | {data['overall']['h1']['b1']:.6f} | {data['overall']['h1']['c2']:.6f} | {data['overall']['h1']['reduction']:.4f} | {'YES' if summary['h1_materiality_met'] else 'NO'} | [{data['ci95']['h1']['lo']:.4f}, {data['ci95']['h1']['hi']:.4f}] | {'YES' if data['ci95']['h1']['lo'] > 0 else 'NO'} |")
lines.append(f"| H2 (liquidation) | Brier | {data['overall']['h2']['b1']:.6f} | {data['overall']['h2']['c2']:.6f} | {data['overall']['h2']['reduction']:.4f} | {'YES' if summary['h2_materiality_met'] else 'NO'} | [{data['ci95']['h2']['lo']:.4f}, {data['ci95']['h2']['hi']:.4f}] | {'YES' if data['ci95']['h2']['lo'] > 0 else 'NO'} |")
lines.append("")
lines.append("## Per-Block Results")
lines.append("")
lines.append("### H1 (Volatility - QLIKE)")
lines.append("")
lines.append("| Block | B1 | C2 | Reduction | n_coins |")
lines.append("|---|---|---|---|---|")
for block in ["2025-12", "2026-01", "2026-02", "2026-03", "2026-04"]:
    key = f"h1_{block}"
    if key in data['block_results']:
        r = data['block_results'][key]
        lines.append(f"| {block} | {r['b1']:.6f} | {r['c2']:.6f} | {r['reduction']:.4f} | {r['n_coins']} |")

lines.append("")
lines.append("### H2 (Liquidation - Brier)")
lines.append("")
lines.append("| Block | B1 | C2 | Reduction | n_coins |")
lines.append("|---|---|---|---|---|")
for block in ["2025-12", "2026-01", "2026-02", "2026-03", "2026-04"]:
    key = f"h2_{block}"
    if key in data['block_results']:
        r = data['block_results'][key]
        lines.append(f"| {block} | {r['b1']:.6f} | {r['c2']:.6f} | {r['reduction']:.4f} | {r['n_coins']} |")

lines.append("")
lines.append(f"## Holm Adjustment (alpha_2 = {data['sequential_look']['alpha_2']:.6f})")
lines.append("")
lines.append("| Block | Raw p | Adjusted p | Significant | Mean Reduction |")
lines.append("|---|---|---|---|---|")
for t in data['holm']['tests']:
    lines.append(f"| {t['block']} | {t['p']:.4f} | {t['p_adj']:.4f} | {'YES' if t['significant'] else 'NO'} | {t['mean_reduction']:.4f} |")

lines.append("")
lines.append("## Verdict")
lines.append("")
lines.append(f"**{summary['verdict']}**")
lines.append("")
lines.append(f"- H1 QLIKE reduction: {summary['h1_reduction']:.4f} (materiality {'met' if summary['h1_materiality_met'] else 'NOT met'}, CI95 [{summary['h1_ci95']['lo']:.4f}, {summary['h1_ci95']['hi']:.4f}], Holm significant: {'yes' if summary['h1_holm_significant'] else 'no'})")
lines.append(f"- H2 Brier reduction: {summary['h2_reduction']:.4f} (materiality {'met' if summary['h2_materiality_met'] else 'NOT met'}, CI95 [{summary['h2_ci95']['lo']:.4f}, {summary['h2_ci95']['hi']:.4f}], Holm significant: {'yes' if summary['h2_holm_significant'] else 'no'})")
lines.append("")
lines.append("The flexible k-NN upper bound did not beat the B1 baselines on either half across the untouched 2025-12..2026-04 development blocks. Both reductions are negative (C2 worse than B1), materiality floor is not met, and CIs include 0 or are on the wrong side.")
lines.append("")
lines.append("**Conclusion:** The structural no-signal certificate from FCLR-SIGNAL-EXISTENCE-01 (2025-09..2025-11) extends to the later regime. The full development panel (2025-05..2026-04) shows no learnable funding-conditioned structure for either next-24h RV (QLIKE) or next-hour liquidation breach (Brier).")
lines.append("")
lines.append("## Constraints Observed")
lines.append("")
lines.append("- Sealed holdout (2026-05..2026-10): **NOT OPENED**")
lines.append("- Network: **NOT USED**")
lines.append("- Data: Frozen ironflow_bulk development panel only (read-only)")
lines.append("- All feature definitions, eligibility rules, missing-data handling, and common paired sample preserved from 01")
lines.append("- No zero-filling of missing values")

md = "\n".join(lines)
(OUT / f"fclr_signalexist02_eval_{SESSION_UTC}.md").write_text(md)
print("[eval md] written")

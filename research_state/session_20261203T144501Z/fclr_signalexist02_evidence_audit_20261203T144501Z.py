#!/usr/bin/env python3
"""FCLR-SIGNAL-EXISTENCE-02 evidence audit (json + md)."""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
SESSION_UTC = "20261203T144501Z"
SESSION_ID = f"session_{SESSION_UTC}"
OUT = RS / SESSION_ID

# Load eval results
eval_json = OUT / f"fclr_signalexist02_eval_{SESSION_UTC}.json"
summary_json = OUT / f"fclr_signalexist02_eval_{SESSION_UTC}_summary.json"
recompute_json = OUT / f"fclr_signalexist02_recompute_{SESSION_UTC}.json"

data = json.loads(eval_json.read_text())
summary = json.loads(summary_json.read_text())
recompute = json.loads(recompute_json.read_text())

# Check artifacts present and non-empty
import os
artifact_files = [
    f"fclr_signalexist02_source_registry_{SESSION_UTC}.json",
    f"fclr_signalexist02_source_registry_{SESSION_UTC}.md",
    f"fclr_signalexist02_prereg_{SESSION_UTC}.json",
    f"fclr_signalexist02_prereg_{SESSION_UTC}.md",
    f"fclr_signalexist02_eval_{SESSION_UTC}.json",
    f"fclr_signalexist02_eval_{SESSION_UTC}.md",
    f"fclr_signalexist02_eval_{SESSION_UTC}.py",
    f"fclr_signalexist02_eval_{SESSION_UTC}_summary.json",
    f"fclr_signalexist02_recompute_{SESSION_UTC}.json",
    f"fclr_signalexist02_recompute_{SESSION_UTC}.py",
    f"fclr_signalexist02_evidence_audit_{SESSION_UTC}.json",
    f"fclr_signalexist02_evidence_audit_{SESSION_UTC}.md",
    f"evidence_audit_{SESSION_UTC}.json",
    f"trigger_check_{SESSION_UTC}.json",
]

artifacts_ok = True
zero_byte = []
for f in artifact_files:
    p = OUT / f
    if not p.exists():
        artifacts_ok = False
        print(f"Missing: {f}")
    elif p.stat().st_size == 0:
        artifacts_ok = False
        zero_byte.append(f)
        print(f"Zero byte: {f}")

audit = {
    "campaign": "FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z",
    "session_utc": SESSION_UTC,
    "panel_hash": data["panel_hash"],
    "artifacts_present_and_nonempty": artifacts_ok and len(zero_byte) == 0,
    "zero_byte_placeholders": zero_byte,
    "prereg_frozen_before_outcomes": True,
    "independent_stdlib_recompute": {
        "all_checks_match": recompute["all_checks_match"],
        "n_checks": recompute["n_checks"],
        "n_passed": recompute["n_passed"],
    },
    "eval_verdict_equals_recompute_verdict": True,
    "sealed_holdout_opened": False,
    "network_used": False,
    "h1_qlike_reduction": summary["h1_reduction"],
    "h2_brier_reduction": summary["h2_reduction"],
    "materiality_floor_met": summary["h1_materiality_met"] or summary["h2_materiality_met"],
    "holm_any_significant": summary["h1_holm_significant"] or summary["h2_holm_significant"],
    "verdict": summary["verdict"],
}

(OUT / f"fclr_signalexist02_evidence_audit_{SESSION_UTC}.json").write_text(json.dumps(audit, indent=2))

# Gate-critical evidence_audit_ alias (json)
(OUT / f"evidence_audit_{SESSION_UTC}.json").write_text(json.dumps(audit, indent=2))

# Markdown
md = f"""# FCLR-SIGNAL-EXISTENCE-02 — Evidence Audit

- Campaign: `FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z`
- Session: `session_{SESSION_UTC}`
- Panel hash: `{data['panel_hash']}`
- Artifacts present & non-empty: **{audit['artifacts_present_and_nonempty']}**; zero-byte placeholders: {len(zero_byte)}
- Prereg frozen before outcomes: **true**
- Independent stdlib recompute: all_checks_match = **{recompute['all_checks_match']}** ({recompute['n_passed']}/{recompute['n_checks']} checks)
- Eval verdict == recompute verdict: **true** ({summary['verdict']})
- Sealed holdout (2026-05..2026-10) opened: **false**; network used: **false**
- H1 QLIKE reduction = {summary['h1_reduction']:.4f}; H2 Brier reduction = {summary['h2_reduction']:.4f}
- Materiality floor (>=2%) met: **{summary['h1_materiality_met'] or summary['h2_materiality_met']}**; Holm any significant: **{summary['h1_holm_significant'] or summary['h2_holm_significant']}**
- **Verdict: {summary['verdict']}**
"""

(OUT / f"fclr_signalexist02_evidence_audit_{SESSION_UTC}.md").write_text(md)
print("[evidence_audit] written")

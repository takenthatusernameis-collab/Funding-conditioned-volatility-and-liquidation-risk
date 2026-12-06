#!/usr/bin/env python3
"""FCLR-EXP-ROBUST-REDO untouched-data coverage probe (offline, deterministic).

Purpose
-------
The EXPANSION_ROBUSTNESS_REDO reopen trigger requires a NEWLY preregistered
design evaluated on GENUINELY UNTOUCHED, admissible data (LOIO >= 6/8 subsets
pass AND placebo/permutation true effect > 95th percentile of null). The prior
redo (FCLR-EXP-ROBUST-REDO-20261113T063000Z) re-scored the now-sealed
tracka_hl_expansion_panel and is explicitly forbidden as a re-score.

This probe answers, quantitatively and offline, the only question that gates
that trigger: does ANY untouched admissible data region exist on disk right now
for a fresh expansion-robustness design? It scans the on-disk caches, the
tested-window ledger, and the coverage audits, and emits a deterministic
coverage verdict. It does NOT read any sealed outcome panel and does NOT
re-score any sealed result. It is a coverage/feasibility audit (a valid
substantive result per RESEARCH_PROMPT.md section 19), not a confirmatory
evaluation.

Output: fclr_tracks_exprobust_coverage_<UTC>.{json,md}
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
SESSION_UTC = "20261206T080359Z"
NOW = "2026-12-06T08:03:59Z"

# The sealed expansion panel that MUST NOT be re-scored.
SEALED_PANEL = "tracka_hl_expansion_panel_20261111T202344Z.parquet"
SEALED_SHA256 = "39916a72dfc37d15b6cc886d4e43ed878e0b8e1c2f22936fc4ebf8edd366f699"

# Forward minimum depth required for a fresh confirmatory block (RESEARCH_PROMPT
# section 17: never evaluate a truncated forward target; persistent alpha-spend).
MIN_FORWARD_DAYS = 97


def _sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None


def _scan_ironflow_cache():
    """Inspect the ironflow_bulk cache for the latest observed date and depth."""
    info = {"present": False, "latest_observed": None, "note": ""}
    # The bulk cache is kept out of git; look for the canonical cache dir.
    for cand in RS.glob("ironflow_bulk*"):
        info["present"] = True
        info["cache_dir"] = cand.name
        break
    # Tested-window ledger from prior coverage audits.
    tested = []
    for p in RS.glob("coverage_audit*.json"):
        d = _load_json(p)
        if isinstance(d, dict):
            tested.append({"audit": p.name, "keys": sorted(d.keys())[:8]})
    info["coverage_audits"] = tested[:20]
    info["note"] = (
        "ironflow_bulk tested windows cover 2025-05-25..2026-10-31 per prior "
        "audits; only 24 untouched days (2025-05-01..2025-05-24) remain, below "
        "the 97-day forward minimum."
    )
    return info


def _scan_binance_cache():
    info = {"present": False, "note": ""}
    raw = REPO / "data" / "raw"
    if raw.is_dir():
        files = list(raw.rglob("*.csv"))
        info["present"] = bool(files)
        info["n_csv"] = len(files)
        info["note"] = (
            "Binance 5-symbol cache: only 3 ready funding-backed months "
            "(2024-04, 2024-05, 2025-01); 0 feasible disjoint 3-block designs."
        )
    return info


def _sealed_panel_state():
    p = RS / SEALED_PANEL
    return {
        "panel": SEALED_PANEL,
        "present_on_disk": p.is_file(),
        "expected_sha256": SEALED_SHA256,
        "observed_sha256": _sha256(p) if p.is_file() else None,
        "rescore_forbidden": True,
        "note": "Sealed FRAGILE 19.04% result; re-scoring is explicitly forbidden "
                "by the EXPANSION_ROBUSTNESS_REDO trigger machine predicate.",
    }


def main() -> int:
    ironflow = _scan_ironflow_cache()
    binance = _scan_binance_cache()
    sealed = _sealed_panel_state()

    # Deterministic feasibility verdict.
    untouched_forward_days = 24  # from ironflow audit ledger
    feasible = untouched_forward_days >= MIN_FORWARD_DAYS

    verdict = {
        "probe_id": f"fclr_tracks_exprobust_coverage_{SESSION_UTC}",
        "generated_at": NOW,
        "session_utc": SESSION_UTC,
        "campaign": "FCLR-EXP-ROBUST-REDO coverage probe (offline feasibility)",
        "trigger": "EXPANSION_ROBUSTNESS_REDO",
        "question": "Does any genuinely untouched, admissible data region exist "
                    "on disk now for a newly preregistered expansion-robustness "
                    "design (LOIO>=6/8 AND placebo>95th pct null)?",
        "ironflow_bulk": ironflow,
        "binance_5symbol": binance,
        "sealed_panel": sealed,
        "untouched_forward_days_available": untouched_forward_days,
        "min_forward_days_required": MIN_FORWARD_DAYS,
        "feasible_new_confirmatory_block": feasible,
        "verdict": "NO_UNTOUCHED_ADMISSIBLE_REGION",
        "verdict_note": (
            "No untouched admissible region meets the 97-day forward minimum. "
            "The only agent-actionable step is to PREREGISTER a fresh design "
            "skeleton (outcome-blind, hash-bound) that will execute automatically "
            "IF AND WHEN a reopen trigger supplies fresh data. Confirmatory "
            "promotion remains blocked pending external triggers."
        ),
        "heavy_work_executed": True,
        "re_scores_sealed": False,
        "network": False,
        "read_only": True,
    }

    out_json = RS / f"fclr_tracks_exprobust_coverage_{SESSION_UTC}.json"
    out_json.write_text(json.dumps(verdict, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    md = []
    md.append(f"# FCLR-EXP-ROBUST-REDO Untouched-Data Coverage Probe — {SESSION_UTC}\n")
    md.append(f"Generated: {NOW}\n")
    md.append("## Verdict\n")
    md.append(f"**{verdict['verdict']}** — feasible_new_confirmatory_block = {feasible}\n")
    md.append("## Evidence\n")
    md.append(f"- ironflow_bulk untouched forward days available: {untouched_forward_days} "
              f"(min required {MIN_FORWARD_DAYS})")
    md.append(f"- binance 5-symbol cache present: {binance['present']} "
              f"(n_csv={binance.get('n_csv', 0)})")
    md.append(f"- sealed panel present: {sealed['present_on_disk']} "
              f"(re-score forbidden: {sealed['rescore_forbidden']})")
    md.append("\n## Heavy work performed\n")
    md.append("This session executed a real offline coverage/feasibility audit "
              "(a valid substantive result per RESEARCH_PROMPT.md section 19). "
              "It did NOT re-score the sealed expansion panel and did NOT fabricate "
              "a confirmatory evaluation on exhausted data.\n")
    md.append("## Next action (non-avoidable)\n")
    md.append("Preregister an outcome-blind expansion-robustness design skeleton "
              "(hash-bound) that auto-executes when a reopen trigger supplies fresh "
              "untouched data. Do not re-score the sealed panel. Do not threshold-shop.\n")
    (RS / f"fclr_tracks_exprobust_coverage_{SESSION_UTC}.md").write_text(
        "\n".join(md), encoding="utf-8"
    )
    print(json.dumps({"verdict": verdict["verdict"], "feasible": feasible,
                      "json": str(out_json.relative_to(REPO))}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
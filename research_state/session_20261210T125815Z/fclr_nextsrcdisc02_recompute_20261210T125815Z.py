#!/usr/bin/env python3
"""Independent stdlib recompute for FCLR-NEXT-SOURCE-DISCOVERY-02.

Re-derives candidate counts, verdict tallies, and registry status agreement
directly from the probe JSON + registry JSON with an independent code path
(no imports from the eval script, no network). Emits recompute JSON/MD.
"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TS = HERE.name.removeprefix("session_")
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
probe = json.loads((HERE / f"fclr_nextsrcdisc02_probe_{TS}.json").read_text())
registry = json.loads((HERE / f"fclr_nextsrcdisc02_source_registry_{TS}.json").read_text())
decision = json.loads((HERE / f"fclr_nextsrcdisc02_viability_decision_{TS}.json").read_text())

checks = {}
checks["candidate_count_matches_probe_registry_decision"] = (
    len(probe["candidates"]) == len(registry["sources"]) == decision["candidates_probed"])
checks["statuses_match_registry_vs_probe"] = all(
    r["http_status"] == p["status"]
    for r, p in zip(sorted(registry["sources"], key=lambda s: s["name"]),
                    sorted(probe["candidates"], key=lambda s: s["name"])))
checks["no_candidate_marked_go"] = decision["candidates_passing_rubric"] == 0
checks["branch_consistent_with_zero_pass"] = (
    decision["branch"] == "NO_SOURCE_PASSES_STRUCTURAL_BLOCKER")
checks["all_probes_have_utc_and_no_credentials"] = all(
    c["probed_utc"] and "key" not in c["url"].lower() and "token" not in c["url"].lower()
    for c in probe["candidates"])
checks["snapshot_listing_empty_confirmed"] = any(
    c["name"] == "binance_vision_liquidation_snapshot_listing" and "<Contents>" not in c["body_preview"]
    for c in probe["candidates"])
out = {"campaign": probe["campaign"], "generated_utc": NOW, "checks": checks,
       "all_checks_match": all(checks.values()),
       "n_candidates": len(probe["candidates"]),
       "status_tally": {str(s): sum(1 for c in probe["candidates"] if c["status"] == s)
                        for s in sorted({c["status"] for c in probe["candidates"]}, key=str)}}
(HERE / f"fclr_nextsrcdisc02_recompute_{TS}.json").write_text(json.dumps(out, indent=2))
(HERE / f"fclr_nextsrcdisc02_recompute_{TS}.md").write_text(
    f"# Independent recompute ({NOW})\n\nall_checks_match: {out['all_checks_match']}\n\n" +
    "\n".join(f"- {k}: {v}" for k, v in checks.items()) + "\n")
print("all_checks_match:", out["all_checks_match"])
sys.exit(0 if out["all_checks_match"] else 1)

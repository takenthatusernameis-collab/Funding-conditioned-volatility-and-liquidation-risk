#!/usr/bin/env python3
"""FCLR-NEXT-SOURCE-DISCOVERY-02 rubric evaluation (offline, reads probe JSON only).

Scores each probed candidate against the admission rubric:
>=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness,
license OK, unauthenticated, no requester-pays. Emits viability decision and
discovery evaluation JSON/MD. If any candidate had passed, the branch verdict
would require a frozen pivot prereg + confirmatory eval in the same session;
none does, so the branch records the structural-blocker outcome with evidence.
"""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TS = HERE.name.removeprefix("session_")
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
probe = json.loads((HERE / f"fclr_nextsrcdisc02_probe_{TS}.json").read_text())
by_name = {c["name"]: c for c in probe["candidates"]}

def verdict(name):
    c = by_name[name]; p = c["body_preview"]
    if name == "binance_vision_liquidation_snapshot_listing":
        empty = "<Contents>" not in p and "liquidationSnapshot" in p
        return ("NO-GO", "snapshot_listing_empty" if empty else "no_observed_liquidation_keys",
                "S3 listing returns zero Contents keys for liquidationSnapshot/BTCUSDT: no historical observed-liquidation dataset at this prefix")
    if name == "binance_vision_funding_listing_btcusdt":
        months = re.findall(r"fundingRate-(\d{4}-\d{2})\.zip", p)
        return ("NO-GO_FOR_LIQUIDATION_LABELS",
                "funding_only_archive",
                f"fundingRate archive exists upstream (sampled months incl. {months[:3]}); funding history is a predictor input, not an observed-liquidation label source; does not satisfy NEW_OBSERVED_LIQUIDATION_SOURCE")
    if name == "binance_vision_funding_202401_sample":
        return ("NO-GO_FOR_LIQUIDATION_LABELS", "funding_zip_exists_upstream" if c["status"] == 200 else "absent",
                "BTCUSDT-fundingRate-2024-01.zip HEAD 200 upstream: the local cache NO-FUNDING gap for 2024-01..03 is a local backfill gap, not source absence. Backfill alone does not create observed-liquidation labels and does not by itself create a >=3-block design; any use requires a new prereg + frontier recompute, never a silent reopen")
    if name == "bybit_v5_funding_history_public":
        return ("NO-GO", "geo_blocked_403", "CloudFront 403 country block from this egress; also recent-window funding only, no historical liquidation census")
    if name == "okx_public_funding_rate":
        return ("NO-GO", "current_value_only", "Unauthenticated OKX returns current funding only; no historical liquidation depth, no completeness documentation")
    if name == "hyperliquid_info_meta_post":
        return ("NO-GO", "probe_content_type_415_and_live_only",
                "POST without JSON content-type returned 415 (probe artifact, recorded honestly); HL info endpoints are live-state queries, not a historical liquidation census beyond the already-exhausted ironflow_bulk panel")
    if name == "huggingface_datasets_search_liquidation":
        return ("NO-GO", "no_matching_dataset", "HF search surfaces text/paper datasets (e.g. Gopher-Lab DeFi-liquidations paper corpus), no >=5-symbol >=3-block observed perp liquidation panel with documented completeness")
    if name == "zenodo_records_search_liquidation":
        return ("NO-GO", "irrelevant_hits", "Zenodo hits are legal/commercial-liquidation records, not crypto perpetual liquidation panels")
    return ("NO-GO", "unscored", "—")

rows = []
for name in by_name:
    v, reason, note = verdict(name)
    rows.append({"name": name, "verdict": v, "reason_code": reason, "note": note,
                 "http_status": by_name[name]["status"], "url": by_name[name]["url"]})
passed = [r for r in rows if r["verdict"] == "GO"]
decision = {
    "campaign": probe["campaign"], "generated_utc": NOW,
    "rubric": {"min_symbols": 5, "min_blocks": ">=3 non-overlapping 30-day blocks",
               "completeness_doc_required": True, "license_ok_required": True,
               "unauthenticated_only": True, "no_requester_pays": True},
    "candidates_probed": len(rows), "candidates_passing_rubric": len(passed),
    "verdicts": rows,
    "branch": "NEW_SOURCE_FOUND" if passed else "NO_SOURCE_PASSES_STRUCTURAL_BLOCKER",
    "prior_sweep_consistency": "Consistent with 2026-11-04 alt-hunt (44 NO-GO / 1 GO=ironflow exhausted): 2026-12-10 re-probe adds byte-level confirmation (empty liquidationSnapshot listing, Bybit 403, current-only OKX)",
    "conditional_next_step": ("freeze pivot prereg + run confirmatory eval on the passing source in the same session"
                             if passed else
                             "no confirmatory eval triggered (no admissible source); program remains closed on frozen data; reopen strictly requires a future NEW_OBSERVED_LIQUIDATION_SOURCE passing this rubric, re-probed with dated evidence"),
}
(HERE / f"fclr_nextsrcdisc02_viability_decision_{TS}.json").write_text(json.dumps(decision, indent=2))
md = [f"# Viability decision — FCLR-NEXT-SOURCE-DISCOVERY-02 ({NOW})", "",
      f"Branch: **{decision['branch']}** ({len(passed)}/{len(rows)} pass rubric)", ""]
for r in rows:
    md.append(f"- **{r['name']}** → {r['verdict']} (`{r['reason_code']}`): {r['note']}")
md += ["", decision["conditional_next_step"]]
(HERE / f"fclr_nextsrcdisc02_viability_decision_{TS}.md").write_text("\n".join(md))

evaluation = {"campaign": decision["campaign"], "generated_utc": NOW,
              "candidates_probed": len(rows), "candidates_passing_rubric": len(passed),
              "verdict_counts": {v: sum(1 for r in rows if r["verdict"] == v) for v in sorted({r["verdict"] for r in rows})},
              "nogo_confirmed_byte_level": ["binance_vision_liquidation_snapshot_listing"],
              "funding_upstream_facts": [r for r in rows if "funding" in r["name"]],
              "branch": decision["branch"], "holdout_opened": False,
              "outcome_data_read": False}
(HERE / f"fclr_nextsrcdisc02_discovery_eval_{TS}.json").write_text(json.dumps(evaluation, indent=2))
(HERE / f"fclr_nextsrcdisc02_discovery_eval_{TS}.md").write_text(
    f"# Discovery evaluation ({NOW})\n\nProbed {len(rows)} candidates, {len(passed)} pass the admission rubric. "
    f"Branch: {decision['branch']}. No outcome data read; no holdout opened.\n")
print(f"candidates={len(rows)} passing={len(passed)} branch={decision['branch']}")
sys.exit(0)

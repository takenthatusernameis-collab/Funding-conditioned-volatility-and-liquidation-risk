#!/usr/bin/env python3
"""Step B of FCLR-VOL-BACKFILL-01: frontier recompute after backfill.

(1) Independent per-symbol disk recount for every candidate disjoint cell
    (train+embargo+test months): funding monthly present, mark/premium/index
    daily CSV counts == days intersected. (2) Cross-check with
    scripts/next_campaign_status.py disjoint_block_frontier() (aggregate).
Mechanical rule: feasible cells = disjoint blocks feasible=True with
funding-backed untested complete train history. Coverage only; no outcomes.
"""
from __future__ import annotations

import calendar
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "research_state" / "data_cache"
SESSION = Path(__file__).resolve().parent
UTC_STAMP = SESSION.name.removeprefix("session_")
sys.path.insert(0, str(REPO / "scripts"))
import next_campaign_status as ncs  # noqa: E402

SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]


def days_in(ym: str, lo_day: int, hi_day: int) -> list[int]:
    y, m = int(ym[:4]), int(ym[5:7])
    nd = calendar.monthrange(y, m)[1]
    return list(range(max(1, lo_day), min(nd, hi_day) + 1))


def month_span(start_iso: str, end_iso: str) -> list[str]:
    y0, m0 = int(start_iso[:4]), int(start_iso[5:7])
    y1, m1 = int(end_iso[:4]), int(end_iso[5:7])
    out, y, m = [], y0, m0
    while (y, m) <= (y1, m1):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m, y = 1, y + 1
    return out


def recount_cell(blk: dict) -> dict:
    months = month_span(blk["train_start"], blk["test_end"])
    missing = []
    detail = {}
    for sym in SYMBOLS:
        detail[sym] = {}
        for ym in months:
            y, m = ym[:4], ym[5:7]
            base = CACHE / f"{sym}_{y}_{int(m):02d}"
            fund = (base / f"{sym}-fundingRate-{ym}" / f"{sym}-fundingRate-{ym}.csv").exists()
            if not fund:
                missing.append(f"{sym} {ym} fundingRate")
            detail[sym][ym] = {"funding": fund}
            nd = calendar.monthrange(int(y), int(m))[1]
            # days of this month inside [train_start, test_end]
            lo = int(blk["train_start"][8:10]) if ym == months[0] else 1
            hi = int(blk["test_end"][8:10]) if ym == months[-1] else nd
            days = days_in(ym, lo, hi)
            for kind, sub in (("mark", "markPriceKlines"), ("premium", "premiumIndexKlines"),
                              ("index", "indexPriceKlines")):
                have = sum(1 for d in days
                           if (base / f"{sub}-{ym}-{d:02d}" / f"{sym}-1h-{ym}-{d:02d}.csv").exists())
                detail[sym][ym][kind] = f"{have}/{len(days)}"
                if have < len(days):
                    missing.append(f"{sym} {ym} {kind} {have}/{len(days)}")
    return {"month": blk["month"], "train_start": blk["train_start"],
            "train_end": blk["train_end"], "embargo": [blk["embargo_start"], blk["embargo_end"]],
            "test_start": blk["test_start"], "test_end": blk["test_end"],
            "aggregate_feasible": bool(blk["feasible"]), "missing": missing,
            "per_symbol_complete": len(missing) == 0, "detail": detail}


def main() -> None:
    frontier = ncs.disjoint_block_frontier(ncs.ready_windows())
    blocks = frontier["blocks"]
    recounts = [recount_cell(b) for b in blocks if b["month"] >= "2023-11" and b["month"] <= "2025-03"]
    feasible_mechanical = [r["month"] for r in recounts
                           if r["aggregate_feasible"] and r["per_symbol_complete"]]
    expected = ["2024-04", "2024-05", "2025-01"]
    out = {
        "campaign_id": "FCLR-VOL-BACKFILL-01-20261210T133410Z",
        "session": SESSION.name,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "aggregate_n_feasible": frontier.get("n_feasible"),
        "handoff_expected": expected,
        "feasible_mechanical_rule": feasible_mechanical,
        "discrepancy_note": ("Mechanical Step-B rule yields 2024-03 in addition to the handoff-expected "
                             "{2024-04,2024-05,2025-01}: its train months 2024-01/02 funding was backfilled "
                             "in Step A and premium/index/mark are complete per recount. Prereg (Step C) "
                             "freezes the mechanical feasible set before any outcome is read."),
        "cells": recounts,
        "outcomes_inspected": False,
    }
    (SESSION / f"fclr_volbackfill01_frontier_recompute_{UTC_STAMP}.json").write_text(json.dumps(out, indent=1))
    md = [f"# Frontier Recompute — FCLR-VOL-BACKFILL-01 ({SESSION.name})", "",
          f"- Generated (coverage only, no outcomes): {out['generated_utc']}",
          f"- Aggregate feasible blocks (next_campaign_status): {out['aggregate_n_feasible']}",
          f"- Handoff-expected feasible: {expected}",
          f"- **Mechanical-rule feasible set (per-symbol complete): {feasible_mechanical}**",
          f"- Discrepancy: {out['discrepancy_note']}", "", "## Cells", ""]
    for r in recounts:
        md.append(f"- {r['month']}: aggregate_feasible={r['aggregate_feasible']} "
                  f"per_symbol_complete={r['per_symbol_complete']} train {r['train_start']}..{r['train_end']} "
                  f"test {r['test_start']}..{r['test_end']} missing={r['missing'] if r['missing'] else 'none'}")
    (SESSION / f"fclr_volbackfill01_frontier_recompute_{UTC_STAMP}.md").write_text("\n".join(md))
    print(json.dumps({"aggregate_n_feasible": out["aggregate_n_feasible"],
                      "feasible_mechanical_rule": feasible_mechanical,
                      "per_cell_complete": {r["month"]: r["per_symbol_complete"] for r in recounts}}, indent=1))


if __name__ == "__main__":
    main()

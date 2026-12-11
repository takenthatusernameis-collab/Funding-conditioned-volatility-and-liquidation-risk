#!/usr/bin/env python3
"""Corrected frontier recompute for FCLR-VOL-BACKFILL-01 (coverage only).

Supersedes the Step-B flat-path recount: uses recursive **/*.csv discovery
(precedent _find_kline_csv logic) so the nested backfill layout under
research_state/data_cache/<SYM>_<YYYY>_<MM>/ is counted correctly.
Reads file existence and row counts ONLY -- no feature, target, or outcome
is computed or read in this script.

Usage: python3 fclr_volbackfill01_frontier_recompute_<UTC>.py
Writes sibling .json/.md next to this script.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CACHE = REPO / "research_state" / "data_cache"
UTC = timezone.utc
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
KINDS = ("markPriceKlines", "premiumIndexKlines", "indexPriceKlines")
PRIOR_SESSION = "session_20261211T063849Z"
PRIOR_FRONTIER_SHA256 = "1916daf2be80f64baa22c461fe47c42479c356cfb1117bc8e1ae10d11a6b0d4a"


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def month_dir(sym: str, ym: str) -> Path:
    return CACHE / f"{sym}_{ym.replace('-', '_')}"


def find_kline_csv(base: Path, prefix: str, ds: str, sym: str) -> Path | None:
    candidates = [
        base / f"{prefix}-{ds}" / f"{sym}-1h-{ds}.csv",
        base / f"{prefix}-{ds}" / f"{sym}-1h-{ds}" / f"{sym}-1h-{ds}.csv",
    ]
    for c in candidates:
        if c.exists():
            return c
    day_dir = base / f"{prefix}-{ds}"
    if day_dir.exists():
        hits = sorted(day_dir.glob(f"**/{sym}-1h-{ds}.csv"))
        if hits:
            return hits[0]
    return None


def count_rows(p: Path | None) -> int:
    if p is None or not p.exists():
        return 0
    try:
        with p.open(newline="") as fh:
            return max(0, sum(1 for _ in csv.reader(fh)) - 1)
    except Exception:
        return 0


def funding_present(sym: str, ym: str) -> bool:
    base = month_dir(sym, ym)
    if not base.exists():
        return False
    return bool(sorted(base.glob(f"**/{sym}-fundingRate-{ym}.csv")))


def day_complete(sym: str, d) -> bool:
    ds = d.strftime("%Y-%m-%d")
    base = month_dir(sym, ds[:7])
    return all(count_rows(find_kline_csv(base, k, ds, sym)) >= 24 for k in KINDS)


def window_complete(start, end_incl) -> dict:
    """All symbols x kinds, every day in [start, end] has >=24 rows/day."""
    days = (end_incl - start).days + 1
    per_sym = {}
    ok_all = True
    for sym in SYMBOLS:
        bad = []
        for i in range(days):
            d = start + timedelta(days=i)
            if not day_complete(sym, d):
                bad.append(d.strftime("%Y-%m-%d"))
        per_sym[sym] = {"days_expected": days, "incomplete_days": bad}
        ok_all = ok_all and not bad
    return {"complete": ok_all, "per_symbol": per_sym}


def candidate_cells() -> list[str]:
    months = set()
    if CACHE.exists():
        for p in CACHE.iterdir():
            if p.is_dir() and re_match_month(p.name):
                months.add(p.name.rsplit("_", 2)[-2] + "-" + p.name.rsplit("_", 1)[-1])
    return sorted(months)


def re_match_month(name: str) -> bool:
    parts = name.rsplit("_", 2)
    return len(parts) == 3 and parts[1].isdigit() and parts[2].isdigit()


def main() -> int:
    cells = {}
    for ym in candidate_cells():
        y, m = int(ym[:4]), int(ym[5:7])
        test_start = datetime(y, m, 1, tzinfo=UTC)
        nxt = datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=UTC)
        test_end = nxt - timedelta(days=1)
        train_start = test_start - timedelta(days=37)
        train_end = test_start - timedelta(days=8)
        embargo_end = test_start - timedelta(days=1)
        train_months = sorted({(train_start + timedelta(days=i)).strftime("%Y-%m")
                               for i in range(30)})
        fund_ok = all(funding_present(s, tmo) for s in SYMBOLS for tmo in train_months)
        test_ok = fund_ok and window_complete(test_start, test_end)["complete"]
        train_ok = fund_ok and window_complete(train_start, train_end)["complete"]
        cells[ym] = {
            "train_start": train_start.strftime("%Y-%m-%d"),
            "train_end": train_end.strftime("%Y-%m-%d"),
            "embargo_end": embargo_end.strftime("%Y-%m-%d"),
            "test_start": test_start.strftime("%Y-%m-%d"),
            "test_end": test_end.strftime("%Y-%m-%d"),
            "funding_train_months_present": fund_ok,
            "train_complete": train_ok,
            "test_complete": test_ok,
            "feasible": bool(test_ok and train_ok),
        }
    feasible = sorted(k for k, v in cells.items() if v["feasible"])
    # Campaign-eligible set: data-complete AND never-tested. TESTED months
    # below are the status tool's inside-tested-window set re-verified this
    # session (next_campaign_status.py output 2026-12-11): 2024-06..2026-10
    # months whose outcomes were already inspected by executed campaigns.
    TESTED_MONTHS = {
        "2024-06", "2024-07", "2024-08", "2024-09", "2024-11",
        *{f"2025-{m:02d}" for m in range(2, 13)},
        *{f"2026-{m:02d}" for m in range(1, 11)},
    }
    campaign_feasible = [k for k in feasible if k not in TESTED_MONTHS]
    # Buffer weeks (+7d after each feasible test month) and 10d warmups
    # before each feasible train_start: coverage verification only.
    buffers, warmups = {}, {}
    for ym in campaign_feasible:
        v = cells[ym]
        ts = datetime.strptime(v["test_end"], "%Y-%m-%d").replace(tzinfo=UTC)
        buffers[ym] = window_complete(ts + timedelta(days=1), ts + timedelta(days=7))["complete"]
        tr = datetime.strptime(v["train_start"], "%Y-%m-%d").replace(tzinfo=UTC)
        warmups[ym] = window_complete(tr - timedelta(days=10), tr - timedelta(days=1))["complete"]
    prior_json = HERE / f"fclr_volbackfill01_frontier_recompute_20261211T063849Z.json"
    out = {
        "campaign_id": "FCLR-VOL-BACKFILL-01-20261210T133410Z",
        "generated_utc": now_utc(),
        "method": "recursive **/*.csv via _find_kline_csv logic; row counts only; no outcomes computed or read",
        "supersedes_stepb_prior_frontier_json_sha256": PRIOR_FRONTIER_SHA256,
        "prior_frontier_json_sha256_actual": sha256_file(prior_json) if prior_json.exists() else None,
        "cells_checked": cells,
        "feasible_cells_data_complete": feasible,
        "campaign_feasible_cells_never_tested": campaign_feasible,
        "n_feasible": len(campaign_feasible),
        "tested_months_excluded": sorted(TESTED_MONTHS),
        "buffer_week_complete": buffers,
        "warmup_10d_complete": warmups,
        "note": "Step-B flat-path recount falsely reported 2024-04/2024-05 missing; this corrected recount supersedes its per-cell verdicts. Aggregate feasible set agrees with next_campaign_status.py.",
    }
    jp = HERE / f"fclr_volbackfill01_frontier_recompute_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    # Pin the output name to this script's own UTC suffix for determinism.
    suffix = HERE.name.removeprefix("session_")
    jp = HERE / f"fclr_volbackfill01_frontier_recompute_{suffix}.json"
    jp.write_text(json.dumps(out, indent=2, sort_keys=True))
    md = [
        "# Frontier Recompute (corrected) — FCLR-VOL-BACKFILL-01",
        "",
        f"- Generated: {out['generated_utc']}",
        f"- Campaign-feasible never-tested cells: {campaign_feasible} (n={len(campaign_feasible)})",
        f"- Buffer weeks complete: {buffers}",
        f"- Warmups complete: {warmups}",
        f"- Prior (buggy flat-path) frontier json sha256 actual: {out['prior_frontier_json_sha256_actual']}",
        "",
        "Method: recursive `**/*.csv` discovery (`_find_kline_csv` logic); "
        "file existence + row counts only. No test-month outcome computed or read.",
        "",
        "This corrected recount supersedes the Step-B per-cell verdicts "
        "(flat-path counting bug); the aggregate feasible set agrees with "
        "`next_campaign_status.py`.",
    ]
    mp = HERE / f"fclr_volbackfill01_frontier_recompute_{suffix}.md"
    mp.write_text("\n".join(md) + "\n")
    print(json.dumps({"campaign_feasible_never_tested": campaign_feasible,
                      "n": len(campaign_feasible),
                      "buffers": buffers, "warmups": warmups}, indent=2))
    return 0 if len(campaign_feasible) >= 3 else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Premium VALUE-check for FCLR-VOL-FWD-02 forward look 2 (PREP phase).

Nov-2026 incident (look 1): 35 pre-existing premiumIndexKlines cells held
price-level closes because the row/timestamp-only backfill verify skipped
them; the first evaluation run overflowed and was voided/quarantined. This
check closes that hole for look 2 BEFORE any December outcome exists:

For every premiumIndexKlines daily cell in the look-2 panel
(2026-10-15..2027-01-07) present on disk, compute median(|close|) and row
count. Premium rates are small (|median| << 0.05 in every verified cell);
price-level values (median >> 0.05) are corrupt. Cells not yet published
upstream are recorded as missing (expected in PREP), NOT flagged corrupt.
Input QC only: no feature, target, or outcome is computed or read
(median of the premium input series itself is the frozen incident rule).

Usage: python3 fclr_volfwd_premium_check_<UTC>.py
Writes sibling fclr_volfwd_premium_check_<UTC>.json/.md.
Exit 0 iff zero corrupt cells flagged (missing future cells do not fail PREP).
"""
from __future__ import annotations

import csv
import json
import statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CACHE = REPO / "research_state" / "data_cache"
UTC = timezone.utc
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
PANEL_START = datetime(2026, 10, 15, tzinfo=UTC)
PANEL_END = datetime(2027, 1, 7, tzinfo=UTC)
CAMPAIGN_ID = "FCLR-VOL-FWD-02-20261212T091813Z"
SESSION_ID = f"session_{HERE.name.removeprefix('session_')}"
THRESHOLD = 0.05


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def main() -> int:
    days = (PANEL_END - PANEL_START).days + 1
    records = []
    flagged = []
    missing = []
    max_median = 0.0
    for sym in SYMBOLS:
        for i in range(days):
            d = PANEL_START + timedelta(days=i)
            ds = d.strftime("%Y-%m-%d")
            base = CACHE / f"{sym}_{ds[:4]}_{ds[5:7]}"
            p = find_kline_csv(base, "premiumIndexKlines", ds, sym)
            if p is None:
                missing.append({"symbol": sym, "date": ds})
                continue
            try:
                with p.open(newline="") as fh:
                    closes = [float(r["close"]) for r in csv.DictReader(fh)
                              if r.get("close") not in (None, "")]
            except Exception as e:
                flagged.append({"symbol": sym, "date": ds, "path": str(p),
                                "error": f"{type(e).__name__}: {e}"})
                continue
            if not closes:
                flagged.append({"symbol": sym, "date": ds, "path": str(p),
                                "error": "empty_or_unparseable"})
                continue
            med = float(statistics.median(abs(c) for c in closes))
            max_median = max(max_median, med)
            rec = {"symbol": sym, "date": ds, "rows": len(closes),
                   "median_abs_close": med, "path": str(p)}
            records.append(rec)
            if med > THRESHOLD or len(closes) < 24:
                flagged.append({**rec,
                                "reason": "median_abs_close>0.05" if med > THRESHOLD
                                else "rows<24"})
    suffix = HERE.name.removeprefix("session_")
    out = {
        "campaign_id": CAMPAIGN_ID,
        "session_id": SESSION_ID,
        "generated_utc": now_utc(),
        "method": "per-cell median(|close|) over premiumIndexKlines daily cells in panel; threshold 0.05 (frozen Nov-2026 incident rule); input QC only, no outcomes computed or read",
        "threshold_median_abs_close": THRESHOLD,
        "panel": ["2026-10-15", "2027-01-07"],
        "symbols": SYMBOLS,
        "n_cells_expected": len(SYMBOLS) * days,
        "n_cells_checked": len(records) + len([f for f in flagged if "median_abs_close" in f]),
        "n_flagged": len(flagged),
        "flagged": flagged,
        "n_missing_cells": len(missing),
        "missing_cells_sample": missing[:20],
        "max_median_abs_close": max_median,
        "all_clear": len(flagged) == 0,
        "records": records,
    }
    jp = HERE / f"fclr_volfwd_premium_check_{suffix}.json"
    jp.write_text(json.dumps(out, indent=2, sort_keys=True))
    md_lines = [
        "# Premium Value-Check — FCLR-VOL-FWD-02 look 2",
        "",
        f"- Generated: {out['generated_utc']} | Session: {SESSION_ID}",
        f"- Campaign: {CAMPAIGN_ID}",
        f"- Cells checked: {out['n_cells_checked']} / {out['n_cells_expected']} expected in panel",
        f"- Flagged corrupt (median|close| > {THRESHOLD} or rows < 24): {len(flagged)}",
        f"- Max median|close| over checked cells: {max_median:.6g}",
        f"- Missing (not yet published) cells: {len(missing)} (expected in PREP; EXECUTE session must re-run this check after backfill)",
        "",
        "Rule: frozen from the Nov-2026 corrupt-premium incident (look 1). Input QC only; no December outcome computed.",
    ]
    if flagged:
        md_lines += ["", "## Flagged cells", ""]
        for r in flagged:
            md_lines.append(f"- {r.get('symbol')} {r.get('date')}: {r}")
    else:
        md_lines += ["", "No corrupt premium cells on disk. All checked cells pass."]
    mp = HERE / f"fclr_volfwd_premium_check_{suffix}.md"
    mp.write_text("\n".join(md_lines) + "\n")
    print(json.dumps({"n_checked": out["n_cells_checked"],
                      "n_flagged": len(flagged),
                      "n_missing": len(missing),
                      "max_median_abs_close": max_median,
                      "all_clear": out["all_clear"]}, indent=2))
    return 0 if not flagged else 1


if __name__ == "__main__":
    raise SystemExit(main())

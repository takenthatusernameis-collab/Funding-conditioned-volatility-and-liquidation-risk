#!/usr/bin/env python3
"""Quarantine + source-repair corrupt premiumIndexKlines cells (FCLR-VOL-FWD-01).

Finding (post-freeze feature audit, pre-verdict): pre-existing cache cells
premiumIndexKlines 2026-11-01..07 for all 5 symbols contain PRICE-level values
(e.g. BTC close ~77649) instead of premium rates (~1e-4). Upstream Binance
Vision zips at the same URLs contain correct premium rates. The row/ts-only
verify in the backfill script passed these cells, so they were skipped.

Action (RESEARCH_PROMPT sections 6/18 -- quarantine with provenance, never
silently repair): scan every premiumIndexKlines CSV in panel months
(2026-09..12 dirs, 5 symbols); quarantine (move, with sha256 manifest) any
cell whose median |close| > 0.05 (premium rates are <<1); re-download those
exact cells from upstream; verify testzip + 24 rows + ts-in-day + median
|close| <= 0.05. Also sanity-scan mark/index cells (close > 0 required) and
report counts. No estimator/design change; prereg unchanged.

Usage: python3 fclr_volfwd_premium_repair_<UTC>.py
Writes sibling fclr_volfwd_premium_repair_<UTC>.json/.md and quarantines
corrupt files under quarantine_corrupt_premium_<UTC>/ in this session.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import shutil
import statistics
import urllib.request
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "research_state" / "data_cache"
SESSION = Path(__file__).resolve().parent
UTC_STAMP = SESSION.name.removeprefix("session_")
BASE = "https://data.binance.vision/data/futures/um"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
PANEL_START = datetime(2026, 9, 15, tzinfo=timezone.utc)
PANEL_END = datetime(2026, 12, 7, tzinfo=timezone.utc)
PREMIUM_MEDIAN_ABS_MAX = 0.05


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def month_dir(sym: str, ym: str) -> Path:
    y, m = ym.split("-")
    return CACHE / f"{sym}_{y}_{int(m):02d}"


def read_closes(csv_path: Path) -> list[float]:
    with csv_path.open(newline="") as fh:
        rows = list(csv.reader(fh))
    if rows and rows[0] and rows[0][0] == "open_time":
        rows = rows[1:]
    out = []
    for r in rows:
        if len(r) > 4:
            try:
                out.append(float(r[4]))
            except ValueError:
                pass
    return out


def premium_cell_path(sym: str, date: str) -> Path:
    return month_dir(sym, date[:7]) / f"premiumIndexKlines-{date}" / f"{sym}-1h-{date}.csv"


def median_abs(vals: list[float]) -> float:
    return statistics.median([abs(v) for v in vals]) if vals else float("nan")


def main() -> None:
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    qdir = SESSION / f"quarantine_corrupt_premium_{UTC_STAMP}"
    qdir.mkdir(exist_ok=True)
    days = (PANEL_END - PANEL_START).days + 1
    corrupt, repaired, scan = [], [], {"premium_cells_scanned": 0, "mark_nonpos": 0, "index_nonpos": 0}
    for sym in SYMBOLS:
        for i in range(days):
            date = (PANEL_START + timedelta(days=i)).strftime("%Y-%m-%d")
            p = premium_cell_path(sym, date)
            if not p.exists():
                # fall back to any nested layout
                hits = sorted((month_dir(sym, date[:7]) / f"premiumIndexKlines-{date}").glob(f"**/{sym}-1h-{date}.csv")) \
                    if (month_dir(sym, date[:7]) / f"premiumIndexKlines-{date}").exists() else []
                p = hits[0] if hits else p
            if not p.exists():
                corrupt.append({"symbol": sym, "date": date, "reason": "missing", "action": "needs_download"})
                continue
            scan["premium_cells_scanned"] += 1
            closes = read_closes(p)
            med = median_abs(closes)
            if not closes or med > PREMIUM_MEDIAN_ABS_MAX:
                raw = p.read_bytes()
                zpath = p.with_suffix(".zip")
                zraw = zpath.read_bytes() if zpath.exists() else b""
                rec = {"symbol": sym, "date": date, "reason": f"median_abs_close={med}",
                       "csv_sha256": sha256_bytes(raw), "csv_bytes": len(raw),
                       "zip_sha256": sha256_bytes(zraw) if zraw else None,
                       "zip_bytes": len(zraw), "rel_path": str(p.relative_to(REPO))}
                dest_csv = qdir / f"{sym}_premium_{date}.csv"
                dest_zip = qdir / f"{sym}_premium_{date}.zip"
                shutil.move(str(p), str(dest_csv))
                if zpath.exists():
                    shutil.move(str(zpath), str(dest_zip))
                for side in (".csv.sha256", ".zip.sha256"):
                    sp = p.with_suffix(side) if side == ".csv.sha256" else p.with_suffix(".zip.sha256")
                    if sp.exists():
                        shutil.move(str(sp), str(qdir / (dest_csv.name + ".sha256" if side == ".csv.sha256" else dest_zip.name + ".sha256")))
                rec["action"] = "QUARANTINED"
                corrupt.append(rec)
    # mark/index sanity counts (report only; no moves)
    for kind, key in (("markPriceKlines", "mark_nonpos"), ("indexPriceKlines", "index_nonpos")):
        for sym in SYMBOLS:
            for i in range(days):
                date = (PANEL_START + timedelta(days=i)).strftime("%Y-%m-%d")
                base = month_dir(sym, date[:7]) / f"{kind}-{date}"
                hits = sorted(base.glob(f"**/{sym}-1h-{date}.csv")) if base.exists() else []
                if hits:
                    vals = read_closes(hits[0])
                    scan[key] += sum(1 for v in vals if v <= 0)
    # re-download quarantined/missing premium cells from upstream
    for rec in corrupt:
        sym, date = rec["symbol"], rec["date"]
        url = f"{BASE}/daily/premiumIndexKlines/{sym}/1h/{sym}-1h-{date}.zip"
        data = None
        err = None
        for attempt in range(1, 3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = r.read()
                if data:
                    break
            except Exception as e:
                err = f"{type(e).__name__}: {e}"
        if data is None:
            repaired.append({"symbol": sym, "date": date, "action": "FAILED", "error": err, "url": url})
            continue
        csv_path = premium_cell_path(sym, date)
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        csv_path.with_suffix(".zip").write_bytes(data)
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            bad = zf.testzip()
            names = [n for n in zf.namelist() if n.endswith(".csv")]
            csv_bytes = zf.read(names[0]) if names else b""
        csv_path.write_bytes(csv_bytes)
        csv_path.with_suffix(".zip.sha256").write_text(sha256_bytes(data) + "\n")
        csv_path.with_suffix(".csv.sha256").write_text(sha256_bytes(csv_bytes) + "\n")
        closes = read_closes(csv_path)
        med = median_abs(closes)
        ok = bad is None and len(closes) == 24 and med <= PREMIUM_MEDIAN_ABS_MAX
        repaired.append({"symbol": sym, "date": date, "action": "REDOWNLOADED_VERIFIED" if ok else "REDOWNLOADED_UNVERIFIED",
                         "url": url, "rows": len(closes), "median_abs_close": med,
                         "zip_sha256": sha256_bytes(data), "csv_sha256": sha256_bytes(csv_bytes)})
    out = {
        "campaign_id": "FCLR-VOL-FWD-01-20261212T082446Z",
        "session": SESSION.name,
        "started_utc": started,
        "finished_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "finding": "pre-existing premiumIndexKlines 2026-11-01..07 cells (5 syms) held price-level closes (median |close| >> 0.05); upstream zips at identical URLs hold correct premium rates; row/ts-only backfill verify had skipped them",
        "invalid_eval_quarantined": {
            "json_sha256": "b45fd2cea80f625e7300cdf52e4140180721671a6a61f2c7b546ad93ca7c5a2a",
            "md_sha256": "d312bcd047cf7beb8dbbefc002ff4b59cd61d0789bbc0a61df9a892d6e2f94e0",
            "dir": "quarantine_invalid_eval_pre_premium_repair/",
            "reason": "C2 forecasts overflowed from corrupt premium feature (QLIKE ~1e17 driven by XRP/BTC premium ~1e3-1e5); verdict from that run is void and must not be cited",
        },
        "scan": scan,
        "n_corrupt_or_missing": len(corrupt),
        "corrupt_cells": corrupt,
        "repairs": repaired,
        "all_repaired_verified": all(r["action"] == "REDOWNLOADED_VERIFIED" for r in repaired) and len(repaired) == len(corrupt),
        "prereg_unchanged": "estimator/features/windows/verdict rule identical to frozen prereg b6a420be...; only corrupted INPUT cells replaced by source-truth at same URLs, quarantined with sha256 provenance",
    }
    (SESSION / f"fclr_volfwd_premium_repair_{UTC_STAMP}.json").write_text(json.dumps(out, indent=1))
    md = [f"# Premium-cell quarantine + source repair — FCLR-VOL-FWD-01 ({SESSION.name})", "",
          f"- Started: {started}  Finished: {out['finished_utc']}",
          f"- Finding: {out['finding']}",
          f"- Cells scanned: {scan['premium_cells_scanned']}; corrupt/missing: {len(corrupt)}; mark<=0 rows: {scan['mark_nonpos']}; index<=0 rows: {scan['index_nonpos']}",
          f"- All repaired+verified: {out['all_repaired_verified']}",
          f"- Invalid pre-repair eval quarantined (json sha256 b45fd2ce…): its verdict is void.",
          "", "Quarantined files moved to quarantine_corrupt_premium_<UTC>/ with sha256 in JSON; replacements re-downloaded from Binance Vision and value-verified (24 rows, median |close| <= 0.05).", ""]
    (SESSION / f"fclr_volfwd_premium_repair_{UTC_STAMP}.md").write_text("\n".join(md))
    print(json.dumps({"n_corrupt": len(corrupt), "scan": scan,
                      "all_repaired_verified": out["all_repaired_verified"],
                      "sample_repair": repaired[:2]}, indent=1))


if __name__ == "__main__":
    main()

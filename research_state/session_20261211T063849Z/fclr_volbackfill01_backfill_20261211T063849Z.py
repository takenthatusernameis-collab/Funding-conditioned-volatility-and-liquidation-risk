#!/usr/bin/env python3
"""Step A of FCLR-VOL-BACKFILL-01: backfill exactly the 33 missing cache cells.

Downloads (unauthenticated, sequential, <=2 retries/file, 30s timeout):
  - 15 fundingRate monthly zips: 5 symbols x 2024-01/02/03
  - 550 premiumIndex/indexPrice daily 1h zips (275 days x 2 kinds):
    BTCUSDT 2024-12; ETHUSDT 2024-11+12; BNB/SOL/XRPUSDT 2024-11+12
Into the existing layout under research_state/data_cache/<SYM>_<YYYY>_<MM>/,
mirroring existing cells: zip + extracted csv + .zip.sha256/.csv.sha256
sidecars (bare hex digest). Idempotent skip-if-present (zip verified).
Every zip is testzip-verified; extracted CSV must be present/non-empty with
timestamps inside the target month. Writes manifest json+md in this session.
No outcomes are computed here.
"""
from __future__ import annotations

import calendar
import csv
import hashlib
import io
import json
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "research_state" / "data_cache"
SESSION = Path(__file__).resolve().parent
UTC_STAMP = SESSION.name.removeprefix("session_")
BASE = "https://data.binance.vision/data/futures/um"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
FUNDING_MONTHS = ["2024-01", "2024-02", "2024-03"]
DAILY_CELLS = {  # symbol -> months needing premium+index daily 1h
    "BTCUSDT": ["2024-12"],
    "ETHUSDT": ["2024-11", "2024-12"],
    "BNBUSDT": ["2024-11", "2024-12"],
    "SOLUSDT": ["2024-11", "2024-12"],
    "XRPUSDT": ["2024-11", "2024-12"],
}
KINDS = ["premiumIndexKlines", "indexPriceKlines"]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def month_dir(sym: str, ym: str) -> Path:
    y, m = ym.split("-")
    return CACHE / f"{sym}_{y}_{int(m):02d}"


def expected_files() -> list[dict]:
    out = []
    for sym in SYMBOLS:
        for ym in FUNDING_MONTHS:
            base = month_dir(sym, ym)
            out.append({
                "symbol": sym, "kind": "fundingRate", "month": ym, "date": None,
                "url": f"{BASE}/monthly/fundingRate/{sym}/{sym}-fundingRate-{ym}.zip",
                "zip_path": base / f"{sym}-fundingRate-{ym}.zip",
                "csv_path": base / f"{sym}-fundingRate-{ym}" / f"{sym}-fundingRate-{ym}.csv",
            })
    for sym, months in DAILY_CELLS.items():
        for ym in months:
            y, m = int(ym[:4]), int(ym[5:7])
            for d in range(1, calendar.monthrange(y, m)[1] + 1):
                date = f"{ym}-{d:02d}"
                for kind in KINDS:
                    base = month_dir(sym, ym) / f"{kind}-{date}"
                    out.append({
                        "symbol": sym, "kind": kind, "month": ym, "date": date,
                        "url": f"{BASE}/daily/{kind}/{sym}/1h/{sym}-1h-{date}.zip",
                        "zip_path": base / f"{sym}-1h-{date}.zip",
                        "csv_path": base / f"{sym}-1h-{date}.csv",
                    })
    return out


def csv_ts_range(csv_bytes: bytes, kind: str) -> tuple[int, str, str]:
    text = csv_bytes.decode("utf-8", errors="strict")
    rows = list(csv.DictReader(io.StringIO(text)))
    col = "calc_time" if kind == "fundingRate" else "open_time"
    stamps = [int(r[col]) for r in rows if r.get(col)]
    if not stamps:
        return 0, "", ""
    fmt = lambda ms: datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return len(rows), fmt(min(stamps)), fmt(max(stamps))


def verify(zip_path: Path, csv_path: Path, kind: str, ym: str) -> dict | None:
    """Return info dict if zip+csv present and valid, else None."""
    if not zip_path.exists() or not csv_path.exists():
        return None
    try:
        with zipfile.ZipFile(zip_path) as zf:
            if zf.testzip() is not None:
                return None
    except Exception:
        return None
    csv_bytes = csv_path.read_bytes()
    if not csv_bytes:
        return None
    try:
        n, lo, hi = csv_ts_range(csv_bytes, kind)
    except Exception:
        return None
    if n == 0 or not (lo.startswith(ym) and hi.startswith(ym)):
        return None
    return {"rows": n, "ts_min": lo, "ts_max": hi}


def main() -> None:
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    files = expected_files()
    records = []
    n_ok = n_skip = n_fail = 0
    for i, f in enumerate(files):
        rec = {"symbol": f["symbol"], "kind": f["kind"], "month": f["month"],
               "date": f["date"], "url": f["url"],
               "zip_rel": str(f["zip_path"].relative_to(REPO)),
               "attempts": 0, "http_status": None, "action": None}
        ver = verify(f["zip_path"], f["csv_path"], f["kind"], f["month"])
        if ver is not None:
            rec.update({"action": "SKIP_PRESENT_VERIFIED", "zip_bytes": f["zip_path"].stat().st_size,
                        "zip_sha256": sha256_bytes(f["zip_path"].read_bytes()),
                        "csv_sha256": sha256_bytes(f["csv_path"].read_bytes()),
                        "csv_bytes": f["csv_path"].stat().st_size, "testzip": True, **ver})
            n_skip += 1
            records.append(rec)
            continue
        data = None
        last_err = None
        for attempt in range(1, 3):  # <=2 retries/file (2 attempts total after first? keep <=2 tries)
            rec["attempts"] = attempt
            try:
                req = urllib.request.Request(f["url"], headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    rec["http_status"] = r.status
                    data = r.read()
                if data:
                    break
            except Exception as e:  # record byte-level, retry once
                last_err = f"{type(e).__name__}: {e}"
                rec["http_status"] = getattr(e, "code", None)
        if data is None:
            rec.update({"action": "FAILED", "error": last_err, "testzip": False})
            n_fail += 1
            records.append(rec)
            continue
        f["zip_path"].parent.mkdir(parents=True, exist_ok=True)
        f["zip_path"].write_bytes(data)
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            bad = zf.testzip()
            names = [n for n in zf.namelist() if n.endswith(".csv")]
            csv_bytes = zf.read(names[0]) if names else b""
        f["csv_path"].parent.mkdir(parents=True, exist_ok=True)
        f["csv_path"].write_bytes(csv_bytes)
        f["zip_path"].with_suffix(".zip.sha256").write_text(sha256_bytes(data) + "\n")
        f["csv_path"].with_suffix(".csv.sha256").write_text(sha256_bytes(csv_bytes) + "\n")
        n, lo, hi = csv_ts_range(csv_bytes, f["kind"])
        ok = bad is None and n > 0 and lo.startswith(f["month"]) and hi.startswith(f["month"])
        rec.update({"action": "DOWNLOADED_VERIFIED" if ok else "DOWNLOADED_UNVERIFIED",
                    "zip_bytes": len(data), "zip_sha256": sha256_bytes(data),
                    "csv_sha256": sha256_bytes(csv_bytes), "csv_bytes": len(csv_bytes),
                    "testzip": bad is None, "rows": n, "ts_min": lo, "ts_max": hi})
        if ok:
            n_ok += 1
        else:
            n_fail += 1
        records.append(rec)
        if (i + 1) % 100 == 0:
            print(f"progress {i+1}/{len(files)} ok={n_ok} skip={n_skip} fail={n_fail}", flush=True)
    manifest = {
        "campaign_id": "FCLR-VOL-BACKFILL-01-20261210T133410Z",
        "session": SESSION.name,
        "started_utc": started,
        "finished_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "Binance Vision public archive (unauthenticated)",
        "expected_files": len(files),
        "downloaded_verified": n_ok, "skipped_present_verified": n_skip,
        "failed_or_unverified": n_fail,
        "all_verified": n_fail == 0 and (n_ok + n_skip) == len(files),
        "cells": {"fundingRate_monthly": 15, "premium_index_daily": 550,
                  "note": "15 funding symbol-months + 18 premium/index kind-cells (550 daily zips)"},
        "records": records,
    }
    (SESSION / f"fclr_volbackfill01_backfill_manifest_{UTC_STAMP}.json").write_text(
        json.dumps(manifest, indent=1))
    md = [f"# Backfill Manifest — FCLR-VOL-BACKFILL-01 ({SESSION.name})", "",
          f"- Started: {manifest['started_utc']}  Finished: {manifest['finished_utc']}",
          f"- Source: {manifest['source']} (unauthenticated, sequential, 30s timeout, <=2 tries/file)",
          f"- Expected files: {len(files)} (15 fundingRate monthly + 550 premium/index daily 1h)",
          f"- Downloaded+verified: {n_ok}; skipped present+verified: {n_skip}; failed/unverified: {n_fail}",
          f"- All verified: {manifest['all_verified']}", "",
          "Layout mirrors existing cache cells: zip + extracted csv + bare-hex .zip.sha256/.csv.sha256 sidecars.",
          "Every zip testzip-verified; CSV rows/timestamp-in-month checked per file (see JSON).", ""]
    fails = [r for r in records if r["action"] in ("FAILED", "DOWNLOADED_UNVERIFIED")]
    if fails:
        md += ["## Failures (byte-level)", ""]
        for r in fails:
            md.append(f"- {r['zip_rel']} url={r['url']} http={r['http_status']} attempts={r['attempts']} err={r.get('error')}")
    else:
        md += ["No failures.", ""]
    (SESSION / f"fclr_volbackfill01_backfill_manifest_{UTC_STAMP}.md").write_text("\n".join(md))
    print(json.dumps({k: manifest[k] for k in
                      ("expected_files", "downloaded_verified", "skipped_present_verified",
                       "failed_or_unverified", "all_verified")}, indent=1))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Remainder-only backfill probe for FCLR-VOL-FWD-02 look 2 (PREP-advance-5; remainder probe inherited from PREP-advance-3, prior manifest derived dynamically).

Bottleneck removed vs the full backfill script (session_20261213T002048Z,
3m10s for a guaranteed zero delta): present cells are re-verified LOCALLY
by sha256 against the prior manifest (no download, no re-parse), and only
the 410 FAILED/404 remainder cells get a network probe -- one HEAD each,
8-way bounded concurrency, honouring Binance Vision's public archive.
Any remainder cell now published (HTTP 200) is downloaded + verified
exactly as in the full script; any new local cell not in the prior
manifest gets the full zip/csv verify. Manifest schema is identical to
the full backfill (campaign_id/session/counts/records) plus a "mode"
field, so the gate counts check binds either script's output.

No outcomes computed here. Usage: python3 fclr_volfwd_backfill_<UTC>.py
Writes sibling fclr_volfwd_backfill_manifest_<UTC>.json/.md.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CACHE = REPO / "research_state" / "data_cache"
SESSION = HERE
UTC_STAMP = SESSION.name.removeprefix("session_")
BASE = "https://data.binance.vision/data/futures/um"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
CAMPAIGN_ID = "FCLR-VOL-FWD-02-20261212T091813Z"
FUNDING_MONTHS = ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
PANEL_START = datetime(2026, 10, 15, tzinfo=timezone.utc)
PANEL_END = datetime(2027, 1, 7, tzinfo=timezone.utc)
KINDS = ["markPriceKlines", "premiumIndexKlines", "indexPriceKlines"]


def _latest_prior_manifest() -> Path | None:
    """Latest prior session's backfill manifest (dynamic, PREP-advance-3).

    Bottleneck removed: PREP-advance-2 hard-coded the PREP-advance-1
    manifest, so a verbatim copy-forward in any later session would
    sha256-verify against a stale manifest and silently skip the
    intervening session's provenance (and re-probe cells it downloaded).
    Deriving the newest prior session_* manifest makes the copy-forward
    chain correct by construction for every future PREP/EXECUTE session.
    """
    cands = []
    rs = REPO / "research_state"
    for d in rs.iterdir() if rs.is_dir() else []:
        if d.is_dir() and d.name.startswith("session_") and d.name != HERE.name:
            cands += sorted(d.glob("fclr_volfwd_backfill_manifest_*.json"))
    return max(cands, key=lambda p: (p.parent.name, p.name)) if cands else None


PRIOR_MANIFEST = _latest_prior_manifest()
PRIOR_SESSION = (PRIOR_MANIFEST.parent.name if PRIOR_MANIFEST
                 else "session_20261213T034702Z")
HEAD_WORKERS = 8
HEAD_TIMEOUT = 20


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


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
    days = (PANEL_END - PANEL_START).days + 1
    for sym in SYMBOLS:
        for i in range(days):
            date = (PANEL_START + timedelta(days=i)).strftime("%Y-%m-%d")
            ym = date[:7]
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


def head_status(url: str) -> tuple[str | None, int | None]:
    try:
        req = urllib.request.Request(url, method="HEAD",
                                     headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=HEAD_TIMEOUT) as r:
            return str(r.status), r.status
    except Exception as e:
        return f"{type(e).__name__}: {e}", getattr(e, "code", None)


def download_and_verify(f: dict, rec: dict) -> dict:
    data = None
    last_err = None
    for attempt in range(1, 3):
        rec["attempts"] = attempt
        try:
            req = urllib.request.Request(f["url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                rec["http_status"] = r.status
                data = r.read()
            if data:
                break
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            rec["http_status"] = getattr(e, "code", None)
    if data is None:
        rec.update({"action": "FAILED", "error": last_err, "testzip": False})
        return rec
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
    return rec


def main() -> None:
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    prior = {}
    if PRIOR_MANIFEST is not None and PRIOR_MANIFEST.exists():
        pm = json.loads(PRIOR_MANIFEST.read_text())
        prior = {r["zip_rel"]: r for r in pm.get("records", [])}
    files = expected_files()
    pending = []  # (index, file, record) needing a network probe
    records: list[dict | None] = [None] * len(files)
    n_skip = 0
    for i, f in enumerate(files):
        rec = {"symbol": f["symbol"], "kind": f["kind"], "month": f["month"],
               "date": f["date"], "url": f["url"],
               "zip_rel": str(f["zip_path"].relative_to(REPO)),
               "attempts": 0, "http_status": None, "action": None}
        prec = prior.get(rec["zip_rel"])
        if (prec and prec.get("zip_sha256") and f["zip_path"].exists()
                and f["csv_path"].exists()
                and sha256_file(f["zip_path"]) == prec["zip_sha256"]
                and sha256_file(f["csv_path"]) == prec.get("csv_sha256")):
            rec.update({"action": "SKIP_PRESENT_VERIFIED",
                        "verify_basis": f"sha256 match vs prior manifest {PRIOR_SESSION}",
                        "zip_bytes": f["zip_path"].stat().st_size,
                        "zip_sha256": prec["zip_sha256"], "csv_sha256": prec.get("csv_sha256"),
                        "csv_bytes": f["csv_path"].stat().st_size, "testzip": True,
                        "rows": prec.get("rows"), "ts_min": prec.get("ts_min"),
                        "ts_max": prec.get("ts_max")})
            n_skip += 1
            records[i] = rec
            continue
        ver = verify(f["zip_path"], f["csv_path"], f["kind"], f["month"])
        if ver is not None:
            rec.update({"action": "SKIP_PRESENT_VERIFIED",
                        "verify_basis": "full zip/csv verify (not in prior manifest or sha drift)",
                        "zip_bytes": f["zip_path"].stat().st_size,
                        "zip_sha256": sha256_bytes(f["zip_path"].read_bytes()),
                        "csv_sha256": sha256_bytes(f["csv_path"].read_bytes()),
                        "csv_bytes": f["csv_path"].stat().st_size, "testzip": True, **ver})
            n_skip += 1
            records[i] = rec
            continue
        pending.append((i, f, rec))
    print(f"local verify done: skip={n_skip} remainder_to_probe={len(pending)}", flush=True)
    # Remainder-only network probe: one HEAD each, bounded concurrency.
    with ThreadPoolExecutor(max_workers=HEAD_WORKERS) as ex:
        head_results = list(ex.map(lambda t: head_status(t[1]["url"]), pending))
    n_ok = n_fail = 0
    for (i, f, rec), (err, code) in zip(pending, head_results):
        rec["attempts"] = 1
        rec["http_status"] = code
        rec["probe"] = "HEAD remainder-only (1 try)"
        if code == 200:
            rec = download_and_verify(f, rec)
        else:
            rec.update({"action": "FAILED", "error": err, "testzip": False})
        if rec["action"] == "DOWNLOADED_VERIFIED":
            n_ok += 1
        else:
            n_fail += 1
        records[i] = rec
    assert all(r is not None for r in records)
    manifest = {
        "campaign_id": CAMPAIGN_ID,
        "session": SESSION.name,
        "started_utc": started,
        "finished_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "Binance Vision public archive (unauthenticated)",
        "mode": ("remainder-only probe: present cells sha256 re-verified locally vs "
                 f"{PRIOR_SESSION} manifest; only FAILED remainder HEAD-probed "
                 f"(1 try, {HEAD_WORKERS}-way concurrency); HTTP-200 remainder cells "
                 "downloaded+verified as in the full backfill script"),
        "expected_files": len(files),
        "downloaded_verified": n_ok, "skipped_present_verified": n_skip,
        "failed_or_unverified": n_fail,
        "all_verified": n_fail == 0 and (n_ok + n_skip) == len(files),
        "cells": {"funding_monthly_expected": 35, "daily_panel_expected": len(files) - 35,
                  "note": "funding 2026-06..12 x5; daily panel 2026-10-15..2027-01-07 x3 kinds x5 syms; missing-only fetched; PREP: not-yet-published cells (future dates) record FAILED/404 honestly and are retried in the EXECUTE session"},
        "records": records,
    }
    (SESSION / f"fclr_volfwd_backfill_manifest_{UTC_STAMP}.json").write_text(json.dumps(manifest, indent=1))
    md = [f"# Backfill Manifest — FCLR-VOL-FWD-02 PREP-advance-5 remainder-only probe ({SESSION.name})", "",
          f"- Started: {manifest['started_utc']}  Finished: {manifest['finished_utc']}",
          f"- Source: {manifest['source']} (unauthenticated)",
          f"- Mode: {manifest['mode']}",
          f"- Expected files: {len(files)}",
          f"- Downloaded+verified: {n_ok}; skipped present+verified: {n_skip}; failed/unverified (404 remainder): {n_fail}",
          f"- All verified: {manifest['all_verified']}", "",
          "Present-cell verification is local sha256 against the prior session manifest; "
          "network is touched only for remainder cells that were FAILED in the prior manifest.", ""]
    fails = [r for r in records if r["action"] in ("FAILED", "DOWNLOADED_UNVERIFIED")]
    if fails:
        md += ["## Failures (byte-level)", ""]
        for r in fails:
            md.append(f"- {r['zip_rel']} url={r['url']} http={r['http_status']} attempts={r['attempts']} err={r.get('error')}")
    else:
        md += ["No failures.", ""]
    (SESSION / f"fclr_volfwd_backfill_manifest_{UTC_STAMP}.md").write_text("\n".join(md))
    print(json.dumps({k: manifest[k] for k in
                      ("expected_files", "downloaded_verified", "skipped_present_verified",
                       "failed_or_unverified", "all_verified")}, indent=1))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""FCLR-NEXT-SOURCE-DISCOVERY-02 bounded unauthenticated source probe.

One GET (or one small POST for Hyperliquid meta) per candidate, 15s timeout,
no credentials, no retries beyond one. Records status, headers, body size,
sha256 of sampled body, and a short preview. Emits probe + source-registry +
viability-decision JSON/MD next to this script. No outcome data is touched.
"""
import hashlib, json, sys, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TS = HERE.name.removeprefix("session_")
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

CANDIDATES = [
    ("binance_vision_funding_listing_btcusdt",
     "GET", "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/fundingRate/BTCUSDT/", None,
     "Binance Vision S3 listing: which fundingRate months exist for BTCUSDT (incl. 2024-01..03 cache gap)"),
    ("binance_vision_funding_202401_sample",
     "HEAD", "https://data.binance.vision/data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-2024-01.zip", None,
     "HEAD on BTCUSDT fundingRate 2024-01 monthly zip"),
    ("binance_vision_liquidation_snapshot_listing",
     "GET", "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/liquidationSnapshot/BTCUSDT/", None,
     "Binance Vision liquidationSnapshot prefix existence test"),
    ("bybit_v5_funding_history_public",
     "GET", "https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&limit=5", None,
     "Bybit unauthenticated public funding history (recent-window check)"),
    ("okx_public_funding_rate",
     "GET", "https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP", None,
     "OKX unauthenticated public funding rate (current-value check)"),
    ("hyperliquid_info_meta_post",
     "POST", "https://api.hyperliquid.xyz/info", b'{"type":"meta"}',
     "Hyperliquid info meta (unauthenticated POST, universe check only)"),
    ("huggingface_datasets_search_liquidation",
     "GET", "https://huggingface.co/api/datasets?search=liquidation&limit=20", None,
     "Hugging Face public dataset search: liquidation"),
    ("zenodo_records_search_liquidation",
     "GET", "https://zenodo.org/api/records?q=liquidation%20perpetual%20futures&size=5", None,
     "Zenodo public records search: liquidation perpetual futures"),
]

def probe(name, method, url, body, note):
    req = urllib.request.Request(url, data=body, method=method,
                                 headers={"User-Agent": "FCLR-source-probe/1.0"})
    rec = {"name": name, "method": method, "url": url, "note": note,
           "probed_utc": NOW, "status": None, "error": None,
           "content_type": None, "content_length": None, "etag": None,
           "last_modified": None, "body_bytes_sampled": 0, "body_sha256": None,
           "body_preview": ""}
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            rec["status"] = r.status
            rec["content_type"] = r.headers.get("Content-Type")
            rec["content_length"] = r.headers.get("Content-Length")
            rec["etag"] = r.headers.get("ETag")
            rec["last_modified"] = r.headers.get("Last-Modified")
            if method != "HEAD":
                data = r.read(65536)
                rec["body_bytes_sampled"] = len(data)
                rec["body_sha256"] = hashlib.sha256(data).hexdigest()
                rec["body_preview"] = data[:600].decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        rec["status"] = e.code; rec["error"] = f"HTTPError {e.code} {e.reason}"
        try:
            data = e.read(4096); rec["body_bytes_sampled"] = len(data)
            rec["body_preview"] = data[:600].decode("utf-8", "replace")
        except Exception: pass
    except Exception as e:
        rec["error"] = f"{type(e).__name__}: {e}"
    return rec

def main():
    results = [probe(*c) for c in CANDIDATES]
    probe_out = {"campaign": f"FCLR-NEXT-SOURCE-DISCOVERY-02-{TS}", "generated_utc": NOW,
                 "unauthenticated_only": True, "candidates": results}
    (HERE / f"fclr_nextsrcdisc02_probe_{TS}.json").write_text(json.dumps(probe_out, indent=2))
    lines = [f"# FCLR-NEXT-SOURCE-DISCOVERY-02 probe ({NOW})", "",
             "Bounded unauthenticated probes; no credentials; no outcome data read.", ""]
    for r in results:
        lines += [f"## {r['name']}", f"- {r['method']} {r['url']}",
                  f"- status: {r['status']}  error: {r['error']}",
                  f"- content-type: {r['content_type']}  length: {r['content_length']}  etag: {r['etag']}",
                  f"- sampled bytes: {r['body_bytes_sampled']}  sha256: {r['body_sha256']}",
                  f"- preview: `{r['body_preview'][:300]}`", ""]
    (HERE / f"fclr_nextsrcdisc02_probe_{TS}.md").write_text("\n".join(lines))

    registry = {"campaign": probe_out["campaign"], "generated_utc": NOW,
                "rubric": {"min_symbols": 5, "min_blocks": ">=3 non-overlapping 30-day blocks",
                           "completeness_doc_required": True, "license_ok_required": True,
                           "unauthenticated_only": True, "no_requester_pays": True},
                "sources": [{"name": r["name"], "url": r["url"], "method": r["method"],
                             "access_date_utc": r["probed_utc"], "http_status": r["status"],
                             "error": r["error"], "etag": r["etag"],
                             "last_modified": r["last_modified"],
                             "body_sha256_sampled": r["body_sha256"]} for r in results],
                "prior_sweep": "research_state/data_source_registry_alt_hunt.json (2026-11-04): 44 NO-GO, 1 GO (ironflow, exhausted/capped)"}
    (HERE / f"fclr_nextsrcdisc02_source_registry_{TS}.json").write_text(json.dumps(registry, indent=2))
    md = [f"# Source registry — FCLR-NEXT-SOURCE-DISCOVERY-02 ({NOW})", ""]
    for s in registry["sources"]:
        md.append(f"- **{s['name']}** — {s['method']} {s['url']} → HTTP {s['http_status']} ({s['error'] or 'ok'})")
    md += ["", "Rubric: >=5 symbols, >=3 non-overlapping 30-day blocks, documented completeness, license OK, unauthenticated, no requester-pays."]
    (HERE / f"fclr_nextsrcdisc02_source_registry_{TS}.md").write_text("\n".join(md))
    print(f"probed {len(results)} candidates; statuses={[r['status'] for r in results]}")
    return 0

if __name__ == "__main__":
    sys.exit(main())

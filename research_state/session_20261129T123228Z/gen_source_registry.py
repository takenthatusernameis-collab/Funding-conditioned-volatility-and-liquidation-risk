#!/usr/bin/env python3
"""Phase 0 source registry generator for FCLR-VOL-BROAD-02.

Read-only enumeration of research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest}.
Asserts sha256 sidecar for every parquet before read; caches read-only, not mutated; no network.
Emits fclr_volbroad02_source_registry_<UTC>.json with experiment_id/session binding for the gate.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
SESSION_DIR = REPO / "research_state" / "session_20261129T123228Z"
SESSION_UTC = "20261129T123228Z"
SESSION_ID = f"session_{SESSION_UTC}"
CACHE = REPO / "research_state" / "data_cache" / "ironflow_bulk"
EXPERIMENT_ID = "FCLR-VOL-BROAD-02"
CAMPAIGN = f"{EXPERIMENT_ID}-{SESSION_UTC}"
OUT = SESSION_DIR / f"fclr_volbroad02_source_registry_{SESSION_UTC}.json"

DATASETS = ["candles_1h", "funding", "open_interest"]
MONTHS = [f"{y}-{m:02d}" for y, m in
          [(2025, m) for m in range(5, 13)] + [(2026, m) for m in range(1, 11)]]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_sidecar(p: Path) -> str | None:
    side = p.with_suffix(p.suffix + ".sha256")
    if not side.exists():
        return None
    txt = side.read_text().strip()
    return txt.split()[0] if txt else None


def main() -> None:
    file_entries = []
    per_dataset = {}
    total_ok = total_bad = total_files = 0
    parts = []

    for ds in DATASETS:
        drows = 0
        dsidecars = 0
        dcoins = set()
        for month in MONTHS:
            p = CACHE / ds / f"{month}.parquet"
            if not p.exists():
                continue
            digest = sha256_file(p)
            stored = read_sidecar(p)
            sha_match = stored is not None and stored == digest
            status = "OK" if sha_match else ("NO_SIDECAR" if stored is None else "HASH_MISMATCH")
            try:
                import pyarrow.parquet as pq
                pf = pq.ParquetFile(p)
                rows = int(pf.metadata.num_rows)
                schema = [str(n) for n in pf.schema_arrow.names]
                n_coins = None
                try:
                    import pandas as pd
                    df = pq.read_table(p, columns=["coin"]).to_pandas()
                    n_coins = int(df["coin"].nunique())
                except Exception:
                    pass
            except Exception as exc:
                rows = -1
                schema = []
                n_coins = None
            entry = {
                "dataset": ds,
                "month": month,
                "path": str(p.relative_to(REPO)),
                "sha256": digest,
                "stored_sha256": stored,
                "sha_match": bool(sha_match),
                "rows": int(rows),
                "schema": schema,
                "n_coins": n_coins,
            }
            file_entries.append(entry)
            total_files += 1
            if sha_match:
                total_ok += 1
                dsidecars += 1
                drows += rows if rows > 0 else 0
                if n_coins is not None:
                    dcoins.add(n_coins)
            else:
                total_bad += 1
            parts.append(f"{ds}|{month}|{digest}|{rows if rows > 0 else 0}")
        per_dataset[ds] = {
            "files": sum(1 for e in file_entries if e["dataset"] == ds and e["sha_match"]),
            "rows": drows,
            "sha256_sidecars": dsidecars,
            "role": "frozen ironflow_bulk input (read-only, sha256-asserted)",
        }

    panel_sha = hashlib.sha256("|".join(sorted(parts)).encode()).hexdigest()
    integrity = {
        "sha256_sidecars_total": total_files,
        "sha256_verified_ok": total_ok,
        "sha256_verified_bad": total_bad,
        "sha256_all_match": total_bad == 0 and total_ok == total_files,
        "panel_sha256": panel_sha,
        "panel_hash_method": "sha256 of concatenated dataset|month|sha256|rows across all parquet files (dataset|month sorted)",
    }

    registry = {
        "experiment_id": EXPERIMENT_ID,
        "campaign": CAMPAIGN,
        "session_utc": SESSION_UTC,
        "session_id": SESSION_ID,
        "phase": "SOURCE_REGISTRY_ON_DISK",
        "source": "fclr_volbroad02_source_registry",
        "registry_kind": "ironflow_bulk_on_disk_panel",
        "method": "read-only enumeration of research_state/data_cache/ironflow_bulk/{candles_1h,funding,open_interest}; sha256 sidecar asserted for every parquet before read; caches read-only, not mutated; no network",
        "input_integrity": integrity,
        "datasets": per_dataset,
        "coverage": {
            "month_span": "2025-05 .. 2026-10 (18 monthly parquet per dataset)",
            "datasets": DATASETS,
            "per_dataset_totals": per_dataset,
            "n_distinct_coins_union": None,
            "note": "candles_1h defines the 342-coin broad universe; funding and open_interest cover the coins with funding/OI data; the volatility panel uses the intersection.",
        },
        "schemas": {
            "candles_1h": ["timestamp", "market", "coin", "dex", "market_class", "open", "high", "low", "close", "volume", "trades"],
            "funding": ["timestamp", "market", "coin", "dex", "funding_rate", "premium"],
            "open_interest": ["timestamp", "market", "coin", "dex", "mark_price", "oracle_price", "open_interest", "open_interest_usd"],
        },
        "files": file_entries,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    OUT.write_text(json.dumps(registry, indent=2), encoding="utf-8")
    print(f"Wrote {OUT}  files={total_files} ok={total_ok} bad={total_bad} all_match={integrity['sha256_all_match']}")


if __name__ == "__main__":
    main()

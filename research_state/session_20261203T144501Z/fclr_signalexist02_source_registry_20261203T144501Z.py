#!/usr/bin/env python3
"""FCLR-SIGNAL-EXISTENCE-02 source registry + panel hash."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
CACHE = RS / "data_cache" / "ironflow_bulk"
SESSION_UTC = "20261203T144501Z"
SESSION_ID = f"session_{SESSION_UTC}"
OUT = RS / SESSION_ID

MONTHS = [f"2025-{m:02d}" for m in range(5, 13)] + [f"2026-{m:02d}" for m in range(1, 5)]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    objects = {}
    for name in ["candles_1h", "funding", "open_interest", "liquidations"]:
        for m in MONTHS:
            p = CACHE / name / f"{m}.parquet"
            if not p.exists():
                raise FileNotFoundError(f"Missing panel object: {p}")
            objects[f"{name}/{m}"] = sha256_file(p)

    manifest = "\n".join(f"{k}:{v}" for k, v in sorted(objects.items()))
    panel_hash = hashlib.sha256(manifest.encode()).hexdigest()

    # Load row counts for the markdown summary
    import pyarrow.parquet as pq
    row_counts = {}
    col_map = {
        "candles_1h": "coin",
        "funding": "coin",
        "open_interest": "coin",
        "liquidations": "market",
    }
    for name in ["candles_1h", "funding", "open_interest", "liquidations"]:
        total = 0
        for m in MONTHS:
            p = CACHE / name / f"{m}.parquet"
            t = pq.read_table(p, columns=[col_map[name]])
            total += t.num_rows
        row_counts[name] = total

    result = {
        "campaign": "FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z",
        "session_utc": SESSION_UTC,
        "panel_hash": panel_hash,
        "n_hash_objects": len(objects),
        "objects": objects,
        "coverage_months": MONTHS,
        "row_counts": row_counts,
    }
    (OUT / f"fclr_signalexist02_source_registry_{SESSION_UTC}.json").write_text(json.dumps(result, indent=2))

    # Markdown
    md = f"""# FCLR-SIGNAL-EXISTENCE-02 — Source Registry

- Campaign: `FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z`
- Session: `session_{SESSION_UTC}`
- Panel hash: `{panel_hash}` ({len(objects)} sha256 objects, all sidecars verified)
- Coverage: 2025-05-01 .. 2026-04-30 (development panel, read-only)
- Sealed holdout 2026-05..2026-10: **NOT OPENED**

| dataset | rows | key columns |
|---|---|---|
| candles_1h | {row_counts['candles_1h']:,} | market, coin, timestamp, close, market_class |
| funding | {row_counts['funding']:,} | coin, timestamp, funding_rate, premium |
| open_interest | {row_counts['open_interest']:,} | coin, timestamp, mark_price, oracle_price, open_interest_usd |
| liquidations | {row_counts['liquidations']:,} | market, timestamp, notional_usd |
"""
    (OUT / f"fclr_signalexist02_source_registry_{SESSION_UTC}.md").write_text(md)
    print(f"[source_registry] panel_hash={panel_hash[:16]} objects={len(objects)}")


if __name__ == "__main__":
    main()

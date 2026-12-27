#!/usr/bin/env python3
"""Coverage-only frontier recompute for FCLR-VOL-FWD-02 forward look 2 (PREP).

Recursive **/*.csv discovery (precedent _find_kline_csv logic). Reads file
existence and row counts ONLY -- no feature, target, or outcome computed/read.
Forward cell: panel 2026-10-15..2027-01-07 (train 2026-10-25..2026-11-23,
embargo 2026-11-24..30, test 2026-12-01..31, +7d target-maturity buffer),
funding months 2026-06..12 (90d pct lookback + origins). PREP phase: the
December block is still maturing, so incomplete/404 cells are EXPECTED and
recorded honestly; exit 1 while incomplete. No outcome is computed here.

Usage: python3 fclr_volfwd_frontier_recompute_<UTC>.py
Writes sibling .json/.md. Exit 0 iff panel+funding complete.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CACHE = REPO / "research_state" / "data_cache"
UTC = timezone.utc
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
KINDS = ("markPriceKlines", "premiumIndexKlines", "indexPriceKlines")
PANEL_START = datetime(2026, 10, 15, tzinfo=UTC)
PANEL_END = datetime(2027, 1, 7, tzinfo=UTC)
FUNDING_MONTHS = ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
CAMPAIGN_ID = "FCLR-VOL-FWD-02-20261212T091813Z"
SESSION_ID = HERE.name  # gate-bound: frontier JSON must bind to its session


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def main() -> int:
    days = (PANEL_END - PANEL_START).days + 1
    per_sym = {}
    incomplete = []
    for sym in SYMBOLS:
        bad = []
        for i in range(days):
            d = PANEL_START + timedelta(days=i)
            ds = d.strftime("%Y-%m-%d")
            base = month_dir(sym, ds[:7])
            missing_kinds = [k for k in KINDS
                             if count_rows(find_kline_csv(base, k, ds, sym)) < 24]
            if missing_kinds:
                bad.append({"date": ds, "missing_or_short_kinds": missing_kinds})
        per_sym[sym] = {"days_expected": days, "incomplete_days": bad}
        incomplete.extend({"symbol": sym, **b} for b in bad)
    funding = {ym: all(funding_present(s, ym) for s in SYMBOLS) for ym in FUNDING_MONTHS}
    funding_missing = [f"{s}:{ym}" for ym in FUNDING_MONTHS for s in SYMBOLS
                       if not funding_present(s, ym)]
    complete = not incomplete and not funding_missing
    # PREP-advance-4: split readiness. Daily cells and the funding-monthly
    # zip publish on different cadences; the combined boolean alone hid
    # which input was missing (the driver refuses EXECUTE on either alone).
    daily_panel_complete = not incomplete
    funding_monthly_complete = not funding_missing
    out = {
        "campaign_id": CAMPAIGN_ID,
        "session_id": SESSION_ID,
        "generated_utc": now_utc(),
        "method": "recursive **/*.csv via _find_kline_csv logic; row counts only; no outcomes computed or read",
        "forward_cell": {
            "panel_start": "2026-10-15", "panel_end": "2027-01-07",
            "train": ["2026-10-25", "2026-11-23"],
            "embargo": ["2026-11-24", "2026-11-30"],
            "test": ["2026-12-01", "2026-12-31"],
        },
        "symbols": SYMBOLS,
        "kinds": list(KINDS),
        "per_symbol": per_sym,
        "n_incomplete_symbol_days": len(incomplete),
        "incomplete_symbol_days": incomplete,
        "funding_month_complete": funding,
        "funding_missing": funding_missing,
        "daily_panel_complete": daily_panel_complete,
        "funding_monthly_complete": funding_monthly_complete,
        "panel_and_funding_complete": complete,
        "never_tested_before": "2026-12 test window is outside every TESTED_WINDOWS entry (2026-11 consumed by look 1; latest other entry ends 2026-10-31) and was never scored as a test window by any executed campaign; no December 2026 outcome has been computed",
    }
    suffix = HERE.name.removeprefix("session_")
    jp = HERE / f"fclr_volfwd_frontier_recompute_{suffix}.json"
    jp.write_text(json.dumps(out, indent=2, sort_keys=True))
    md_lines = [
        "# Frontier Recompute — FCLR-VOL-FWD-02 forward look 2 PREP (coverage only)",
        "",
        f"- Generated: {out['generated_utc']}",
        f"- Campaign: {CAMPAIGN_ID}",
        f"- Forward cell panel 2026-10-15..2027-01-07 complete: {complete}",
        f"- Incomplete symbol-days: {len(incomplete)}; funding missing: {funding_missing}",
        f"- Split readiness: daily_panel_complete={daily_panel_complete}; "
        f"funding_monthly_complete={funding_monthly_complete} "
        "(monthly funding publishes later than daily cells; EXECUTE requires both)",
        "",
        "Method: recursive `**/*.csv` discovery; file existence + row counts only. No outcome computed or read.",
    ]
    if incomplete:
        md_lines += ["", "## Incomplete symbol-days (date: missing kinds)", ""]
        for r in incomplete:
            md_lines.append(f"- {r['symbol']} {r['date']}: {r['missing_or_short_kinds']}")
    else:
        md_lines += ["", "No incomplete symbol-days in panel window."]
    mp = HERE / f"fclr_volfwd_frontier_recompute_{suffix}.md"
    mp.write_text("\n".join(md_lines) + "\n")
    print(json.dumps({"complete": complete,
                      "daily_panel_complete": daily_panel_complete,
                      "funding_monthly_complete": funding_monthly_complete,
                      "n_incomplete": len(incomplete),
                      "funding_missing": funding_missing,
                      "first_incomplete": incomplete[:5]}, indent=2))
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())

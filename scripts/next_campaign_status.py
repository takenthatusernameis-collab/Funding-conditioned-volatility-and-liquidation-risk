#!/usr/bin/env python3
"""Campaign truth: what is actually executable right now.

Two failure modes this script exists to prevent:

1. A session declares "no frozen prereg remains executable" while a valid,
   pre-outcomes prereg exists whose experiment id simply has no matching
   evaluation artifact (this happened for FCLR-FWD-VOL-2024Q4-CROSS, which sat
   frozen and unexecuted for ~1 hour across several sessions because the
   executor hardcoded a different filename stem).
2. A session declares the cached data exhausted while a complete, disjoint,
   never-tested window is still on disk.
3. A session declares the whole campaign exhausted because the *Binance 5-symbol*
   design has no feasible run left, while a completely separate cached dataset
   (the ironflow Hyperliquid bulk parquet: 1h candles + funding + OI + observed
   liquidation events) still has an untouched region. This actually happened: the
   tool reported "cache frontier EXHAUSTED" while 2025-11..2026-04 (181 days,
   ~180 native-perp coins with observed liquidation labels) had never been scored.
4. A session re-runs an already executed disjoint test month because the frontier
   list was not updated with the sealed singleton/3-block cells. The 2025-06,
   2025-11, 2025-12, and 2024-06 test months are all consumed by executed
   evaluation artifacts and must never be proposed as fresh test blocks again.

Reads only. No network. No outcome computation.

Usage:
  python3 scripts/next_campaign_status.py
  python3 scripts/next_campaign_status.py --json
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RS = REPO / "research_state"
CACHE = RS / "data_cache"

SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
KINDS = ("markPriceKlines", "premiumIndexKlines", "indexPriceKlines")

# Ironflow Hyperliquid bulk cache. This is a DIFFERENT data domain from the
# Binance 5-symbol cache above: many native perps, hourly candles + funding + OI
# + observed liquidation events, CC BY 4.0, unauthenticated, already on disk.
BULK = RS / "data_cache" / "ironflow_bulk"
BULK_DATASETS = ("candles_1h", "funding", "open_interest", "liquidations")
# Regions already consumed by a sealed/terminal cell in the Hyperliquid domain.
# 2026-01-18..2026-04-30 was the FullHist forward reserve; it is now tested and
# exhausted by TRACKA-LIQ-XSEC-FORWARD (EXPLORATORY_NULL) and TRACKA-VOL-FORWARD
# (EXPLORATORY_NULL/VALID_EXPLORATORY) per AGENT_HANDOFF 2026-11-14T13:15:35Z.
# Do NOT re-list it as an executable frontier.
BULK_TESTED_WINDOWS = [
    # Arm A train/embargo + Arm B burn-in/scored region of the FullHist campaign.
    ("2025-05-25", "2026-01-17", "TRACKA-VOL-FULLHIST + TRACKA-LIQ-XSEC (NOT_MET/EXPLORATORY_NULL)"),
    # Forward reserve consumed by the 2026Q1Q2 forward cells.
    ("2026-01-18", "2026-04-30", "TRACKA-LIQ-XSEC-FORWARD + TRACKA-VOL-FORWARD (EXPLORATORY_NULL; region exhausted)"),
    # FCLR-011 sealed PASS test window (2026-05-08..2026-08-06, 3 blocks x 30d, 91d).
    # Consumed by the sealed FCLR-011 evaluation; do NOT re-list as untouched.
    ("2026-05-01", "2026-08-06", "FCLR-011 sealed PASS test window (2026-05-08..2026-08-06; EXPLORATORY_ONLY)"),
    # FCLR-FWD-VOL-011-CONFIRM forward walk (2026-08-03..2026-10-31, 3 blocks x 30d).
    # NOT_REPLICATED (rel -5.55%, CI favours B1); do NOT re-list as untouched.
    ("2026-08-03", "2026-10-31", "FCLR-FWD-VOL-011-CONFIRM forward walk (2026-08-03..2026-10-31; NOT_REPLICATED)"),
]
# A forward cell is allowed to use a shorter, pre-registered window when the
# untouched region cannot fit the 30/30/30 rolling-origin skeleton. Minimum for
# that reduced design: 60 train + 7 embargo + 3 x 10 test = 97 days.
MIN_FORWARD_DESIGN_DAYS = 60 + 7 + 3 * 10

# Windows already consumed by a sealed or terminal cell. Keep this list honest:
# a window listed here must not be re-proposed as "new".
#
# FCLR-LEDGER-INTEGRITY-01 (2026-11-17T23:45:00Z): FCLR-003's sealed NEGATIVE
# test window (2024-10-02..2024-12-31) was missing here, so the mark+funding
# frontier reported 2024-10/11/12 as "individually feasible / never tested".
# Those are FCLR-003 *test* months (B0/B1/C1 already scored on them); re-listing
# them as fresh invites a direct re-score of sealed data, a §17 violation. The
# prior certification reached the right conclusion (closed, <3 blocks) via an
# incomplete ledger; this entry makes the enumeration honest. FCLR-002's test
# window (2024-07-23..2024-09-30) is already covered by the 2024Q4-CROSS row.
TESTED_WINDOWS = [
    ("2024-07-23", "2024-09-30", "FCLR-FWD-VOL-2024Q4-CROSS (NOT_REPLICATED)"),
    ("2024-10-02", "2024-12-31", "FCLR-003 sealed NEGATIVE test window (NOT_SUPPORTED)"),
    ("2025-02-01", "2025-05-31", "FCLR-FWD-VOL-2025-CROSS (NOT_REPLICATED)"),
    ("2026-05-01", "2026-08-31", "FCLR-011 sealed PASS + FCLR-FWD-VOL-011-CONFIRM"),
    ("2026-08-03", "2026-10-31", "FCLR-FWD-VOL-011-CONFIRM forward walk"),
    ("2025-07-23", "2025-10-15", "FCLR-FWD-VOL-2025H2-CROSS (NOT_REPLICATED)"),
    ("2026-01-01", "2026-04-01", "FCLR-FWD-VOL-2025Q1Q2-CROSS (NOT_REPLICATED)"),
    # Executed disjoint singleton/3-block cells. Keep these exact months out of
    # the "never-tested" frontier; otherwise the status tool tells the next
    # session to re-run sealed test windows.
    ("2024-06-01", "2024-06-30", "FCLR-FWD-VOL-2024-DISJOINT-2024-06 (EXPLAINED_BY_ESTIMATOR; singleton)"),
    ("2025-06-01", "2025-06-30", "FCLR-FWD-VOL-2025-DISJOINT-CROSS (EXPLORATORY_NULL)"),
    ("2025-11-01", "2025-11-30", "FCLR-FWD-VOL-2025-DISJOINT-CROSS (EXPLORATORY_NULL)"),
    ("2025-12-01", "2025-12-31", "FCLR-FWD-VOL-2025-DISJOINT-CROSS (EXPLORATORY_NULL)"),
    # FCLR-VOL-BACKFILL-01 disjoint cells executed NOT_SUPPORTED
    # (session_20261211T205004Z, recompute all_checks_match=true). Without
    # these rows the tool kept advertising already-scored cells as
    # "never-tested FEASIBLE" -- the misdirection bottleneck removed here.
    ("2024-03-01", "2024-03-31", "FCLR-VOL-BACKFILL-01 disjoint cell (NOT_SUPPORTED)"),
    ("2024-04-01", "2024-04-30", "FCLR-VOL-BACKFILL-01 disjoint cell (NOT_SUPPORTED)"),
    ("2024-05-01", "2024-05-31", "FCLR-VOL-BACKFILL-01 disjoint cell (NOT_SUPPORTED)"),
    ("2025-01-01", "2025-01-31", "FCLR-VOL-BACKFILL-01 disjoint cell (NOT_SUPPORTED)"),
    # FCLR-VOL-FWD-01 forward look 1 consumed 2026-11 (NOT_SUPPORTED at
    # sequential alpha_1=0.025, session_20261212T085247Z). Never re-score.
    ("2026-11-01", "2026-11-30", "FCLR-VOL-FWD-01 forward look 1 (NOT_SUPPORTED)"),
]


def read_json(p: Path):
    try:
        return json.loads(p.read_text())
    except Exception:
        return None


def _campaign_entry(prefix: str, rs: Path) -> dict | None:
    """Return the frontier entry for the newest campaign with this task prefix.

    Campaign-status helpers used to read rank 0 unconditionally. Once a newer
    campaign was promoted to rank 0, closed campaigns (liquidation contagion,
    joint stress/tail, signal existence, GAP-TRACKA-03) reported the rank-0
    campaign id and PREP_ACTIVE status instead of their own COMPLETED_VALIDATED
    entry, inviting a reopening of terminal work. Resolve by task prefix; prefer
    rank 0 when it matches, otherwise the newest generated entry.
    """
    frontier = read_json(rs / "experiment_frontier.json")
    if not isinstance(frontier, list):
        return None
    matching = [
        e for e in frontier
        if str(e.get("task") or "").startswith(prefix)
    ]
    if not matching:
        return None
    rank0 = next((e for e in frontier if e.get("rank") == 0), None)
    if rank0 is not None and str(rank0.get("task") or "").startswith(prefix):
        return rank0
    return max(
        matching,
        key=lambda e: str(e.get("generated") or e.get("last_checked") or ""),
    )


def _tokens(s: str) -> set[str]:
    return {t for t in re.split(r"[^A-Za-z0-9]+", s.upper()) if t}


def evaluation_index() -> list[dict]:
    """Parse each evaluation artifact into {stem, tokens, experiment_id}."""
    out = []
    for ev in RS.glob("evaluation_summary_*.json"):
        d = read_json(ev) or {}
        exp = d.get("experiment_id")
        out.append({
            "path": ev.name,
            "experiment_id": exp,
            "tokens": _tokens(exp) if exp else _tokens(ev.stem),
        })
    return out


def prereg_status() -> dict:
    """List frozen preregs and whether an evaluation artifact exists for them."""
    evals = evaluation_index()
    rows = []
    for p in sorted(RS.glob("prereg_*.json")):
        d = read_json(p)
        if not d:
            continue
        exp = d.get("experiment_id") or p.stem
        status = d.get("status")
        frozen = bool(d.get("frozen_before_outcomes") or d.get("pre_registered_before_outcomes"))
        post = d.get("outcome_data_inspected_before_freeze")
        # Executed iff some evaluation artifact names this exact experiment id, or
        # shares its distinctive cell token (e.g. 2024Q4, 2025, 011).
        want = _tokens(exp)
        executed = False
        for ev in evals:
            if ev["experiment_id"] == exp or want <= ev["tokens"]:
                executed = True
                break
        rows.append({
            "prereg": p.name,
            "experiment_id": exp,
            "status": status,
            "frozen_before_outcomes": frozen,
            "outcomes_inspected_before_freeze": post,
            "has_evaluation_artifact": executed,
            # Terminal cells legitimately keep a frozen prereg; only an unexecuted
            # frozen prereg is actionable.
            "actionable_now": bool(frozen and post is False and not executed),
        })
    return {"preregs": rows}


def funding_months(sym: str) -> set[str]:
    """Funding is cached as <SYM>_YYYY_MM/<SYM>-fundingRate-YYYY-MM/*.csv."""
    out = set()
    for d in CACHE.glob(f"{sym}_20??_??/{sym}-fundingRate-*"):
        m = re.search(r"fundingRate-(\d{4}-\d{2})", d.name)
        if m and any(d.glob("**/*.csv")):
            out.add(m.group(1))
    return out


def kline_months(sym: str) -> dict[str, dict[str, int]]:
    """Return {YYYY-MM: {kind: csv_count}} for one symbol.

    Count recursively: some cache months nest per-day CSVs more deeply than the
    original one-level layout. A shallow glob undercounts those months and used
    to make a complete, executable block look absent.
    """
    out: dict[str, dict[str, int]] = {}
    for d in CACHE.glob(f"{sym}_20??_??"):
        m = re.search(r"_(\d{4})_(\d{2})$", d.name)
        if not m:
            continue
        key = f"{m.group(1)}-{m.group(2)}"
        row = out.setdefault(key, {k: 0 for k in KINDS})
        for kind in KINDS:
            for sub in d.glob(f"{kind}-*"):
                row[kind] += len(list(sub.glob("**/*.csv")))
    return out


def ready_windows() -> list[dict]:
    """Complete, funding-backed months that are not already inside a tested window."""
    months: dict[str, dict[str, int]] = {}
    for sym in SYMBOLS:
        for key, counts in kline_months(sym).items():
            tgt = months.setdefault(key, {k: 0 for k in KINDS})
            for k, v in counts.items():
                tgt[k] += v

    funding = set()
    for sym in SYMBOLS:
        funding |= funding_months(sym)

    rows = []
    for key, counts in sorted(months.items()):
        complete = all(counts[k] >= 5 * 25 for k in KINDS)  # ~5 symbols x ~30 days
        if not complete:
            continue
        overlaps = [lbl for (a, b, lbl) in TESTED_WINDOWS if a[:7] <= key <= b[:7]]
        rows.append({
            "month": key,
            "mark_csv": counts["markPriceKlines"],
            "premium_csv": counts["premiumIndexKlines"],
            "index_csv": counts["indexPriceKlines"],
            "funding_available": key in funding,
            "inside_tested_window": bool(overlaps),
            "tested_by": overlaps[0] if overlaps else None,
        })
    return rows


# A rolling-origin design needs, for each of 3 non-overlapping 30-day test
# blocks, >=30 days of prior train plus a 7-day embargo. The minimum span is
# therefore 30 (train) + 7 (embargo) + 3 x 30 (tests) = 127 days.
MIN_DESIGN_DAYS = 30 + 7 + 3 * 30


def _month_days(key: str) -> int:
    """Days in a YYYY-MM month key (calendar length)."""
    import calendar
    y, m = int(key[:4]), int(key[5:7])
    return calendar.monthrange(y, m)[1]


def design_feasible_months(rows: list[dict]) -> dict:
    """Contiguous runs of ready, funding-backed, untested months that can host a
    full 3-block pre-registered design under MIN_DESIGN_DAYS.

    A month is only usable if it is funding-backed and outside every tested
    window. Only *contiguous* runs matter: a rolling-origin design needs an
    unbroken history. A run shorter than MIN_DESIGN_DAYS cannot support the
    frozen design even though the individual months are 'ready'.
    """
    usable = {w["month"] for w in rows
              if w["funding_available"] and not w["inside_tested_window"]}
    if not usable:
        return {"runs": [], "any_feasible": False}

    ordered = sorted(usable)
    runs: list[list[str]] = []
    cur = [ordered[0]]
    for prev, nxt in zip(ordered, ordered[1:]):
        py, pm = int(prev[:4]), int(prev[5:7])
        ny, nm = int(nxt[:4]), int(nxt[5:7])
        pm += 1
        if pm > 12:
            pm = 1
            py += 1
        if (ny, nm) == (py, pm):
            cur.append(nxt)
        else:
            runs.append(cur)
            cur = [nxt]
    runs.append(cur)

    out = []
    for run in runs:
        days = sum(_month_days(m) for m in run)
        out.append({"months": run, "span_days": days,
                    "feasible": days >= MIN_DESIGN_DAYS})
    return {"runs": out, "any_feasible": any(r["feasible"] for r in out),
            "min_design_days": MIN_DESIGN_DAYS}


# A disjoint 30-day block needs 30 days of train + a 7-day embargo + 30 test
# days. Unlike the rolling-origin design above, the three blocks do not need to
# be contiguous: each is an independent, never-tested month with its own train
# history. This is the design used by the current FCLR forward-volatility cells.
MIN_DISJOINT_BLOCKS = 3
DISJOINT_TRAIN_DAYS = 30
DISJOINT_EMBARGO_DAYS = 7
DISJOINT_TEST_DAYS = 30


def _month_start(key: str) -> date:
    return date.fromisoformat(f"{key}-01")


def _month_last_day(key: str) -> date:
    y, m = int(key[:4]), int(key[5:7])
    return date(y, m, _month_days(key))


def _months_between(start: date, end: date) -> list[str]:
    out = []
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def disjoint_block_frontier(rows: list[dict]) -> dict:
    """Find executable, independent 30-day test blocks.

    A block is usable when its test month is complete, funding-backed and not
    inside any tested window, and every calendar month in its 30-day train
    window is complete and funding-backed. Test months must be disjoint from
    prior tested windows; train months may overlap prior windows as legitimate
    pre-test history.

    Returns every ready month as a candidate plus the subset that is feasible.
    The campaign is executable when at least MIN_DISJOINT_BLOCKS blocks are
    feasible.
    """
    month_counts = {w["month"]: w for w in rows}
    blocks = []
    for w in rows:
        if not w.get("funding_available") or w.get("inside_tested_window"):
            continue
        key = w["month"]
        test_start_d = _month_start(key)
        test_end_d = _month_last_day(key)
        train_end_exclusive = test_start_d - timedelta(days=DISJOINT_EMBARGO_DAYS)
        train_start_d = train_end_exclusive - timedelta(days=DISJOINT_TRAIN_DAYS)
        train_months = _months_between(train_start_d, train_end_exclusive - timedelta(days=1))
        missing = []
        for m in train_months:
            c = month_counts.get(m)
            if not c or not c.get("funding_available"):
                missing.append(f"{m}:missing_or_unfunded")
                continue
            counts = {"markPriceKlines": c.get("mark_csv", 0),
                      "premiumIndexKlines": c.get("premium_csv", 0),
                      "indexPriceKlines": c.get("index_csv", 0)}
            if any(counts[k] < 5 * 25 for k in KINDS):
                missing.append(f"{m}:incomplete_kline_coverage")
        feasible = (w.get("funding_available")
                    and not w.get("inside_tested_window")
                    and not missing)
        blocks.append({
            "month": key,
            "train_start": f"{train_start_d.isoformat()}T00:00:00Z",
            "train_end": f"{(train_end_exclusive - timedelta(days=1)).isoformat()}T23:00:00Z",
            "embargo_start": f"{train_end_exclusive.isoformat()}T00:00:00Z",
            "embargo_end": f"{(test_start_d - timedelta(days=1)).isoformat()}T23:00:00Z",
            "test_start": f"{test_start_d.isoformat()}T00:00:00Z",
            "test_end": f"{test_end_d.isoformat()}T23:00:00Z",
            "train_months": train_months,
            "test_days": (test_end_d - test_start_d).days + 1,
            "train_days": DISJOINT_TRAIN_DAYS,
            "embargo_days": DISJOINT_EMBARGO_DAYS,
            "missing_train_months": missing,
            "feasible": bool(feasible),
            "reason": "complete funding-backed untested test block with complete train history"
                      if feasible else "; ".join(missing) or "unfunded or inside tested window",
        })
    feasible_blocks = [b for b in blocks if b["feasible"]]
    return {
        "blocks": blocks,
        "feasible_blocks": feasible_blocks,
        "n_feasible": len(feasible_blocks),
        "any_feasible": bool(feasible_blocks),
        "campaign_feasible": len(feasible_blocks) >= MIN_DISJOINT_BLOCKS,
        "min_blocks": MIN_DISJOINT_BLOCKS,
        "min_train_days": DISJOINT_TRAIN_DAYS,
        "min_embargo_days": DISJOINT_EMBARGO_DAYS,
        "min_test_days": DISJOINT_TEST_DAYS,
    }


# ---------------------------------------------------------------------------
# Mark+funding-only block frontier (B0/B1/C1 estimands: no premium/index C2
# terms). The full-C2 disjoint_block_frontier above requires all three kline
# kinds complete, so it under-reports feasibility for the funding-conditioned
# volatility estimands that only need mark klines + funding. This frontier
# closes the enumeration gap certified in
# session_20261117T072040Z/recompute_design_frontier_certificate_*.py: it
# reports individually-feasible test months AND the subset that is mutually
# non-overlapping on [train_start, test_end]. Blocks must be mutually
# non-overlapping to avoid cross-block train/test leakage.
# ---------------------------------------------------------------------------
MIN_MF_BLOCKS = 3


def mark_months() -> dict[str, int]:
    """Per-month total markPriceKlines CSV count across all 5 symbols."""
    out: dict[str, int] = {}
    for sym in SYMBOLS:
        for d in CACHE.glob(f"{sym}_20??_??"):
            m = re.search(r"_(\d{4})_(\d{2})$", d.name)
            if not m:
                continue
            key = f"{m.group(1)}-{m.group(2)}"
            n = 0
            for sub in d.glob("markPriceKlines-*"):
                n += len(list(sub.glob("**/*.csv")))
            out[key] = out.get(key, 0) + n
    return out


def _inside_tested(month: str) -> bool:
    return any(a[:7] <= month <= b[:7] for (a, b, _lbl) in TESTED_WINDOWS)


def _overlaps(a: tuple, b: tuple) -> bool:
    return max(a[0], b[0]) <= min(a[1], b[1])


def _max_non_overlapping(intervals: list[tuple]) -> list:
    """Greedy earliest-finish selection of mutually non-overlapping intervals."""
    ordered = sorted(intervals, key=lambda x: (x[1], x[0], x[2]))
    chosen: list = []
    last_end = None
    for s, e, name in ordered:
        if last_end is None or s > last_end:
            chosen.append(name)
            last_end = e
    return chosen


def markfund_frontier() -> dict:
    """Mark+funding-only non-overlapping block frontier (B0/B1/C1 estimands).

    A month is mark+funding-complete when, across all 5 symbols, it has >=125
    mark kline CSVs and funding. A test block is individually feasible when its
    test month is mark+funding-complete and outside every tested window and
    every calendar month in its 30-day train window is mark+funding-complete
    (train months may overlap prior tested windows as legitimate history).

    Mutual non-overlap is enforced on [train_start, test_end] across selected
    blocks: the campaign is feasible only when at least MIN_MF_BLOCKS blocks
    can be chosen that do not overlap in train-or-test, which is the honest
    design constraint (overlapping blocks leak across the train/test split).
    """
    marks = mark_months()
    funding: set[str] = set()
    for sym in SYMBOLS:
        funding |= funding_months(sym)

    complete_mf = {m for m, n in marks.items()
                   if n >= 5 * 25 and m in funding}

    candidates = []
    for key in sorted(complete_mf):
        if _inside_tested(key):
            continue
        test_start_d = _month_start(key)
        test_end_d = _month_last_day(key)
        train_end_excl = test_start_d - timedelta(days=DISJOINT_EMBARGO_DAYS)
        train_start_d = train_end_excl - timedelta(days=DISJOINT_TRAIN_DAYS)
        train_months = _months_between(train_start_d,
                                       train_end_excl - timedelta(days=1))
        missing = [m for m in train_months if m not in complete_mf]
        feasible = not missing
        candidates.append({
            "test_month": key,
            "train_start": train_start_d.isoformat(),
            "train_end": (train_end_excl - timedelta(days=1)).isoformat(),
            "embargo_start": train_end_excl.isoformat(),
            "embargo_end": (test_start_d - timedelta(days=1)).isoformat(),
            "test_start": test_start_d.isoformat(),
            "test_end": test_end_d.isoformat(),
            "block_window": [train_start_d, test_end_d],
            "train_months": train_months,
            "individually_feasible": feasible,
            "incomplete_train_months": missing,
            "estimator_scope": "mark+funding-only (B0/B1/C1; no premium/index C2 terms)",
            "test_month_inside_tested_window": False,
        })

    feasible = [c for c in candidates if c["individually_feasible"]]
    intervals = [(c["block_window"][0], c["block_window"][1], c["test_month"])
                 for c in feasible]
    pair_overlaps = []
    for i in range(len(intervals)):
        for j in range(i + 1, len(intervals)):
            if _overlaps(intervals[i], intervals[j]):
                s = max(intervals[i][0], intervals[j][0]).isoformat()
                e = min(intervals[i][1], intervals[j][1]).isoformat()
                pair_overlaps.append({
                    "block_a": intervals[i][2],
                    "block_b": intervals[j][2],
                    "overlap_window": [s, e],
                })
    selection = _max_non_overlapping(intervals)

    usable = sorted(m for m in complete_mf if not _inside_tested(m))
    contiguous_runs = []
    if usable:
        cur = [usable[0]]
        runs = []
        for prev, nxt in zip(usable, usable[1:]):
            py, pm = int(prev[:4]), int(prev[5:7])
            pm += 1
            if pm > 12:
                pm = 1
                py += 1
            ny, nm = int(nxt[:4]), int(nxt[5:7])
            if (ny, nm) == (py, pm):
                cur.append(nxt)
            else:
                runs.append(cur)
                cur = [nxt]
        runs.append(cur)
        for run in runs:
            days = sum(_month_days(m) for m in run)
            contiguous_runs.append({
                "months": run,
                "span_days": days,
                "feasible_ge_min_design_days": days >= MIN_DESIGN_DAYS,
            })

    for c in candidates:
        c["block_window"] = [c["block_window"][0].isoformat(),
                             c["block_window"][1].isoformat()]

    return {
        "estimand": "mark+funding-only",
        "min_blocks_required": MIN_MF_BLOCKS,
        "min_design_days": MIN_DESIGN_DAYS,
        "block_rule": {
            "train_days": DISJOINT_TRAIN_DAYS,
            "embargo_days": DISJOINT_EMBARGO_DAYS,
            "test_days": DISJOINT_TEST_DAYS,
            "mutual_non_overlap_window": "[train_start, test_end]",
        },
        "tested_windows_source": "TESTED_WINDOWS",
        "candidate_test_months": candidates,
        "individually_feasible_months": [c["test_month"] for c in feasible],
        "n_individually_feasible": len(feasible),
        "overlapping_pairs": pair_overlaps,
        "n_overlapping_pairs": len(pair_overlaps),
        "max_mutually_non_overlapping": len(selection),
        "non_overlapping_selection": selection,
        "campaign_feasible_non_overlapping": len(selection) >= MIN_MF_BLOCKS,
        "any_individually_feasible": bool(feasible),
        "contiguous_runs_untested_complete_mf_months": contiguous_runs,
        "any_contiguous_run_ge_min_design_days":
            any(r["feasible_ge_min_design_days"] for r in contiguous_runs),
    }


def bulk_months(dataset: str) -> list[str]:
    """Months present in the ironflow bulk cache for one dataset."""
    d = BULK / dataset
    if not d.exists():
        return []
    return sorted(p.stem for p in d.glob("*.parquet"))


def bulk_frontier() -> dict:
    """Untouched, feasible regions in the ironflow Hyperliquid bulk cache.

    This is the second data domain the old tool was blind to. A region is
    usable when it is outside every tested Hyperliquid window and long enough to
    host a 3-block pre-registered design. Coverage of the datasets is read from
    the parquet month files already on disk; no file-content reads, no network.

    Month granularity is too coarse to be honest here: the Arm B burn-in starts
    mid-month (2025-05-25) and the scored region ends 2026-01-17, so a whole
    month such as 2026-01 is partly tested. This function therefore works in
    *days*: each dataset's month files give a covered month set, and each month
    is clipped to the untested day range before measuring contiguous runs.

    Returns per-dataset month counts and contiguous untouched runs with both the
    full 30/30/30 and the forward-reduced 60/7/3x10 feasibility flags.
    """
    present = {ds: bulk_months(ds) for ds in BULK_DATASETS}
    if not any(present.values()):
        return {"present": present, "runs": [], "any_feasible": False,
                "any_forward_feasible": False,
                "min_design_days": MIN_DESIGN_DAYS,
                "min_forward_design_days": MIN_FORWARD_DESIGN_DAYS}

    common = set(present.get("candles_1h", []))
    for ds in BULK_DATASETS:
        common &= set(present.get(ds, []))
    if not common:
        return {"present": present, "runs": [], "any_feasible": False,
                "any_forward_feasible": False,
                "min_design_days": MIN_DESIGN_DAYS,
                "min_forward_design_days": MIN_FORWARD_DESIGN_DAYS}

    # Expand covered months to a sorted set of UTC dates, then drop tested days.
    import datetime as _dt

    covered: set[_dt.date] = set()
    for m in common:
        y, mo = int(m[:4]), int(m[5:7])
        _, ndays = _month_days(m), None
        for d in range(1, _month_days(m) + 1):
            covered.add(_dt.date(y, mo, d))

    def _tested(day: _dt.date) -> bool:
        for a, b, _lbl in BULK_TESTED_WINDOWS:
            da = _dt.date.fromisoformat(a)
            db = _dt.date.fromisoformat(b)
            if da <= day <= db:
                return True
        return False

    usable = sorted(d for d in covered if not _tested(d))

    runs: list[dict] = []
    cur: list[_dt.date] = []
    for d in usable:
        if cur and (d - cur[-1]).days != 1:
            runs.append(cur)
            cur = []
        cur.append(d)
    if cur:
        runs.append(cur)

    out = []
    for run in runs:
        days = len(run)
        out.append({"start": run[0].isoformat(),
                    "end": run[-1].isoformat(),
                    "span_days": days,
                    "feasible": days >= MIN_DESIGN_DAYS,
                    "feasible_forward": days >= MIN_FORWARD_DESIGN_DAYS})
    return {"present": present, "runs": out,
            "any_feasible": any(r["feasible"] for r in out),
            "any_forward_feasible": any(r["feasible_forward"] for r in out),
            "min_design_days": MIN_DESIGN_DAYS,
            "min_forward_design_days": MIN_FORWARD_DESIGN_DAYS}


HL_CANDLES = RS / "data_cache" / "hyperliquid_candles"
HL_FUNDING = RS / "data_cache" / "hyperliquid_funding"
IRONFLOW_EVENTS = RS / "data_cache" / "ironflow_events"
HL_COINS = ("AAVE", "ADA", "AVAX", "BCH", "BNB", "BTC", "CRV", "DOGE", "ETH",
            "LINK", "LTC", "NEAR", "SOL", "SUI", "UNI", "XRP", "ZEC")


def hl_candle_months() -> dict[str, list[str]]:
    """Months present in hyperliquid_candles/<COIN>/ for each coin."""
    out: dict[str, list[str]] = {}
    if not HL_CANDLES.exists():
        return out
    for coin in HL_COINS:
        d = HL_CANDLES / coin
        if not d.exists():
            continue
        months = sorted(p.stem for p in d.glob("*.json"))
        if months:
            out[coin] = months
    return out


def hl_funding_months() -> dict[str, list[str]]:
    """Months covered by hyperliquid_funding/<COIN>.json based on first/last row time.

    Reads only the first and last row of each file to infer the covered month
    range; no full file scan, no network.
    """
    out: dict[str, list[str]] = {}
    if not HL_FUNDING.exists():
        return out
    import datetime as _dt
    for coin in HL_COINS:
        p = HL_FUNDING / f"{coin}.json"
        if not p.exists():
            continue
        try:
            data = json.loads(p.read_text())
        except Exception:
            continue
        if not isinstance(data, list) or len(data) < 2:
            continue
        first = data[0]
        last = data[-1]
        t_first = first.get("t") or first.get("time")
        t_last = last.get("t") or last.get("time")
        if t_first is None or t_last is None:
            continue
        ms_first = int(t_first) // 1000
        ms_last = int(t_last) // 1000
        from datetime import datetime, timezone
        dt_first = datetime.fromtimestamp(ms_first, tz=timezone.utc)
        dt_last = datetime.fromtimestamp(ms_last, tz=timezone.utc)
        months: list[str] = []
        y, m = dt_first.year, dt_first.month
        while (y, m) <= (dt_last.year, dt_last.month):
            months.append(f"{y:04d}-{m:02d}")
            m += 1
            if m > 12:
                m = 1
                y += 1
        out[coin] = months
    return out


def ironflow_event_months() -> list[str]:
    """Months present in ironflow_events/*.parquet."""
    if not IRONFLOW_EVENTS.exists():
        return []
    return sorted(p.stem for p in IRONFLOW_EVENTS.glob("*.parquet"))


def hl_extended_frontier() -> dict:
    """Untouched, feasible regions in the extended Hyperliquid data stores.

    Checks hyperliquid_candles/ (1h candles per coin), hyperliquid_funding/
    (funding rates per coin), and ironflow_events/ (observed liquidation events)
    -- three data stores NOT scanned by bulk_frontier(). A month is usable when
    all three data types are present for >=5 coins and the month is outside every
    tested Hyperliquid window. Returns contiguous runs and feasibility flags.
    """
    candle_months = hl_candle_months()
    funding_months = hl_funding_months()
    event_months = ironflow_event_months()
    event_set = set(event_months)

    if not candle_months or not funding_months or not event_set:
        return {"candle_coins": len(candle_months),
                "funding_coins": len(funding_months),
                "event_months": len(event_months),
                "runs": [], "any_feasible": False,
                "any_forward_feasible": False,
                "min_design_days": MIN_DESIGN_DAYS,
                "min_forward_design_days": MIN_FORWARD_DESIGN_DAYS}

    # Coins with both candles and funding for a given month.
    coin_months: dict[str, set[str]] = {}
    for coin in HL_COINS:
        cm = set(candle_months.get(coin, []))
        fm = set(funding_months.get(coin, []))
        common = cm & fm
        if common:
            coin_months[coin] = common

    # A month is usable when >=5 coins have both candles+funding AND events exist.
    usable_months: set[str] = set()
    all_cf_months: set[str] = set()
    for cm_set in coin_months.values():
        all_cf_months |= cm_set
    for m in all_cf_months:
        n_coins = sum(1 for cm_set in coin_months.values() if m in cm_set)
        if n_coins >= 5 and m in event_set:
            usable_months.add(m)

    if not usable_months:
        return {"candle_coins": len(candle_months),
                "funding_coins": len(funding_months),
                "event_months": len(event_months),
                "usable_months": [],
                "runs": [], "any_feasible": False,
                "any_forward_feasible": False,
                "min_design_days": MIN_DESIGN_DAYS,
                "min_forward_design_days": MIN_FORWARD_DESIGN_DAYS}

    import datetime as _dt

    def _tested(day: _dt.date) -> bool:
        for a, b, _lbl in BULK_TESTED_WINDOWS:
            da = _dt.date.fromisoformat(a)
            db = _dt.date.fromisoformat(b)
            if da <= day <= db:
                return True
        return False

    covered: set[_dt.date] = set()
    for m in sorted(usable_months):
        y, mo = int(m[:4]), int(m[5:7])
        for d in range(1, _month_days(m) + 1):
            covered.add(_dt.date(y, mo, d))

    usable_days = sorted(d for d in covered if not _tested(d))

    runs: list[list[_dt.date]] = []
    cur: list[_dt.date] = []
    for d in usable_days:
        if cur and (d - cur[-1]).days != 1:
            runs.append(cur)
            cur = []
        cur.append(d)
    if cur:
        runs.append(cur)

    out = []
    for run in runs:
        days = len(run)
        out.append({"start": run[0].isoformat(),
                    "end": run[-1].isoformat(),
                    "span_days": days,
                    "feasible": days >= MIN_DESIGN_DAYS,
                    "feasible_forward": days >= MIN_FORWARD_DESIGN_DAYS})
    return {"candle_coins": len(candle_months),
            "funding_coins": len(funding_months),
            "event_months": len(event_months),
            "usable_months": sorted(usable_months),
            "runs": out,
            "any_feasible": any(r["feasible"] for r in out),
            "any_forward_feasible": any(r["feasible_forward"] for r in out),
            "min_design_days": MIN_DESIGN_DAYS,
            "min_forward_design_days": MIN_FORWARD_DESIGN_DAYS}


# FCLR-LIQ-CONTAGION-001: the cross-coin liquidation-contagion campaign operates
# on the 1.74M observed-liquidation event panel, a DIFFERENT data domain from the
# 3-block kline frontier above (Binance 5-symbol + Hyperliquid bulk). Reporting
# only the exhausted klines would falsely tell the next session that no heavy work
# remains (the exact failure mode this script exists to prevent). This surfaces the
# rank-0 contagion campaign as active heavy work while it is unexecuted.
CONTAGION_CAMPAIGN_PREFIX = "FCLR-LIQ-CONTAGION-"
CONTAGION_PANEL = RS / "fclr_liq_combined_panel_20261115T181405Z.parquet"


def contagion_campaign_status(rs: Path | None = None,
                              panel: Path | None = None) -> dict:
    """Report the active cross-coin liquidation-contagion campaign.

    Reads the experiment_frontier.json entry for this campaign and the frozen
    liquidation panel. Returns ``active_heavy_work=True`` only when the campaign
    entry is ACTIVE/READY_EXECUTE and no post-start session has yet emitted the
    contagion evaluation artifact. This keeps the status tool honest: the
    3-block kline exhaustion does NOT cover the event-panel domain, so a future
    session must not close the campaign on kline exhaustion.
    """
    rs = rs or RS
    panel = panel or CONTAGION_PANEL
    entry = _campaign_entry(CONTAGION_CAMPAIGN_PREFIX, rs)
    campaign_id = (entry or {}).get("task")
    status = (entry or {}).get("status")
    program_status = (entry or {}).get("program_status")
    panel_present = panel.is_file()
    # FCLR-LIQ-CONTAGION-001 non-avoidance: only a session created AFTER the
    # campaign start (the UTC embedded in the rank-0 task id) counts as having
    # executed the campaign. The grandfathered pre-start session
    # (session_20261121T193000Z) must NOT clear the campaign, otherwise this
    # tool reports active_heavy_work=False while check_handoff_heavywork_gate.py
    # still requires a fresh post-start session -- the exact contradiction that
    # lets a future session believe no heavy work remains.
    campaign_start = None
    m = re.search(r"(\d{8}T\d{6}Z)$", str(campaign_id or ""))
    if m:
        campaign_start = m.group(1)
    if campaign_start:
        executed = any(
            d.name.removeprefix("session_") > campaign_start
            and any(d.glob("fclr_liq_contagion01_eval_*.json"))
            for d in rs.glob("session_*")
            if d.is_dir()
        )
    else:
        executed = any(rs.glob("session_*/fclr_liq_contagion01_eval_*.json"))
    active = bool(
        campaign_id
        and str(campaign_id).startswith(CONTAGION_CAMPAIGN_PREFIX)
        and program_status == "ACTIVE"
        and status in ("READY_EXECUTE", "ACTIVE")
        and not executed
    )
    return {
        "campaign_id": campaign_id,
        "status": status,
        "program_status": program_status,
        "panel": panel.name,
        "panel_present": panel_present,
        "executed": executed,
        "active_heavy_work": active,
    }


# FCLR-VOL-OI-01: the broad-panel open-interest + observed-liquidation funding-
# conditioned volatility campaign. It is a DIFFERENT estimand from every closed
# 3-block kline cell above (which conditioned only on funding + price): it adds
# open_interest + observed-liquidation intensity features to the funding+price
# HAR baseline and scores next-24h realized-variance QLIKE on the reusable
# 2025-05..2026-04 DEVELOPMENT panel (RESEARCH_PROMPT.md §14: the development
# panel is reusable; only the 2026-05..2026-10 holdout is sealed/exhausted).
# Reporting only the exhausted 3-block kline frontier would falsely tell the next
# session that no heavy work remains -- the exact failure mode this script exists
# to prevent. This surfaces the rank-0 VOL-OI campaign as active heavy work while
# it is unexecuted, so a future session can never avoid it.
VOL_OI_CAMPAIGN_PREFIX = "FCLR-VOL-OI-"


def vol_oi_campaign_status(rs: Path | None = None) -> dict:
    """Report the active broad-panel OI+observed-liquidation campaign.

    Reads the rank-0 experiment_frontier.json entry and the session tree.
    Returns ``active_heavy_work=True`` only when rank-0 is the VOL-OI campaign,
    its program is ACTIVE/READY_EXECUTE, and no post-start session has yet
    emitted the VOL-OI evaluation artifact. This keeps the status tool honest:
    the 3-block kline exhaustion does NOT cover the reusable development panel
    under a new OI+liq estimand, so a future session must not close the program
    on kline exhaustion.
    """
    rs = rs or RS
    frontier = read_json(rs / "experiment_frontier.json")
    rank0 = None
    if isinstance(frontier, list):
        rank0 = next((e for e in frontier if e.get("rank") == 0), None)
    campaign_id = (rank0 or {}).get("task")
    status = (rank0 or {}).get("status")
    program_status = (rank0 or {}).get("program_status")
    executed = any(rs.glob("session_*/fclr_voloi01_eval_*.json"))
    active = bool(
        campaign_id
        and str(campaign_id).startswith(VOL_OI_CAMPAIGN_PREFIX)
        and program_status == "ACTIVE"
        and status in ("READY_EXECUTE", "ACTIVE")
        and not executed
    )
    return {
        "campaign_id": campaign_id,
        "status": status,
        "program_status": program_status,
        "executed": executed,
        "active_heavy_work": active,
    }


# FCLR-JOINT-STRESS-REGIME-01: the repository name has TWO halves --
# "funding-conditioned volatility" and "liquidation risk" -- but every prior
# confirmatory campaign tested only ONE half at a time. The JOINT funding-
# conditioned volatility AND liquidation stress-regime transition is the current
# rank-0 focus. Reporting only the exhausted single-half frontiers would falsely
# tell the next session that no heavy work remains -- the exact failure mode this
# script exists to prevent. This surfaces the rank-0 joint-stress campaign as
# active heavy work while it is unexecuted, so a future session can never avoid
# it. ``active_heavy_work`` is True only when rank-0 is the joint-stress campaign,
# its program is ACTIVE/READY_EXECUTE, and no post-start session has yet emitted
# the joint-stress evaluation artifact.
JOINT_STRESS_CAMPAIGN_PREFIX = "FCLR-JOINT-STRESS-REGIME-"


def joint_stress_campaign_status(rs: Path | None = None) -> dict:
    """Report the active joint vol AND liquidation stress-regime campaign.

    Reads the experiment_frontier.json entry for this campaign and the session tree.
    Returns ``active_heavy_work=True`` only when the campaign entry is
    ACTIVE/READY_EXECUTE and no post-start session has yet emitted the
    joint-stress evaluation artifact. This keeps the status tool honest: the
    single-half frontier exhaustion does NOT cover the joint estimand, so a
    future session must not close the program on single-half exhaustion.
    """
    rs = rs or RS
    entry = _campaign_entry(JOINT_STRESS_CAMPAIGN_PREFIX, rs)
    campaign_id = (entry or {}).get("task")
    status = (entry or {}).get("status")
    program_status = (entry or {}).get("program_status")
    campaign_start = None
    m = re.search(r"(\d{8}T\d{6}Z)$", str(campaign_id or ""))
    if m:
        campaign_start = m.group(1)
    if campaign_start:
        executed = any(
            d.name.removeprefix("session_") > campaign_start
            and any(d.glob("fclr_jointstress01_eval_*.json"))
            for d in rs.glob("session_*")
            if d.is_dir()
        )
    else:
        executed = any(rs.glob("session_*/fclr_jointtail01_eval_*.json"))
    active = bool(
        campaign_id
        and str(campaign_id).startswith(JOINT_TAIL_DEP_CAMPAIGN_PREFIX)
        and program_status == "ACTIVE"
        and status in ("READY_EXECUTE", "ACTIVE")
        and not executed
    )
    return {
        "campaign_id": campaign_id,
        "status": status,
        "program_status": program_status,
        "executed": executed,
        "active_heavy_work": active,
    }


JOINT_TAIL_DEP_CAMPAIGN_PREFIX = "FCLR-JOINT-TAIL-DEPENDENCE-"


def joint_tail_dep_campaign_status(rs: Path | None = None) -> dict:
    """Report the active joint upper-tail dependence campaign.

    ``active_heavy_work`` is True only when the tail-dependence campaign entry
    is ACTIVE/READY_EXECUTE and no post-start session has emitted the
    tail-dependence evaluation artifact.
    """
    rs = rs or RS
    entry = _campaign_entry(JOINT_TAIL_DEP_CAMPAIGN_PREFIX, rs)
    campaign_id = (entry or {}).get("task")
    status = (entry or {}).get("status")
    program_status = (entry or {}).get("program_status")
    campaign_start = None
    m = re.search(r"(\d{8}T\d{6}Z)$", str(campaign_id or ""))
    if m:
        campaign_start = m.group(1)
    if campaign_start:
        executed = any(
            d.name.removeprefix("session_") > campaign_start
            and any(d.glob("fclr_jointtail01_eval_*.json"))
            for d in rs.glob("session_*")
            if d.is_dir()
        )
    else:
        executed = any(rs.glob("session_*/fclr_jointtail01_eval_*.json"))
    active = bool(
        campaign_id
        and str(campaign_id).startswith(JOINT_TAIL_DEP_CAMPAIGN_PREFIX)
        and program_status == "ACTIVE"
        and status in ("READY_EXECUTE", "ACTIVE")
        and not executed
    )
    return {
        "campaign_id": campaign_id,
        "status": status,
        "program_status": program_status,
        "executed": executed,
        "active_heavy_work": active,
    }


SIGNAL_EXISTENCE_CAMPAIGN_PREFIX = "FCLR-SIGNAL-EXISTENCE-"


def signal_existence_campaign_status(rs: Path | None = None) -> dict:
    """Report the active signal-existence / oracle-upper-bound campaign.

    ``active_heavy_work`` is True only when rank-0 is the signal-existence
    campaign, its program is ACTIVE/READY_EXECUTE, and no post-start session
    has emitted the signal-existence evaluation artifact.
    """
    rs = rs or RS
    frontier = read_json(rs / "experiment_frontier.json")
    rank0 = None
    if isinstance(frontier, list):
        rank0 = next((e for e in frontier if e.get("rank") == 0), None)
    campaign_id = (rank0 or {}).get("task")
    status = (rank0 or {}).get("status")
    program_status = (rank0 or {}).get("program_status")
    campaign_start = None
    campaign_number = None
    m = re.search(r"FCLR-SIGNAL-EXISTENCE-(\d+)-(\d{8}T\d{6}Z)$", str(campaign_id or ""))
    if m:
        campaign_number = m.group(1)
        campaign_start = m.group(2)
    if campaign_start:
        artifact_prefix = f"fclr_signalexist{int(campaign_number):02d}_eval_"
        executed = any(
            d.name.removeprefix("session_") > campaign_start
            and any(d.glob(f"{artifact_prefix}*.json"))
            for d in rs.glob("session_*")
            if d.is_dir()
        )
    else:
        executed = any(rs.glob("session_*/fclr_signalexist*_eval_*.json"))
    active = bool(
        campaign_id
        and str(campaign_id).startswith(SIGNAL_EXISTENCE_CAMPAIGN_PREFIX)
        and program_status == "ACTIVE"
        and status in ("READY_EXECUTE", "ACTIVE")
        and not executed
    )
    return {
        "campaign_id": campaign_id,
        "status": status,
        "program_status": program_status,
        "executed": executed,
        "active_heavy_work": active,
    }


GAP_TRACKA_03_CAMPAIGN_PREFIX = "FCLR-GAP-TRACKA-03-"


def gap_tracka_03_campaign_status(rs: Path | None = None) -> dict:
    """Report the active FCLR-GAP-TRACKA-03 liquidation-hazard campaign.

    ``active_heavy_work`` is True only when rank-0 is the GAP-TRACKA-03
    campaign, its program is ACTIVE/READY_EXECUTE, and no post-start session
    has emitted the discrete-time hazard evaluation artifact.
    """
    rs = rs or RS
    frontier = read_json(rs / "experiment_frontier.json")
    rank0 = None
    if isinstance(frontier, list):
        rank0 = next((e for e in frontier if e.get("rank") == 0), None)
    campaign_id = (rank0 or {}).get("task")
    status = (rank0 or {}).get("status")
    program_status = (rank0 or {}).get("program_status")
    campaign_start = None
    m = re.search(r"FCLR-GAP-TRACKA-03-(\d{8}T\d{6}Z)$", str(campaign_id or ""))
    if m:
        campaign_start = m.group(1)
    if campaign_start:
        executed = any(
            d.name.removeprefix("session_") > campaign_start
            and any(d.glob("fclr_gapt03_eval_*.json"))
            for d in rs.glob("session_*")
            if d.is_dir()
        )
    else:
        executed = any(rs.glob("session_*/fclr_gapt03_eval_*.json"))
    active = bool(
        campaign_id
        and str(campaign_id).startswith(GAP_TRACKA_03_CAMPAIGN_PREFIX)
        and program_status == "ACTIVE"
        and status in ("READY_EXECUTE", "ACTIVE")
        and not executed
    )
    return {
        "campaign_id": campaign_id,
        "status": status,
        "program_status": program_status,
        "executed": executed,
        "active_heavy_work": active,
    }


VOL_BACKFILL_CAMPAIGN_PREFIX = "FCLR-VOL-BACKFILL-"


def vol_backfill_campaign_status(rs: Path | None = None) -> dict:
    """Report the active FCLR-VOL-BACKFILL-01 campaign.

    The disjoint-block volatility frontier is blocked only by a local
    backfill gap (33 named missing cache cells verified present upstream on
    Binance Vision), not by source absence. Before this helper existed the
    tool reported only "no feasible 3-block design in ANY domain" and the
    stale rank-0 frontier entry said no campaign remained -- telling every
    session to stop while the heavy-work gate required the backfill +
    disjoint-block evaluation. ``active_heavy_work`` is True only when
    rank-0 is the VOL-BACKFILL campaign, its program is ACTIVE/READY_EXECUTE,
    and no post-start session has emitted the evaluation artifact.
    """
    rs = rs or RS
    frontier = read_json(rs / "experiment_frontier.json")
    rank0 = None
    if isinstance(frontier, list):
        # Rank-0 is now the VOL-FWD successor; find the (terminal) VOL-BACKFILL
        # entry by task prefix so this legacy key stays truthful.
        rank0 = next(
            (e for e in frontier
             if str(e.get("task") or "").startswith(VOL_BACKFILL_CAMPAIGN_PREFIX)),
            next((e for e in frontier if e.get("rank") == 0), None),
        )
    campaign_id = (rank0 or {}).get("task")
    status = (rank0 or {}).get("status")
    program_status = (rank0 or {}).get("program_status")
    campaign_start = None
    m = re.search(r"FCLR-VOL-BACKFILL-01-(\d{8}T\d{6}Z)$", str(campaign_id or ""))
    if m:
        campaign_start = m.group(1)
    if campaign_start:
        executed = any(
            d.name.removeprefix("session_") > campaign_start
            and any(d.glob("fclr_volbackfill01_eval_*.json"))
            for d in rs.glob("session_*")
            if d.is_dir()
        )
    else:
        executed = any(rs.glob("session_*/fclr_volbackfill01_eval_*.json"))
    active = bool(
        campaign_id
        and str(campaign_id).startswith(VOL_BACKFILL_CAMPAIGN_PREFIX)
        and program_status == "ACTIVE"
        and status in ("READY_EXECUTE", "ACTIVE")
        and not executed
    )
    return {
        "campaign_id": campaign_id,
        "status": status,
        "program_status": program_status,
        "executed": executed,
        "active_heavy_work": active,
    }


VOL_FWD_CAMPAIGN_PREFIX = "FCLR-VOL-FWD-"


_VOL_FWD_BASELINE_PREP_ADVANCE = 91


def _vol_fwd_genuine_new_deliverable(rs: Path, campaign_start: str | None) -> bool:
    """True only when a post-start session landed a new PREP advance check.

    A pre-start or grandfathered PREP baseline may carry
    fclr_volfwd_eval_*.json without landing the next driver-kind check; that is
    the documented baseline blind spot and must not clear the campaign. Require
    a true prep_advanceN check with N > 91 in the session's execute-driver check
    JSON, matching the heavywork gate's PREP_ZERO_DOWNLOAD_NO_NEW_DELIVERABLE
    rule for a zero-download PREP session.
    """
    for d in rs.glob("session_*"):
        if not d.is_dir():
            continue
        sid = d.name.removeprefix("session_")
        if campaign_start and sid <= campaign_start:
            continue
        for jc in d.glob("fclr_volfwd_execute_driver_check_*.json"):
            try:
                data = json.loads(jc.read_text(encoding="utf-8"))
            except Exception:
                continue
            checks = data.get("checks")
            if not isinstance(checks, dict):
                continue
            for name, value in checks.items():
                if not (isinstance(name, str) and name.startswith("prep_advance")):
                    continue
                suffix = name[len("prep_advance"):].split("_", 1)[0]
                if not suffix.isdigit():
                    continue
                if int(suffix) > _VOL_FWD_BASELINE_PREP_ADVANCE and value is True:
                    return True
    return False


def vol_fwd_campaign_status(rs: Path | None = None) -> dict:
    """Report the active FCLR-VOL-FWD forward-accrual campaign.

    Sequential forward looks (RESEARCH_PROMPT section 17) replace the retired
    disjoint-block campaign: each look consumes one never-scored calendar
    month under alpha_k = 0.05/(k*(k+1)). ``executed`` is True only when a
    post-start session landed a genuine new prep_advanceN driver-kind check
    (N > 91); a bare fclr_volfwd_eval_*.json on the grandfathered PREP baseline
    is not execution. ``active_heavy_work`` is True only while the rank-0
    frontier entry is an unexecuted VOL-FWD look, so a handoff-only refresh
    cannot claim the look is done.
    """
    rs = rs or RS
    frontier = read_json(rs / "experiment_frontier.json")
    entry = None
    if isinstance(frontier, list):
        entry = next(
            (e for e in frontier
             if str(e.get("task") or "").startswith(VOL_FWD_CAMPAIGN_PREFIX)),
            None,
        )
    campaign_id = (entry or {}).get("task")
    status = (entry or {}).get("status")
    program_status = (entry or {}).get("program_status")
    campaign_start = None
    m = re.search(r"FCLR-VOL-FWD-\d+-(\d{8}T\d{6}Z)$", str(campaign_id or ""))
    if m:
        campaign_start = m.group(1)
    if campaign_start:
        executed = _vol_fwd_genuine_new_deliverable(rs, campaign_start)
        prep_prereg_present = any(
            d.name.removeprefix("session_") > campaign_start
            and any(d.glob("fclr_volfwd_prereg_*.json"))
            for d in rs.glob("session_*")
            if d.is_dir()
        )
    else:
        executed = _vol_fwd_genuine_new_deliverable(rs, None)
        prep_prereg_present = any(rs.glob("session_*/fclr_volfwd_prereg_*.json"))
    active = bool(
        campaign_id
        and str(campaign_id).startswith(VOL_FWD_CAMPAIGN_PREFIX)
        and program_status == "ACTIVE"
        and status in ("READY_EXECUTE", "ACTIVE", "PREP_ACTIVE")
        and not executed
    )
    if executed:
        phase = "EXECUTED"
    elif prep_prereg_present:
        phase = "PREP_COMPLETE_EXECUTE_PENDING"
    else:
        phase = "EXECUTE_PENDING"
    return {
        "campaign_id": campaign_id,
        "status": status,
        "program_status": program_status,
        "executed": executed,
        "active_heavy_work": active,
        "phase": phase,
        "prep_prereg_present": prep_prereg_present,
        "last_verdict": (entry or {}).get("last_verdict"),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    pr = prereg_status()
    actionable = [r for r in pr["preregs"] if r["actionable_now"]]
    windows = ready_windows()
    ready = [w for w in windows if w["funding_available"] and not w["inside_tested_window"]]
    partial = [w for w in windows if not w["funding_available"] and not w["inside_tested_window"]]
    feasibility = design_feasible_months(windows)
    disjoint = disjoint_block_frontier(windows)
    markfund = markfund_frontier()
    bulk = bulk_frontier()
    hl_extended = hl_extended_frontier()
    vol_oi = vol_oi_campaign_status()
    contagion = contagion_campaign_status()
    joint = joint_stress_campaign_status()
    joint_tail = joint_tail_dep_campaign_status()
    signal = signal_existence_campaign_status()
    gap_tracka_03 = gap_tracka_03_campaign_status()
    vol_backfill = vol_backfill_campaign_status()
    vol_fwd = vol_fwd_campaign_status()

    if args.json:
        print(json.dumps({"actionable_preregs": actionable,
                          "ready_funding_backed_months": ready,
                          "no_funding_months": partial,
                          "design_feasibility": feasibility,
                          "disjoint_block_frontier": disjoint,
                          "markfund_frontier": markfund,
                          "hyperliquid_bulk_frontier": bulk,
                          "hyperliquid_extended_frontier": hl_extended,
                          "vol_oi_campaign_status": vol_oi,
                          "contagion_campaign_status": contagion,
                          "joint_stress_campaign_status": joint,
                          "joint_tail_dep_campaign_status": joint_tail,
                          "signal_existence_campaign_status": signal,
                          "gap_tracka_03_campaign_status": gap_tracka_03,
                          "vol_backfill_campaign_status": vol_backfill,
                          "vol_fwd_campaign_status": vol_fwd}, indent=1))
        return

    print("== FROZEN PRE-RESULTS PREREGS WITHOUT AN EVALUATION ARTIFACT ==")
    if actionable:
        for r in actionable:
            print(f"  ACTIONABLE  {r['experiment_id']}  ({r['prereg']})")
        print("\n  -> Freeze/execute these BEFORE declaring the campaign closed.")
    else:
        print("  none (every frozen prereg has an evaluation artifact)")

    print("\n== COMPLETE CACHED MONTHS (5 symbols) ==")
    for w in windows:
        flag = "TESTED" if w["inside_tested_window"] else ("READY" if w["funding_available"] else "NO-FUNDING")
        print(f"  {w['month']}  {flag:10s} mark={w['mark_csv']:4d} prem={w['premium_csv']:4d} "
              f"idx={w['index_csv']:4d} funding={w['funding_available']}")

    print("\n== READY, DISJOINT, FUNDING-BACKED MONTHS ==")
    if ready:
        for w in ready:
            print(f"  {w['month']}")
    else:
        print("  none")

    print("\n== CONTIGUOUS RUN FEASIBILITY FOR A 3-BLOCK PRE-REGISTERED DESIGN ==")
    runs = feasibility["runs"]
    if not runs:
        print("  no ready disjoint funding-backed months -> cache frontier exhausted")
    else:
        for r in runs:
            tag = "FEASIBLE" if r["feasible"] else "TOO SHORT"
            print(f"  {r['months'][0]}..{r['months'][-1]}  span={r['span_days']}d  "
                  f"(need >= {feasibility['min_design_days']}d)  {tag}")
        if feasibility["any_feasible"]:
            print("\n  -> A full 3-block pre-registered design fits a FEASIBLE run above.")
        else:
            print("\n  -> No contiguous run spans enough days; a 3-block design would "
                  "need an empty/overlapping train. The Binance 5-symbol contiguous "
                  "design is exhausted; see the disjoint-block frontier below.")

    print("\n== DISJOINT 30-DAY BLOCK FRONTIER (independent, never-tested test months) ==")
    if not disjoint["blocks"]:
        print("  no ready disjoint funding-backed months -> no block candidates")
    else:
        for b in disjoint["blocks"]:
            tag = "FEASIBLE" if b["feasible"] else "INFEASIBLE"
            print(f"  {b['month']}  {tag:10s} train={b['train_start'][:10]}.."
                  f"{b['train_end'][:10]} test={b['test_start'][:10]}..{b['test_end'][:10]} "
                  f"test_days={b['test_days']}  {b['reason']}")
        if disjoint["campaign_feasible"]:
            print(f"\n  -> {disjoint['n_feasible']} disjoint 30-day test blocks fit "
                  f"(need >= {disjoint['min_blocks']}); executable heavy work REMAINS.")
        elif disjoint["any_feasible"]:
            print(f"\n  -> Only {disjoint['n_feasible']} feasible disjoint block(s); "
                  f"the campaign needs >= {disjoint['min_blocks']}.")
        else:
            print("\n  -> No disjoint 30-day block is feasible.")

    print("\n== MARK+FUNDING-ONLY BLOCK FRONTIER (B0/B1/C1; no premium/index C2 terms) ==")
    mf = markfund
    print(f"  individually feasible test months: {mf['n_individually_feasible']} "
          f"{mf['individually_feasible_months']}")
    print(f"  mutually non-overlapping selection: {mf['max_mutually_non_overlapping']} "
          f"{mf['non_overlapping_selection']} (need >= {mf['min_blocks_required']})")
    print(f"  overlapping pairs: {mf['n_overlapping_pairs']}")
    for run in mf["contiguous_runs_untested_complete_mf_months"]:
        tag = "FEASIBLE" if run["feasible_ge_min_design_days"] else "TOO SHORT"
        print(f"  {run['months'][0]}..{run['months'][-1]}  span={run['span_days']}d  "
              f"(need >= {mf['min_design_days']}d)  {tag}")
    if mf["campaign_feasible_non_overlapping"]:
        print("\n  -> A >=3-block mutually non-overlapping mark+funding-only design fits; "
              "executable heavy work REMAINS.")
    else:
        print("\n  -> Mark+funding-only blocks are individually feasible but fewer than "
              f"{mf['min_blocks_required']} are mutually non-overlapping; a >=3-block "
              "confirmatory design cannot be frozen from local cached data (BLOCKED_ON_DESIGN).")

    print("\n== HYPERLIQUID BULK FRONTIER (ironflow: candles + funding + OI + observed liq) ==")
    if not any(bulk["present"].values()):
        print("  bulk cache absent -> this domain contributes no frontier")
    else:
        for ds in BULK_DATASETS:
            print(f"  {ds:14s} months={len(bulk['present'].get(ds, []))}")
        runs = bulk["runs"]
        if not runs:
            print("  no untouched contiguous region -> Hyperliquid bulk frontier exhausted")
        else:
            for r in runs:
                if r["feasible"]:
                    tag = "FEASIBLE"
                elif r["feasible_forward"]:
                    tag = "FEASIBLE (forward-reduced: 60/7/3x10)"
                else:
                    tag = "TOO SHORT"
                print(f"  {r['start']}..{r['end']}  span={r['span_days']}d  "
                      f"(need >= {bulk['min_design_days']}d)  {tag}")
            if bulk["any_feasible"]:
                print("\n  -> An untouched Hyperliquid region fits a FEASIBLE 3-block design. "
                      "This is executable heavy work; do NOT close the campaign on the "
                      "Binance-only exhaustion.")
            elif bulk["any_forward_feasible"]:
                print("\n  -> An untouched Hyperliquid region fits a FEASIBLE forward-reduced "
                      "(60/7/3x10) design. Freeze that prereg and execute; do NOT close the "
                      "campaign on the Binance-only exhaustion.")
            else:
                print("\n  -> No untouched Hyperliquid region is long enough for a 3-block design.")

    print("\n== HYPERLIQUID EXTENDED FRONTIER (candles+funding+observed-liq events, not in bulk scan) ==")
    print(f"  coins_with_candles={hl_extended['candle_coins']} "
          f"coins_with_funding={hl_extended['funding_coins']} "
          f"event_months={hl_extended['event_months']}")
    if hl_extended.get("usable_months"):
        print(f"  usable_months(>=5 coins, outside tested windows): {hl_extended['usable_months']}")
    runs = hl_extended["runs"]
    if not runs:
        print("  no untouched contiguous region -> extended Hyperliquid frontier exhausted")
    else:
        for r in runs:
            if r["feasible"]:
                tag = "FEASIBLE"
            elif r["feasible_forward"]:
                tag = "FEASIBLE (forward-reduced: 60/7/3x10)"
            else:
                tag = "TOO SHORT"
            print(f"  {r['start']}..{r['end']}  span={r['span_days']}d  "
                  f"(need >= {hl_extended['min_design_days']}d)  {tag}")
        if hl_extended["any_feasible"]:
            print("\n  -> An untouched extended Hyperliquid region fits a FEASIBLE 3-block design. "
                  "Executable heavy work REMAINS beyond the ironflow_bulk scan.")
        elif hl_extended["any_forward_feasible"]:
            print("\n  -> An untouched extended Hyperliquid region fits a FEASIBLE forward-reduced "
                  "(60/7/3x10) design. Freeze that prereg and execute.")
        else:
            print("\n  -> No untouched extended Hyperliquid region is long enough for a 3-block design.")

    campaign_feasible = (feasibility["any_feasible"] or bulk["any_feasible"]
                         or bulk["any_forward_feasible"] or disjoint["campaign_feasible"]
                         or markfund["campaign_feasible_non_overlapping"]
                         or hl_extended["any_feasible"] or hl_extended["any_forward_feasible"])
    active_campaigns = []
    if vol_oi.get("active_heavy_work"):
        active_campaigns.append(vol_oi["campaign_id"])
    if contagion.get("active_heavy_work"):
        active_campaigns.append(contagion["campaign_id"])
    if joint.get("active_heavy_work"):
        active_campaigns.append(joint["campaign_id"])
    if joint_tail.get("active_heavy_work"):
        active_campaigns.append(joint_tail["campaign_id"])
    if signal.get("active_heavy_work"):
        active_campaigns.append(signal["campaign_id"])
    if gap_tracka_03.get("active_heavy_work"):
        active_campaigns.append(gap_tracka_03["campaign_id"])
    if vol_backfill.get("active_heavy_work"):
        active_campaigns.append(vol_backfill["campaign_id"])
    if vol_fwd.get("active_heavy_work"):
        active_campaigns.append(vol_fwd["campaign_id"])
    if active_campaigns:
        print("\n  == CAMPAIGN STATUS: executable heavy work REMAINS (rank-0 ACTIVE) ==")
        for cid in active_campaigns:
            print(f"     ACTIVE rank-0 campaign: {cid}")
        print("     The locally cached 3-block frontier above may be exhausted; the")
        print("     rank-0 campaign is a DIFFERENT estimand (or a backfill-unblocked")
        print("     frontier) and MUST be executed before the program is closed.")
        print("     Do NOT declare exhaustion.")
    elif not campaign_feasible:
        print("\n  == CAMPAIGN STATUS: no feasible 3-block design in ANY domain ==")
    else:
        print("\n  == CAMPAIGN STATUS: executable heavy work REMAINS (see FEASIBLE above) ==")

    print("\n== MONTHS WITH COMPLETE KLINES BUT NO FUNDING (baseline-only designs) ==")
    if partial:
        for w in partial:
            print(f"  {w['month']}  (funding starts 2024-04)")
    else:
        print("  none")


if __name__ == "__main__":
    main()
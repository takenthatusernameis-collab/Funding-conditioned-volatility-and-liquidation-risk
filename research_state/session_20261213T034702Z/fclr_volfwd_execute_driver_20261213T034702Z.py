#!/usr/bin/env python3
"""Fail-closed EXECUTE driver utilities for FCLR-VOL-FWD-02 forward look 2.

Bottleneck removed: the EXECUTE session previously had to HAND-WRITE its
prereg JSON (binding ~10 artifact sha256 values), HAND-ORDER five steps
with two traps found the hard way (missing numpy/pandas dies at import;
the recompute's INVALID_EVAL_SHA pin is knowable only AFTER the eval JSON
exists), and HAND-CHECK that the panel was complete + premium-clean over
the COMPLETE panel before freezing. Each hand step is a silent-failure
opportunity mid-run, after outcomes may already be touched.

This driver makes the dangerous orderings machine-enforced:
  * preflight_deps()     -- numpy/pandas/scipy import check with the exact
                            pip remediation, to run BEFORE any staging.
  * frontier_complete()  -- refuses unless panel_and_funding_complete=true
                            (never evaluate a truncated December block).
  * premium_clear()      -- refuses unless 0 flagged over the COMPLETE
                            panel (n_cells_checked == 425 = 5 syms x 85d);
                            a PREP-phase 290-cell clear does NOT qualify.
  * build_prereg()       -- EXECUTE phase refuses (ValueError, no file
                            written by callers using --build-prereg) unless
                            frontier complete AND premium complete-clear;
                            PREP phase allows the expected-incomplete state
                            but still refuses flagged premium cells. Design
                            dict is deep-copied IDENTICAL from the template
                            PREP prereg; only session/bindings/notes change.
  * recompute_pins()     -- computes INVALID_EVAL_SHA256 from the eval JSON
                            file itself and EVAL_PY_SHA256 from the staged
                            eval .py; raises if the eval JSON does not exist
                            yet (the post-eval ordering trap, enforced).
  * funding_readiness()  -- PREP-advance-4: splits the conflated
                            panel_and_funding_complete boolean into
                            daily_panel_complete vs funding_monthly_complete
                            (monthly funding publishes later than daily cells;
                            conflating them risks a false "complete" and hides
                            which input is actually missing at EXECUTE).
  * premium_repair_plan() / apply_premium_repair() / --repair-flagged
                         -- PREP-advance-4: EXECUTE previously only REFUSED
                            on a flagged premium cell, stranding the session
                            to the manual Nov-2026 quarantine procedure. The
                            helper binds sha256 provenance, quarantines the
                            corrupt cell (never deletes it), installs a
                            replacement only if it re-passes the frozen
                            median(|close|)<=0.05 / >=24-row rule over the
                            full CSV, and restores the original on refusal.

Modes:
  --self-test            Temp-dir fixtures proving every refusal + the happy
                         path (design identity vs the real PREP prereg,
                         pin correctness vs hashlib). Writes
                         fclr_volfwd_execute_driver_check_<UTC>.json/.md.
  --preflight <sessdir>  Read-only EXECUTE-readiness verdict for a session
                         dir (deps + frontier + premium); exit 0 iff ready.
  --build-prereg <...>   Freeze a prereg (PREP or EXECUTE phase) from the
                         template PREP prereg, binding the supplied shas.
  --premium-repair-plan <premium_json>
                         Read-only: print the quarantine+re-download plan
                         (sha256 provenance + upstream URL per flagged cell).
  --repair-flagged <premium_json>
                         Apply the plan: quarantine each flagged cell,
                         download its upstream zip from Binance Vision,
                         verify the extracted CSV re-passes the frozen rule,
                         else restore the quarantined original. Writes
                         fclr_volfwd_premium_repair_<UTC>.json/.md here.

Stdlib only in this driver itself. No outcome, target, or December price
data is read in any mode (frontier/premium JSONs are coverage/QC inputs).
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib
import io
import json
import statistics
import sys
import tempfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STAMP = HERE.name.removeprefix("session_")
CAMPAIGN_ID = "FCLR-VOL-FWD-02-20261212T091813Z"
SESSION_ID = HERE.name
EXPECTED_PREMIUM_CELLS = 425  # 5 symbols x 85 panel days (2026-10-15..2027-01-07)
PREMIUM_THRESHOLD = 0.05  # frozen Nov-2026 corrupt-premium rule
PREMIUM_MIN_ROWS = 24
BINANCE_VISION_BASE = "https://data.binance.vision/data/futures/um"


def _latest_prior_prereg() -> Path | None:
    """Latest prior session's prereg (dynamic, since PREP-advance-3).

    Bottleneck removed: PREP-advance-2 hard-coded the PREP-advance-1
    prereg as template, so a verbatim copy-forward binds the EXECUTE
    prereg chain to a stale session and mislabels
    prior_prep_advance_prereg_sha256. Deriving the newest prior
    session_* prereg makes the identical-design template + sha chain
    correct by construction in every future PREP/EXECUTE session.
    """
    cands = []
    rs = REPO / "research_state"
    for d in rs.iterdir() if rs.is_dir() else []:
        if d.is_dir() and d.name.startswith("session_") and d.name != HERE.name:
            cands += sorted(d.glob("fclr_volfwd_prereg_*.json"))
    return max(cands, key=lambda p: (p.parent.name, p.name)) if cands else None


TEMPLATE_PREREG = _latest_prior_prereg()
PIP_REMEDIATION = "pip install -r requirements.txt (numpy/pandas/scipy)"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def preflight_deps() -> dict:
    out: dict = {}
    for mod in ("numpy", "pandas", "scipy"):
        try:
            m = importlib.import_module(mod)
            out[mod] = {"present": True, "version": getattr(m, "__version__", "unknown")}
        except Exception as e:
            out[mod] = {"present": False, "error": f"{type(e).__name__}: {e}"}
    out["all_present"] = all(v["present"] for v in out.values())
    out["remediation_if_missing"] = PIP_REMEDIATION
    return out


def funding_readiness(frontier: dict) -> dict:
    """Split daily-panel readiness from funding-monthly readiness.

    PREP-advance-4: the single panel_and_funding_complete boolean conflated
    two inputs with different publication cadences (daily kline cells land
    the next day; the fundingRate monthly zip lands after month-end). At
    EXECUTE an operator must know WHICH input is missing instead of a false
    conflated "incomplete". Falls back to the combined boolean only when the
    split fields are absent (older frontier JSONs), flagged as derived.
    """
    if "n_incomplete_symbol_days" in frontier:
        daily_complete = int(frontier.get("n_incomplete_symbol_days") or 0) == 0
    elif "daily_panel_complete" in frontier:
        daily_complete = frontier.get("daily_panel_complete") is True
    else:
        daily_complete = frontier.get("panel_and_funding_complete") is True
    funding_missing = list(frontier.get("funding_missing") or [])
    month_map = frontier.get("funding_month_complete") or {}
    funding_complete = (not funding_missing) and all(month_map.values()) \
        if isinstance(month_map, dict) and month_map else (not funding_missing)
    return {
        "daily_panel_complete": daily_complete,
        "funding_monthly_complete": funding_complete,
        "panel_and_funding_complete": bool(daily_complete and funding_complete),
        "n_incomplete_symbol_days": frontier.get("n_incomplete_symbol_days"),
        "funding_missing": funding_missing,
        "funding_month_complete": month_map if isinstance(month_map, dict) else {},
    }


def frontier_verdict(frontier: dict) -> tuple[bool, list[str]]:
    reasons = []
    if frontier.get("campaign_id") != CAMPAIGN_ID:
        reasons.append(f"campaign_id mismatch: {frontier.get('campaign_id')!r}")
    ready = funding_readiness(frontier)
    if not ready["daily_panel_complete"]:
        reasons.append(
            "daily panel incomplete "
            f"(n_incomplete_symbol_days={frontier.get('n_incomplete_symbol_days')})")
    if not ready["funding_monthly_complete"]:
        reasons.append(
            "funding monthly incomplete "
            f"(funding_missing={ready['funding_missing']})")
    if frontier.get("panel_and_funding_complete") is not True and \
            ready["panel_and_funding_complete"]:
        reasons.append("panel_and_funding_complete is not true (split readiness is complete)")
    return (not reasons), reasons


def premium_verdict(premium: dict, *, complete_panel: bool) -> tuple[bool, list[str]]:
    reasons = []
    if premium.get("campaign_id") != CAMPAIGN_ID:
        reasons.append(f"campaign_id mismatch: {premium.get('campaign_id')!r}")
    if premium.get("n_flagged") != 0:
        reasons.append(f"n_flagged={premium.get('n_flagged')} != 0 (quarantine + re-download first)")
    if complete_panel:
        if premium.get("n_cells_checked") != EXPECTED_PREMIUM_CELLS:
            reasons.append(
                f"n_cells_checked={premium.get('n_cells_checked')} != {EXPECTED_PREMIUM_CELLS} "
                "(PREP-phase partial check does not qualify for EXECUTE)")
        if premium.get("all_clear") is not True:
            reasons.append("all_clear is not true")
    return (not reasons), reasons


def verify_premium_csv_bytes(data: bytes) -> dict:
    """Frozen corrupt-premium rule over raw CSV bytes (stdlib only)."""
    try:
        rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"))))
        closes = [float(r["close"]) for r in rows if r.get("close") not in (None, "")]
    except Exception as e:
        return {"rows": 0, "median_abs_close": None, "passes": False,
                "error": f"{type(e).__name__}: {e}"}
    if not closes:
        return {"rows": 0, "median_abs_close": None, "passes": False,
                "error": "empty_or_unparseable"}
    med = float(statistics.median(abs(c) for c in closes))
    return {"rows": len(closes), "median_abs_close": med,
            "passes": med <= PREMIUM_THRESHOLD and len(closes) >= PREMIUM_MIN_ROWS}


def premium_repair_plan(premium: dict) -> list[dict]:
    """Quarantine+re-download plan for every flagged premium cell.

    Each entry binds the on-disk file sha256 (provenance), the deterministic
    quarantine sibling name, and the unchanged upstream Binance Vision URL.
    Raises ValueError on a flagged entry without symbol/date/path so a
    malformed check JSON fails closed instead of silently skipping a cell.
    """
    plan = []
    for entry in premium.get("flagged") or []:
        sym, date, path = entry.get("symbol"), entry.get("date"), entry.get("path")
        if not sym or not date or not path:
            raise ValueError(f"flagged premium entry missing symbol/date/path: {entry!r}")
        p = Path(path)
        if not p.is_file():
            raise ValueError(f"flagged premium cell not on disk: {path}")
        sha_before = sha256_file(p)
        plan.append({
            "symbol": sym, "date": date, "path": str(p),
            "reason": entry.get("reason", entry.get("error", "flagged_by_premium_check")),
            "sha256_before": sha_before,
            "quarantine_path": str(p.with_name(
                f"{p.stem}.quarantined-{sha_before[:12]}{p.suffix}")),
            "upstream_url": (f"{BINANCE_VISION_BASE}/daily/premiumIndexKlines/"
                             f"{sym}/1h/{sym}-1h-{date}.zip"),
            "action": "QUARANTINE_AND_REDOWNLOAD_UPSTREAM",
        })
    return plan


def apply_premium_repair(plan_entry: dict, replacement_csv_bytes: bytes) -> dict:
    """Install a verified replacement over a flagged premium cell.

    Refuses (ValueError, original cell untouched) if: the on-disk cell sha
    drifted from the plan, the replacement still fails the frozen rule, or
    the quarantine target already exists. On success the corrupt original is
    renamed (never deleted) to its quarantine sibling and the replacement
    is written in its place; returns the provenance record.
    """
    dest = Path(plan_entry["path"])
    verdict = verify_premium_csv_bytes(replacement_csv_bytes)
    if not verdict["passes"]:
        raise ValueError(f"replacement still fails frozen premium rule "
                         f"(median={verdict.get('median_abs_close')}, "
                         f"rows={verdict['rows']}): refusing to install")
    if not dest.is_file() or sha256_file(dest) != plan_entry["sha256_before"]:
        raise ValueError("cell sha256 drifted since premium check plan was built: "
                         "rebuild the plan from a fresh premium check")
    quarantine = Path(plan_entry["quarantine_path"])
    if quarantine.exists():
        raise ValueError(f"quarantine target already exists: {quarantine}")
    dest.rename(quarantine)
    dest.write_bytes(replacement_csv_bytes)
    return {
        "symbol": plan_entry["symbol"], "date": plan_entry["date"],
        "path": str(dest), "quarantine_path": str(quarantine),
        "sha256_before": plan_entry["sha256_before"],
        "sha256_after": hashlib.sha256(replacement_csv_bytes).hexdigest(),
        "rows_after": verdict["rows"],
        "median_abs_close_after": verdict["median_abs_close"],
        "upstream_url": plan_entry["upstream_url"],
        "action": "REPAIRED_VERIFIED",
    }


def repair_flagged(premium: dict) -> list[dict]:
    """EXECUTE-day repair: quarantine each flagged cell, re-download upstream.

    Bounded: exactly one download attempt per flagged cell (the backfill
    script owns retries/continuation). A cell whose download or verification
    fails is restored from quarantine untouched and recorded REPAIR_FAILED,
    so the session stays fail-closed with provenance preserved.
    """
    records = []
    for entry in premium_repair_plan(premium):
        dest = Path(entry["path"])
        quarantine = Path(entry["quarantine_path"])
        try:
            req = urllib.request.Request(entry["upstream_url"],
                                         headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                payload = r.read()
            with zipfile.ZipFile(io.BytesIO(payload)) as zf:
                names = [n for n in zf.namelist() if n.endswith(".csv")]
                if not names:
                    raise ValueError("upstream zip contains no CSV")
                csv_bytes = zf.read(names[0])
            records.append(apply_premium_repair(entry, csv_bytes))
        except Exception as e:
            # apply_premium_repair only renames after every check passes, so
            # a failure here leaves the original in place; if a rename did
            # happen without a write (disk error), restore it.
            if not dest.exists() and quarantine.exists():
                quarantine.rename(dest)
            records.append({**entry, "action": "REPAIR_FAILED",
                            "error": f"{type(e).__name__}: {e}"})
    return records


def build_prereg(template: dict, *, session_id: str, frozen_utc: str, phase: str,
                 bindings: dict, notes: str, frontier: dict | None = None,
                 premium: dict | None = None) -> dict:
    """Identical-design prereg; EXECUTE refuses unless complete+clean."""
    if phase not in ("PREP", "EXECUTE"):
        raise ValueError(f"unknown phase {phase!r}")
    if phase == "EXECUTE":
        if frontier is None or premium is None:
            raise ValueError("EXECUTE prereg requires frontier + premium verdicts")
        ok_f, why_f = frontier_verdict(frontier)
        ok_p, why_p = premium_verdict(premium, complete_panel=True)
        if not (ok_f and ok_p):
            raise ValueError("EXECUTE prereg REFUSED (no outcome may be computed): "
                             + "; ".join(why_f + why_p))
    elif premium is not None:
        # PREP allows the expected-incomplete panel but never flagged cells.
        ok_p, why_p = premium_verdict(premium, complete_panel=False)
        if not ok_p:
            raise ValueError("PREP prereg REFUSED: " + "; ".join(why_p))
    out = copy.deepcopy(template)
    out["campaign_id"] = CAMPAIGN_ID
    out["experiment_id"] = CAMPAIGN_ID
    out["session_id"] = session_id
    out["frozen_utc"] = frozen_utc
    out["phase"] = phase
    out["status"] = "FROZEN_PRE_OUTCOMES"
    out["frozen_before_outcomes"] = True
    out["outcome_data_inspected_before_freeze"] = False
    out["notes"] = notes
    b = dict(out.get("bindings", {}))
    b.update(bindings)
    out["bindings"] = b
    if out.get("design") != template.get("design"):
        raise AssertionError("design mutated -- identical-design invariant broken")
    return out


def recompute_pins(eval_json_path: Path, staged_eval_py_path: Path) -> dict:
    """Post-eval pins. Raises (fail-closed) if the eval JSON does not exist."""
    if not eval_json_path.is_file():
        raise FileNotFoundError(
            f"eval JSON {eval_json_path} does not exist yet: stage the recompute "
            "only AFTER the eval has run (INVALID_EVAL_SHA is the eval JSON sha256)")
    if not staged_eval_py_path.is_file():
        raise FileNotFoundError(f"staged eval .py {staged_eval_py_path} not found")
    return {
        "INVALID_EVAL_SHA256": sha256_file(eval_json_path),
        "EVAL_PY_SHA256": sha256_file(staged_eval_py_path),
        "note": "recompute pins INVALID_EVAL_JSON to the eval JSON path itself",
    }


def _load(p: Path) -> dict:
    return json.loads(p.read_text())


def self_test() -> int:
    checks: dict[str, bool] = {}
    template = _load(TEMPLATE_PREREG)
    complete_frontier = {"campaign_id": CAMPAIGN_ID, "panel_and_funding_complete": True,
                         "n_incomplete_symbol_days": 0, "funding_missing": []}
    incomplete_frontier = {**complete_frontier, "panel_and_funding_complete": False,
                           "n_incomplete_symbol_days": 135,
                           "funding_missing": ["BTCUSDT:2026-12"]}
    premium_complete = {"campaign_id": CAMPAIGN_ID, "n_flagged": 0,
                        "n_cells_checked": EXPECTED_PREMIUM_CELLS, "all_clear": True}
    premium_prep_partial = {**premium_complete, "n_cells_checked": 290}
    premium_flagged = {**premium_complete, "n_flagged": 2, "all_clear": False}

    def refused(**kw) -> bool:
        try:
            build_prereg(template, session_id="session_20990101T000000Z",
                         frozen_utc="2099-01-01T00:00:00Z", bindings={}, notes="t", **kw)
        except ValueError:
            return True
        return False

    checks["execute_refuses_incomplete_frontier"] = refused(
        phase="EXECUTE", frontier=incomplete_frontier, premium=premium_complete)
    checks["execute_refuses_partial_premium_290"] = refused(
        phase="EXECUTE", frontier=complete_frontier, premium=premium_prep_partial)
    checks["execute_refuses_flagged_premium"] = refused(
        phase="EXECUTE", frontier=complete_frontier, premium=premium_flagged)
    checks["prep_refuses_flagged_premium"] = refused(
        phase="PREP", premium=premium_flagged)
    checks["prep_allows_expected_incomplete_panel"] = not refused(
        phase="PREP", frontier=incomplete_frontier, premium=premium_prep_partial)
    built = build_prereg(
        template, session_id="session_20990101T000000Z", frozen_utc="2099-01-01T00:00:00Z",
        phase="EXECUTE", bindings={"test_binding_sha256": "a" * 64}, notes="self-test",
        frontier=complete_frontier, premium=premium_complete)
    checks["execute_happy_path_design_identical"] = built["design"] == template["design"]
    checks["execute_happy_path_flags"] = (
        built["frozen_before_outcomes"] is True
        and built["outcome_data_inspected_before_freeze"] is False
        and built["bindings"]["test_binding_sha256"] == "a" * 64)
    deps = preflight_deps()
    checks["template_is_latest_prior_prereg"] = (
        TEMPLATE_PREREG is not None
        and TEMPLATE_PREREG.parent.name != SESSION_ID
        and template.get("campaign_id") == CAMPAIGN_ID
        and TEMPLATE_PREREG.parent.name == max(
            d.name for d in (REPO / "research_state").iterdir()
            if d.is_dir() and d.name.startswith("session_")
            and d.name != SESSION_ID
            and list(d.glob("fclr_volfwd_prereg_*.json"))))
    checks["deps_preflight_reports_honestly"] = (
        set(deps) >= {"numpy", "pandas", "scipy", "all_present"}
        and deps["all_present"] == all(deps[m]["present"] for m in ("numpy", "pandas", "scipy")))
    with tempfile.TemporaryDirectory(prefix="fclr_driver_") as td:
        tdp = Path(td)
        eval_json = tdp / "fclr_volfwd_eval_20990101T000000Z.json"
        eval_py = tdp / "fclr_volfwd_eval_20990101T000000Z.py"
        eval_py.write_text("# staged eval placeholder\n")
        try:
            recompute_pins(eval_json, eval_py)
            checks["recompute_pins_refuse_before_eval"] = False
        except FileNotFoundError:
            checks["recompute_pins_refuse_before_eval"] = True
        eval_json.write_text('{"verdict": "NOT_SUPPORTED"}\n')
        pins = recompute_pins(eval_json, eval_py)
        checks["recompute_pins_match_hashlib"] = (
            pins["INVALID_EVAL_SHA256"] == hashlib.sha256(eval_json.read_bytes()).hexdigest()
            and pins["EVAL_PY_SHA256"] == hashlib.sha256(eval_py.read_bytes()).hexdigest()
            and pins["INVALID_EVAL_SHA256"] != pins["EVAL_PY_SHA256"])
    # PREP-advance-4: funding-monthly vs daily-panel readiness must be
    # distinguishable (monthly publishes later; conflation hid which input
    # was missing). Each state is fixture-tested; EXECUTE still refuses
    # unless BOTH are complete.
    daily_only = {**complete_frontier, "panel_and_funding_complete": False,
                  "n_incomplete_symbol_days": 0,
                  "funding_missing": ["BTCUSDT:2026-12"],
                  "funding_month_complete": {"2026-11": True, "2026-12": False}}
    funding_only = {**complete_frontier, "panel_and_funding_complete": False,
                    "n_incomplete_symbol_days": 135, "funding_missing": [],
                    "funding_month_complete": {"2026-12": True}}
    checks["funding_readiness_daily_complete_funding_missing"] = (
        funding_readiness(daily_only)["daily_panel_complete"] is True
        and funding_readiness(daily_only)["funding_monthly_complete"] is False
        and funding_readiness(daily_only)["panel_and_funding_complete"] is False
        and frontier_verdict(daily_only)[0] is False
        and any("funding monthly incomplete" in r for r in frontier_verdict(daily_only)[1]))
    checks["funding_readiness_funding_complete_daily_missing"] = (
        funding_readiness(funding_only)["funding_monthly_complete"] is True
        and funding_readiness(funding_only)["daily_panel_complete"] is False
        and funding_readiness(funding_only)["panel_and_funding_complete"] is False
        and any("daily panel incomplete" in r for r in frontier_verdict(funding_only)[1]))
    checks["funding_readiness_both_complete_passes"] = (
        funding_readiness(complete_frontier)["panel_and_funding_complete"] is True
        and frontier_verdict(complete_frontier)[0] is True)
    # PREP-advance-4: flagged-premium repair helper (temp fixtures only; no
    # network, no real cache cell touched). Corrupt fixture = price-level
    # closes (Nov-2026 incident shape); clean fixture = small premium rates.
    with tempfile.TemporaryDirectory(prefix="fclr_premrepair_") as td:
        tdp = Path(td)
        hdr = "open_time,open,high,low,close,volume\n"
        corrupt = (hdr + "".join(
            f"{i},60000,60000,60000,60000,1\n" for i in range(24))).encode()
        clean = (hdr + "".join(
            f"{i},0.0001,0.0001,0.0001,0.0002,1\n" for i in range(24))).encode()
        cell = tdp / "BTCUSDT-1h-2026-12-01.csv"
        cell.write_bytes(corrupt)
        prem_fix = {"campaign_id": CAMPAIGN_ID, "n_flagged": 1,
                    "flagged": [{"symbol": "BTCUSDT", "date": "2026-12-01",
                                 "path": str(cell),
                                 "reason": "median_abs_close>0.05"}]}
        plan = premium_repair_plan(prem_fix)
        checks["premium_repair_plan_binds_sha_and_url"] = (
            len(plan) == 1 and plan[0]["sha256_before"] ==
            hashlib.sha256(corrupt).hexdigest()
            and plan[0]["upstream_url"].endswith(
                "premiumIndexKlines/BTCUSDT/1h/BTCUSDT-1h-2026-12-01.zip")
            and premium_repair_plan({"flagged": []}) == [])
        try:
            apply_premium_repair(plan[0], corrupt)
            checks["premium_repair_refuses_still_corrupt_replacement"] = False
        except ValueError:
            checks["premium_repair_refuses_still_corrupt_replacement"] = (
                cell.read_bytes() == corrupt
                and not Path(plan[0]["quarantine_path"]).exists())
        rec = apply_premium_repair(plan[0], clean)
        checks["premium_repair_quarantines_and_replaces_clean"] = (
            rec["action"] == "REPAIRED_VERIFIED"
            and Path(rec["quarantine_path"]).read_bytes() == corrupt
            and cell.read_bytes() == clean
            and verify_premium_csv_bytes(clean)["passes"] is True)
        # sha drift since plan: rebuild plan on a fresh corrupt cell, mutate
        # it, then the apply must refuse and leave the mutated file alone.
        cell.write_bytes(corrupt)
        drift_plan = premium_repair_plan(prem_fix)[0]
        mutated = corrupt + b""
        cell.write_bytes(mutated + b"# drift\n")
        try:
            apply_premium_repair(drift_plan, clean)
            checks["premium_repair_refuses_sha_drift"] = False
        except ValueError:
            checks["premium_repair_refuses_sha_drift"] = (
                cell.read_bytes() == mutated + b"# drift\n")
    out = {
        "campaign_id": CAMPAIGN_ID, "session_id": SESSION_ID,
        "generated_utc": now_utc(), "mode": "SELF_TEST_NO_OUTCOMES",
        "checks": checks, "all_checks_match": all(checks.values()),
        "deps_preflight_now": deps,
        "execute_order": ("pip install -r requirements.txt -> backfill remainder -> "
                          "frontier complete=true (daily AND funding-monthly split-readiness) "
                          "-> premium 0-flagged/425 (if flagged: driver --repair-flagged "
                          "quarantine+re-download, then re-check) -> driver "
                          "build_prereg EXECUTE (refuses otherwise) -> stage eval via "
                          "staging helper -> run eval -> driver recompute_pins (post-eval) "
                          "-> stage+run recompute all_checks_match=true -> audit/trigger"),
        "note": ("Synthetic fixtures + the real template design only; no December "
                 "outcome computed or read, no real prereg written by --self-test."),
    }
    (HERE / f"fclr_volfwd_execute_driver_check_{STAMP}.json").write_text(
        json.dumps(out, indent=1, sort_keys=True))
    md = [f"# EXECUTE Driver Check — {CAMPAIGN_ID} ({SESSION_ID})", "",
          f"- Generated: {out['generated_utc']} | all_checks_match={out['all_checks_match']}",
          f"- Deps preflight now: all_present={deps['all_present']} "
          f"(numpy={deps['numpy']['present']}, pandas={deps['pandas']['present']}, "
          f"scipy={deps['scipy']['present']}); remediation: {PIP_REMEDIATION}", "",
          "## Checks", ""]
    md += [f"- {k}: {v}" for k, v in checks.items()]
    md += ["", f"EXECUTE order: {out['execute_order']}", "",
           "Refusals are the point: an EXECUTE prereg cannot be built on an incomplete "
           "panel, a partial (PREP-phase) premium check, or flagged premium cells, and "
           "recompute pins cannot be staged before the eval JSON exists.", ""]
    (HERE / f"fclr_volfwd_execute_driver_check_{STAMP}.md").write_text("\n".join(md))
    print(json.dumps({"all_checks_match": out["all_checks_match"], "checks": checks,
                      "deps_all_present": deps["all_present"]}, indent=1))
    return 0 if out["all_checks_match"] else 1


def preflight(sessdir: Path) -> int:
    def find(prefix: str) -> Path | None:
        hits = sorted(sessdir.glob(f"{prefix}*.json"))
        return hits[0] if hits else None

    deps = preflight_deps()
    fp, pp = find("fclr_volfwd_frontier_recompute_"), find("fclr_volfwd_premium_check_")
    frontier = _load(fp) if fp else {}
    premium = _load(pp) if pp else {}
    ok_f, why_f = frontier_verdict(frontier) if fp else (False, ["frontier json missing"])
    ok_p, why_p = premium_verdict(premium, complete_panel=True) if pp else (False, ["premium json missing"])
    ready = bool(deps["all_present"] and ok_f and ok_p)
    split = funding_readiness(frontier) if fp else {}
    print(json.dumps({"session_dir": sessdir.name, "deps_all_present": deps["all_present"],
                      "frontier_complete": ok_f, "frontier_reasons": why_f,
                      "daily_panel_complete": split.get("daily_panel_complete"),
                      "funding_monthly_complete": split.get("funding_monthly_complete"),
                      "funding_missing": split.get("funding_missing"),
                      "premium_complete_clear": ok_p, "premium_reasons": why_p,
                      "premium_repair_plan_n": len(premium.get("flagged") or []) if pp else None,
                      "EXECUTE_READY": ready,
                      "remediation": None if ready else PIP_REMEDIATION}, indent=1))
    return 0 if ready else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--preflight", metavar="SESSION_DIR")
    ap.add_argument("--build-prereg", action="store_true",
                    help="freeze prereg in HERE from template + on-disk artifact shas")
    ap.add_argument("--phase", choices=("PREP", "EXECUTE"), default="PREP")
    ap.add_argument("--notes", default="")
    ap.add_argument("--premium-repair-plan", metavar="PREMIUM_JSON",
                    help="read-only quarantine+re-download plan for flagged cells")
    ap.add_argument("--repair-flagged", metavar="PREMIUM_JSON",
                    help="quarantine flagged cells and install verified upstream replacements")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.premium_repair_plan:
        plan = premium_repair_plan(_load(Path(args.premium_repair_plan).resolve()))
        print(json.dumps({"campaign_id": CAMPAIGN_ID, "session_id": SESSION_ID,
                          "n_flagged_plan": len(plan), "plan": plan}, indent=1))
        return 0
    if args.repair_flagged:
        records = repair_flagged(_load(Path(args.repair_flagged).resolve()))
        out = {"campaign_id": CAMPAIGN_ID, "session_id": SESSION_ID,
               "generated_utc": now_utc(), "records": records,
               "all_repaired": bool(records) and all(
                   r["action"] == "REPAIRED_VERIFIED" for r in records),
               "note": ("Quarantined originals are renamed siblings, never deleted. "
                        "Re-run the premium check after repair; EXECUTE still requires "
                        "0 flagged over the complete 425-cell panel before prereg freeze.")}
        jp = HERE / f"fclr_volfwd_premium_repair_{STAMP}.json"
        jp.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
        mp = HERE / f"fclr_volfwd_premium_repair_{STAMP}.md"
        mp.write_text("\n".join(
            [f"# Premium Repair — {CAMPAIGN_ID} ({SESSION_ID})", "",
             f"- Generated: {out['generated_utc']} | all_repaired={out['all_repaired']}", ""]
            + [f"- {r['symbol']} {r['date']}: {r['action']} "
               f"sha256_before={r.get('sha256_before')} "
               f"sha256_after={r.get('sha256_after')} error={r.get('error')}"
               for r in records] + [""]) + "\n")
        print(json.dumps({"all_repaired": out["all_repaired"], "records": records}, indent=1))
        return 0 if out["all_repaired"] else 1
    if args.preflight:
        return preflight(Path(args.preflight).resolve())
    if args.build_prereg:
        template = _load(TEMPLATE_PREREG)

        def sibling(prefix: str, suffix: str) -> Path:
            return HERE / f"{prefix}{STAMP}{suffix}"

        backfill_j = sibling("fclr_volfwd_backfill_manifest_", ".json")
        backfill_m = sibling("fclr_volfwd_backfill_manifest_", ".md")
        frontier_j = sibling("fclr_volfwd_frontier_recompute_", ".json")
        frontier_py = sibling("fclr_volfwd_frontier_recompute_", ".py")
        premium_j = sibling("fclr_volfwd_premium_check_", ".json")
        driver_j = sibling("fclr_volfwd_execute_driver_check_", ".json")
        staging_j = sibling("fclr_volfwd_staging_check_", ".json")
        tb = template.get("bindings", {})
        bindings = {
            "backfill_manifest_json_sha256": sha256_file(backfill_j),
            "backfill_manifest_md_sha256": sha256_file(backfill_m),
            "frontier_recompute_json_sha256": sha256_file(frontier_j),
            "frontier_recompute_py_sha256": sha256_file(frontier_py),
            "premium_check_json_sha256": sha256_file(premium_j),
            "execute_driver_check_json_sha256": sha256_file(driver_j),
            "staging_check_json_sha256": sha256_file(staging_j),
            "prior_session_prereg_sha256": sha256_file(TEMPLATE_PREREG),
            "prior_session_id": template.get("session_id", ""),
            # PREP-advance-4 chain fix: PREP-advance-3 set
            # prior_prep_advance_2 := template sha, so from advance-4 onward
            # that key would have silently re-pointed at advance-3. The
            # template's own bindings record advance-2 correctly; the
            # template (advance-3) sha gets its own advance_3 key.
            "prior_prep_advance_3_prereg_sha256": sha256_file(TEMPLATE_PREREG),
            "prior_prep_advance_2_prereg_sha256": tb.get(
                "prior_prep_advance_2_prereg_sha256",
                tb.get("prior_session_prereg_sha256", "5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0")),
            "prior_prep_advance_prereg_sha256": tb.get(
                "prior_prep_advance_prereg_sha256", sha256_file(TEMPLATE_PREREG)),
            "prior_prep_prereg_sha256": tb.get(
                "prior_prep_prereg_sha256", sha256_file(TEMPLATE_PREREG)),
            "prior_prep_session": tb.get("prior_prep_session",
                                         "session_20261212T110244Z"),
            "prep_coverage_state": ("panel incomplete at PREP freeze by design "
                                    "(EXECUTE session re-verifies complete=true)"
                                    if args.phase == "PREP" else
                                    "panel_and_funding_complete=true verified by driver"),
        }
        prereg = build_prereg(
            template, session_id=SESSION_ID, frozen_utc=now_utc(), phase=args.phase,
            bindings=bindings, notes=args.notes,
            frontier=_load(frontier_j), premium=_load(premium_j))
        out = sibling("fclr_volfwd_prereg_", ".json")
        out.write_text(json.dumps(prereg, indent=1, sort_keys=True) + "\n")
        md = [f"# Prereg — {CAMPAIGN_ID} ({SESSION_ID}, {args.phase})", "",
              f"- Frozen: {prereg['frozen_utc']} | status: {prereg['status']}",
              f"- sha256: {sha256_file(out)}", "",
              "Design identical to template PREP prereg (driver-enforced deep-copy "
              "equality). Bindings:", ""]
        md += [f"- {k}: {v}" for k, v in sorted(bindings.items())]
        md += ["", args.notes, ""]
        sibling("fclr_volfwd_prereg_", ".md").write_text("\n".join(md))
        print(json.dumps({"prereg": out.name, "phase": args.phase,
                          "sha256": sha256_file(out)}, indent=1))
        return 0
    ap.error("one of --self-test/--preflight/--build-prereg/--premium-repair-plan/--repair-flagged required")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

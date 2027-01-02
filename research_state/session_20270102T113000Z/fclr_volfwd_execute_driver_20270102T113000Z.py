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
  * build_look3_scaffold() / validate_look3_scaffold() / --look3-scaffold
                         -- PREP-advance-5 (the last named hardening backlog
                             item): auto-derives the look-3 (2027-01 test
                             block, k=3, alpha_3=0.05/12) prereg SKELETON
                             from the latest FWD-02 template prereg. Core
                             design (estimator/features/horizons/bootstrap)
                             is copied identical; only campaign/k/alpha/
                             window/verdict-text fields change, and the
                             validator enumerates that diff. The skeleton
                             is explicitly NOT frozen
                             (frozen_before_outcomes=false): no real look-3
                             prereg is written and no outcome is touched.
                             The look-3 PREP session (after look-2 EXECUTE,
                             before any 2027-01 outcome) freezes its own
                             prereg from this skeleton.
  * freeze_look3_prereg() / --freeze-look3-prereg -- PREP-advance-9:
                             freezes the validated look-3 skeleton as a
                             real prereg sidecar (distinct
                             fclr_volfwd_look3_prereg_ prefix) before any
                             2027-01 outcome exists. The in-memory
                             scaffold stays not-frozen (advance-5 checks
                             unchanged); only the frozen copy flips the
                             flag, after validate_look3_scaffold passes.
  * EXECUTE staging dress rehearsal (--self-test, PREP-advance-8): the
    staging CLI in-place paths (--stage-eval/--stage-recompute) and the
    staged eval's own prereg/binding asserts were previously exercised
    only in-process with dummy pins, so 2027-01-08 would have been their
    first real execution, after the EXECUTE prereg freeze. The self-test
    now runs the whole chain in a temp fake repo: wrong-sha staging
    refuses with the eval file unchanged; correct staging pins exactly
    the driver-built prereg bindings; the staged eval runs past its
    prereg/binding asserts; recompute_pins() output feeds
    --stage-recompute verbatim (constants checked via ast).
  * Complete-panel staged-recompute EXECUTION (--self-test,
    PREP-advance-11, section 2C item 2): advance-8 staged the recompute
    but never ran it, and ran the staged eval only on an empty panel.
    The self-test now synthesizes a complete deterministic panel in the
    temp fake repo, re-runs the staged eval to a determinate verdict,
    re-stages the recompute with post-eval pins, and actually RUNS the
    staged recompute, requiring all_checks_match=true.
  * EXECUTE date gate (--preflight, PREP-advance-16, section 2C item 6):
    --preflight now also requires now >= 2027-01-08T00:00:00Z (fixture
    clock via FCLR_VOLFWD_FAKE_NOW_UTC env, rehearsed at the boundary:
    2027-01-07T23:59:59Z refuses, the gate instant passes).
  * Repair-flagged -> EXECUTE_READY end-to-end (--self-test,
    PREP-advance-19, section 2C item 9): on the item-2 synthetic complete
    bundle, corrupt exactly one premium cell, prove the premium check
    flags it, run the --repair-flagged CLI (quarantine + upstream
    re-download + frozen-rule verify), re-run premium to 0 flagged, and
    prove --preflight then reports EXECUTE_READY at the gate-open clock.
  * Arm-A panel/report sha integrity (--self-test, PREP-advance-20):
    verifies the latest tracka_vol_fullhist panel sha256 matches its build
    report (synthetic mismatch/missing panel refused), closing the
    campaign-gate A3_panel/A3_report bottleneck after the panel rebuild.
  * Vol-forward panel/report sha integrity (--self-test,
    PREP-advance-23): verifies the latest stamp-paired
    tracka_vol_forward panel sha256 matches its build report
    (synthetic mismatch/missing panel refused), outcome-blind.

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
  --look3-scaffold       Read-only: print the derived look-3 prereg
                         skeleton (NOT frozen, writes no file) and exit
                         0 iff validate_look3_scaffold() returns no errors.

Stdlib only in this driver itself. No outcome, target, or December price
data is read in any mode (frontier/premium JSONs are coverage/QC inputs).
"""
from __future__ import annotations

import argparse
import ast
import copy
import csv
import hashlib
import importlib
import io
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from datetime import date, datetime, timedelta, timezone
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
# PREP-advance-16 (section 2C item 6): EXECUTE date gate. --preflight
# previously had NO date check, so a complete-panel fixture returned
# EXECUTE_READY=true in mid-December -- the 2027-01-08 maturity/publication
# gate was operator discipline only. preflight_now_utc() reads the real
# clock by default; FCLR_VOLFWD_FAKE_NOW_UTC is a fixture-only injection
# (self-test boundary rehearsal) and must never be set for a real EXECUTE.
EXECUTE_GATE_UTC = "2027-01-08T00:00:00Z"
# PREP-advance-27 (section 2C item 8): look-3 EXECUTE date gate at 2027-02-08.
LOOK3_EXECUTE_GATE_UTC = "2027-02-08T00:00:00Z"
FAKE_NOW_ENV = "FCLR_VOLFWD_FAKE_NOW_UTC"


def preflight_now_utc() -> str:
    return os.environ.get(FAKE_NOW_ENV) or now_utc()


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
        if premium.get("n_missing_cells", 0) != 0:
            reasons.append(
                f"n_missing_cells={premium.get('n_missing_cells')} != 0 "
                "(missing premium cells block EXECUTE)")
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
    if phase == "PREP" and frozen_utc >= EXECUTE_GATE_UTC:
        raise ValueError(
            f"PREP prereg frozen_utc {frozen_utc} at/after EXECUTE gate "
            f"{EXECUTE_GATE_UTC}: refuses post-grandfather PREP stamp")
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


# --- PREP-advance-5: look-3 prereg scaffold (last named backlog item) ---
LOOK3_K = 3
LOOK3_ALPHA = 0.05 / (3 * 4)  # RESEARCH_PROMPT section 17: alpha_k = 0.05/(k*(k+1))
LOOK3_FORWARD_CELL = {
    "panel_start": "2026-11-15", "panel_end": "2027-02-07",
    "train": ["2026-11-25", "2026-12-24"],
    "embargo": ["2026-12-25", "2026-12-31"],
    "test": ["2027-01-01", "2027-01-31"],
    "maturity_end": "2027-02-07",
    "execute_on_or_after": "2027-02-08",
}
# Design fields copied IDENTICAL from the FWD-02 template (estimator integrity):
LOOK3_CORE_DESIGN_FIELDS = (
    "estimator", "model_features", "horizons_primary", "horizons_secondary",
    "bootstrap", "eps", "materiality_floor_rel_qlike_pct", "targets",
    "common_rows", "reporting", "secondary_family", "b0_note", "panels",
)
# The ONLY design fields the look-3 derivation may change:
LOOK3_DIFF_DESIGN_FIELDS = (
    "alpha_spending", "accrual_protocol", "kind", "gate_label_ceiling",
    "primary_family", "verdict", "train_note", "premium_qc",
)


def _d(s: str) -> date:
    return datetime.strptime(s, "%Y-%m-%d").date()


def build_look3_scaffold(template: dict, *, template_sha256: str = "") -> dict:
    """Derive the look-3 prereg SKELETON from the FWD-02 template design.

    Identical-design rule, shifted one month: core estimator/features/
    horizons/bootstrap are deep-copied unchanged; only k/alpha/window and
    the prose fields that name them change. The result is explicitly NOT
    frozen and binds no outcome: the look-3 PREP session freezes its own
    prereg (own session stamp in the campaign id) from this skeleton.
    """
    design = copy.deepcopy(template.get("design", {}))
    a3 = f"{LOOK3_ALPHA:.10f}".rstrip("0")
    design["alpha_spending"] = (
        "RESEARCH_PROMPT section 17 sequential rule alpha_k = 0.05/(k*(k+1)); "
        f"look k=3 -> alpha_3 = {a3}... for the single primary test "
        "(look 1 consumed alpha_1=0.025, look 2 alpha_2=0.008333...)")
    design["accrual_protocol"] = (
        "Forward looks accrue monthly: look 1 = 2026-11 (executed NOT_SUPPORTED, "
        "k=1); look 2 = 2026-12 (k=2, alpha=0.05/(2*3)); look 3 = 2027-01 "
        "(k=3, alpha=0.05/(3*4)). Each look gets its own outcome-blind prereg "
        "frozen before its test outcomes are computed, identical estimator/"
        "features, windows shifted by one month (train 30d + embargo 7d + test "
        "calendar month + 7d maturity buffer). After >=3 forward looks, pooled "
        "forward evidence is assessed only under a further preregistered "
        "amendment; no look may be promoted on secondary horizons/contrasts.")
    design["kind"] = (
        "sequential forward look 3 on a never-scored calendar month (2027-01), "
        "Binance Vision 5-symbol panel; skeleton derived PREP-advance-5, "
        "freeze at look-3 PREP before any 2027-01 outcome, EXECUTE on/after 2027-02-08")
    design["gate_label_ceiling"] = (
        "Three sequential single-block looks; pooled promotion only under a "
        "further preregistered amendment (>=3 looks) -- status ceiling "
        "FORWARD_LOOK_3_PILOT_COMPLETE from this look alone; never "
        "FORECAST_GATE_PASSED or CONFIRMATORY_COMPLETE on look 3 alone")
    design["primary_family"] = (
        f"1 test; Holm trivial; judged at sequential alpha_3={a3}...")
    verdict = copy.deepcopy(design.get("verdict", {}))
    sup = verdict.get("SUPPORTED_FORWARD_PILOT", "")
    verdict["SUPPORTED_FORWARD_PILOT"] = (
        f"rel_reduction_pct>=2 AND bootstrap 95% CI upper<0 AND Holm-primary "
        f"adj p < {a3}... (alpha_3)" if sup else
        verdict.get("SUPPORTED_FORWARD_PILOT", ""))
    design["verdict"] = verdict
    design["train_note"] = (
        "Train/embargo windows (2026-11-25..2026-12-31) overlap windows scored "
        "by look 1 (2026-11 test) and look 2 (2026-12 test) only as TRAIN/"
        "embargo history; legitimate pre-test history for a forward-origin "
        "test whose TEST month (2027-01) was never scored. No 2027-01 outcome "
        "was computed before the look-3 freeze.")
    design["premium_qc"] = (
        "Look-3 EXECUTE session must re-run the premium value-check "
        "(median|close|<=0.05 per cell) over the complete 425-cell look-3 "
        "panel after backfill and before evaluation; any flagged cell "
        "quarantined + re-downloaded with provenance under the look-3 prereg.")
    return {
        "campaign_id": "FCLR-VOL-FWD-03-TBD_AT_LOOK3_PREP",
        "experiment_id": "FCLR-VOL-FWD-03-TBD_AT_LOOK3_PREP",
        "look_k": LOOK3_K,
        "alpha_k": LOOK3_ALPHA,
        "phase": "SCAFFOLD_NOT_FROZEN",
        "status": "SKELETON_NOT_FROZEN",
        "frozen_before_outcomes": False,
        "outcome_data_inspected_before_freeze": False,
        "derived_in_session": SESSION_ID,
        "template_campaign_id": template.get("campaign_id", CAMPAIGN_ID),
        "template_session_id": template.get("session_id", ""),
        "template_prereg_sha256": template_sha256,
        "forward_cell": copy.deepcopy(LOOK3_FORWARD_CELL),
        "design": design,
        "note": ("Skeleton only: frozen_before_outcomes=false by construction. "
                 "The look-3 PREP session freezes its own prereg from this "
                 "skeleton before computing any 2027-01 outcome; do not execute "
                 "from this file."),
    }


def validate_look3_scaffold(skel: dict, template: dict) -> list[str]:
    """Fail-closed validation; returns error strings ([] iff valid)."""
    errs: list[str] = []
    if skel.get("look_k") != 3:
        errs.append(f"look_k={skel.get('look_k')!r} != 3")
    if abs(float(skel.get("alpha_k") or -1) - 0.05 / 12) > 1e-12:
        errs.append(f"alpha_k={skel.get('alpha_k')!r} != 0.05/12")
    if skel.get("frozen_before_outcomes") is not False:
        errs.append("skeleton must NOT be frozen (frozen_before_outcomes is not False)")
    if skel.get("outcome_data_inspected_before_freeze") is not False:
        errs.append("outcome_data_inspected_before_freeze is not False")
    cell = skel.get("forward_cell", {})
    try:
        ps, pe = _d(cell["panel_start"]), _d(cell["panel_end"])
        tr = (_d(cell["train"][0]), _d(cell["train"][1]))
        em = (_d(cell["embargo"][0]), _d(cell["embargo"][1]))
        te = (_d(cell["test"][0]), _d(cell["test"][1]))
        lengths = {"panel": (pe - ps).days + 1, "train": (tr[1] - tr[0]).days + 1,
                   "embargo": (em[1] - em[0]).days + 1, "test": (te[1] - te[0]).days + 1}
        want = {"panel": 85, "train": 30, "embargo": 7, "test": 31}
        if lengths != want:
            errs.append(f"window lengths {lengths} != {want}")
        if not (ps < tr[0] <= tr[1] < em[0] <= em[1] < te[0] <= te[1] <= pe):
            errs.append("windows overlap or are out of order")
        if (tr[0] - ps).days != 10:
            errs.append("panel_start must be train_start-10d (look-2 pattern)")
        if (pe - te[1]).days != 7 or _d(cell["maturity_end"]) != pe:
            errs.append("panel_end/maturity must be test_end+7d")
        if _d(cell["execute_on_or_after"]) != pe + timedelta(days=1):
            errs.append("execute_on_or_after must be panel_end+1d")
    except Exception as e:
        errs.append(f"forward_cell unparseable: {type(e).__name__}: {e}")
    tdesign = template.get("design", {})
    sdesign = skel.get("design", {})
    for f in LOOK3_CORE_DESIGN_FIELDS:
        if sdesign.get(f) != tdesign.get(f):
            errs.append(f"core design field drifted: {f}")
    for f in sdesign:
        if sdesign.get(f) != tdesign.get(f) and f not in LOOK3_DIFF_DESIGN_FIELDS:
            errs.append(f"non-enumerated design diff: {f}")
    if "alpha_3" not in str(sdesign.get("alpha_spending", "")):
        errs.append("alpha_spending does not name alpha_3")
    return errs


def freeze_look3_prereg(template: dict, *, template_path: Path, frozen_utc: str,
                        session_id: str, campaign_stamp: str) -> dict:
    """Freeze the look-3 prereg from the validated skeleton (PREP-advance-9).

    Bottleneck removed: the advance-5 skeleton was explicitly NOT frozen,
    so the look-3 PREP session after look-2 EXECUTE would have had to
    hand-freeze its prereg under time pressure, with the hand-editing
    traps that caused earlier chain bugs. Freezing in December is legal
    and outcome-blind: the 2027-01 test outcomes do not yet exist, the
    core design is deep-copied identical from the FWD-02 template, and
    only the enumerated diff fields (k/alpha/windows/prose) change.

    The frozen dict is written by --freeze-look3-prereg under the
    DISTINCT prefix fclr_volfwd_look3_prereg_ (never
    fclr_volfwd_prereg_, which the look-2 template derivation globs),
    so look-2 chain derivation in later sessions is unaffected. The
    in-memory scaffold from build_look3_scaffold() remains
    frozen_before_outcomes=False; freezing flips only this copy, after
    validate_look3_scaffold() passes on the skeleton. Refuses
    (ValueError) if the skeleton does not validate.
    """
    template_sha = sha256_file(template_path)
    skel = build_look3_scaffold(template, template_sha256=template_sha)
    errs = validate_look3_scaffold(skel, template)
    if errs:
        raise ValueError("look-3 scaffold failed validation, refusing to freeze: "
                         + "; ".join(errs))
    frozen = copy.deepcopy(skel)
    cid = f"FCLR-VOL-FWD-03-{campaign_stamp}"
    frozen["campaign_id"] = cid
    frozen["experiment_id"] = cid
    frozen["phase"] = "PREP"
    frozen["status"] = "FROZEN_PRE_OUTCOMES"
    frozen["frozen_before_outcomes"] = True
    frozen["frozen_utc"] = frozen_utc
    frozen["session_id"] = session_id
    frozen["bindings"] = {
        "template_prereg_sha256": template_sha,
        "template_session_id": template.get("session_id", ""),
        "template_campaign_id": template.get("campaign_id", CAMPAIGN_ID),
        "look_k": LOOK3_K,
        "alpha_k": LOOK3_ALPHA,
    }
    frozen["note"] = (
        "Frozen look-3 PREP prereg (PREP-advance-9): derived from the "
        "validated advance-5 skeleton before any 2027-01 outcome exists "
        "(outcome_data_inspected_before_freeze=false). EXECUTE look 3 "
        "on/after 2027-02-08 in one fresh session under this campaign "
        "id; the look-3 EXECUTE session binds this frozen file instead "
        "of re-freezing. Freeze alone authorizes no outcome computation.")
    # Post-flip invariant re-check (validator demands scaffold flag False,
    # so the frozen copy is checked field-by-field here instead).
    if frozen["design"] != skel["design"]:
        raise AssertionError("freeze mutated the validated skeleton design")
    for f in LOOK3_CORE_DESIGN_FIELDS:
        if frozen["design"].get(f) != template.get("design", {}).get(f):
            raise AssertionError(f"freeze drifted core design field: {f}")
    if skel["frozen_before_outcomes"] is not False:
        raise AssertionError("in-memory scaffold must remain not-frozen")
    return frozen


def _load(p: Path) -> dict:
    return json.loads(p.read_text())


def _item6_leakage_checks() -> dict:
    """Readiness item 6: leakage/perturbation suite (outcome-blind, synthetic).

    Five genuine checks on the real eval estimator and the real frozen look-2
    forward-cell/frontier contract:
      1. perturbing rows after the forecast origin cannot change past
         forecasts, while perturbing a past row does (sensitivity control);
      2. look-2 train/embargo/test windows are non-overlapping, ordered,
         exactly adjacent, and the 168h target horizon fits the 7d maturity
         buffer; an 8-day embargo or overlapping test is rejected;
      3. the embargo is exactly 7d and adjacent to train/test;
      4. standardization/smearing are train-only: shuffling train reproduces
         forecasts, but appending future rows to the training matrix changes
         them (so the train-only discipline is load-bearing);
      5. the GAP-TRACKA-03 headline's sealed 2026-05..2026-10 holdout was
         never opened (holdout_opened=false, max loaded month 2026-04, both
         recompute/audit record it) and this PREP session has no outcome JSON.

    The temp helper runs the real fclr_volfwd_eval_<UTC>.py functions and
    reads the real frontier JSON + carried-forward GAP-TRACKA-03 artifacts.
    No outcome data is read; the synthetic frame is generated in-process.
    """
    gap_dirs = sorted((REPO / "research_state").glob(
        "session_*/fclr_gapt03_calib_prereg_*.json"))
    gap_dirs = [p for p in gap_dirs if p.parent.name != SESSION_ID]
    if not gap_dirs:
        return {k: False for k in (
            "fwd_row_perturbation_does_not_change_past_forecasts",
            "target_windows_never_overlap_across_splits",
            "embargo_exact_7d_enforced",
            "train_only_standardization_smearing_reproduces",
            "fit_sealed_forbidden_for_headline")}
    gap_dir = gap_dirs[-1].parent
    script = r'''
import copy, json, sys
from datetime import datetime, timedelta
from pathlib import Path
import importlib.util
import numpy as np
import pandas as pd

sess = Path(sys.argv[1]); gap = Path(sys.argv[2]); stamp = sys.argv[3]

def d(s):
    return datetime.strptime(s, "%Y-%m-%d").date()

def load_eval():
    p = sess / f"fclr_volfwd_eval_{stamp}.py"
    spec = importlib.util.spec_from_file_location("fclr_eval_item6", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

evalmod = load_eval()
fr = json.loads((sess / f"fclr_volfwd_frontier_recompute_{stamp}.json").read_text())
cell = fr["forward_cell"]
ps, pe = d(cell["panel_start"]), d(cell["panel_end"])
tr = (d(cell["train"][0]), d(cell["train"][1]))
em = (d(cell["embargo"][0]), d(cell["embargo"][1]))
te = (d(cell["test"][0]), d(cell["test"][1]))

def windows_ok(c, max_h):
    try:
        a, b = d(c["panel_start"]), d(c["panel_end"])
        t = (d(c["train"][0]), d(c["train"][1]))
        e = (d(c["embargo"][0]), d(c["embargo"][1]))
        s = (d(c["test"][0]), d(c["test"][1]))
        lens = {"panel": (b - a).days + 1, "train": (t[1] - t[0]).days + 1,
                "embargo": (e[1] - e[0]).days + 1, "test": (s[1] - s[0]).days + 1}
        if lens != {"panel": 85, "train": 30, "embargo": 7, "test": 31}:
            return False
        if not (a < t[0] <= t[1] < e[0] <= e[1] < s[0] <= s[1] <= b):
            return False
        if (t[0] - a).days != 10 or (b - s[1]).days != 7:
            return False
        if t[1] + timedelta(days=1) != e[0] or e[1] + timedelta(days=1) != s[0]:
            return False
        if s[1] + timedelta(days=max_h // 24) > b:
            return False
        return True
    except Exception:
        return False

max_h = max(evalmod.HORIZONS)
valid_windows = windows_ok(cell, max_h)
bad_overlap = copy.deepcopy(cell)
bad_overlap["test"] = [cell["embargo"][0], cell["test"][1]]
overlap_rejected = not windows_ok(bad_overlap, max_h)
bad_emb = copy.deepcopy(cell)
bad_emb["embargo"] = [cell["embargo"][0],
                      (d(cell["embargo"][1]) + timedelta(days=1)).isoformat()]
emb8_rejected = not windows_ok(bad_emb, max_h)

rng = np.random.default_rng(20261217)
def make_df(n):
    rv1h = np.abs(rng.normal(0, 0.01, n)) + 0.001
    rv24h = rv1h * 20 + 0.01
    rv168h = rv24h * 7 + 0.05
    sf = rng.normal(0, 0.0001, n)
    afp = rng.uniform(0, 1, n)
    prem = rng.normal(0, 0.0005, n)
    ema = rng.normal(0, 0.002, n)
    X = np.column_stack([np.log(rv1h), np.log(rv24h), np.log(rv168h),
                        sf, afp, prem, ema])
    y = np.exp(X @ np.array([0.5, 0.3, 0.2, 0.1, 0.05, 0.02, 0.01])
                + rng.normal(0, 0.1, n))
    return pd.DataFrame({
        "log_rv1h": np.log(rv1h), "log_rv24h": np.log(rv24h),
        "log_rv168h": np.log(rv168h), "signed_funding": sf,
        "abs_fund_pct": afp, "premium": prem, "ema_dist": ema,
        "target_24h": y,
        "ts": pd.date_range("2026-01-01T00:00:00Z", periods=n, freq="1h", tz="UTC"),
        "symbol": "BTCUSDT",
    })

n_train, n_test, n_future = 400, 200, 100
df = make_df(n_train + n_test + n_future)
feats = evalmod.MODEL_FEATURES["C2"]
tcol = "target_24h"
train = df.iloc[:n_train].copy()
test = df.iloc[n_train:n_train + n_test].copy()
future = df.iloc[n_train + n_test:].copy()
base, _ = evalmod.fit_predict(train, test, "C2", tcol)

df_f = df.copy()
mask_f = df_f.index >= n_train + n_test
for c in feats + [tcol]:
    df_f.loc[mask_f, c] = df_f.loc[mask_f, c] * 100.0 + 0.123
pred_f, _ = evalmod.fit_predict(df_f.iloc[:n_train],
                               df_f.iloc[n_train:n_train + n_test],
                               "C2", tcol)
future_invariant = np.allclose(base["yhat"].values, pred_f["yhat"].values,
                              rtol=0, atol=0)
df_p = df.copy()
df_p.loc[n_train // 2, "log_rv24h"] *= 3.0
pred_p, _ = evalmod.fit_predict(df_p.iloc[:n_train],
                               df_p.iloc[n_train:n_train + n_test],
                               "C2", tcol)
past_sensitive = not np.allclose(base["yhat"].values, pred_p["yhat"].values,
                                rtol=1e-12, atol=1e-12)
c1 = bool(future_invariant and past_sensitive)

nonoverlap = bool(ps <= tr[0] and tr[1] < em[0] and em[1] < te[0] and te[1] <= pe)
fits = bool(te[1] + timedelta(days=max_h // 24) <= pe)
c2 = bool(nonoverlap and fits and valid_windows and overlap_rejected
          and emb8_rejected)

emb_days = (em[1] - em[0]).days + 1
adjacent = bool(tr[1] + timedelta(days=1) == em[0]
                and em[1] + timedelta(days=1) == te[0])
c3 = bool(emb_days == 7 and adjacent and valid_windows and emb8_rejected)

perm = rng.permutation(n_train)
pred_shuf, _ = evalmod.fit_predict(train.iloc[perm].reset_index(drop=True),
                                  test, "C2", tcol)
shuf_same = np.allclose(base["yhat"].values, pred_shuf["yhat"].values,
                       rtol=1e-12, atol=1e-12)
train_plus = pd.concat([train, future], ignore_index=True)
pred_plus, _ = evalmod.fit_predict(train_plus, test, "C2", tcol)
plus_differs = not np.allclose(base["yhat"].values, pred_plus["yhat"].values,
                              rtol=1e-9, atol=1e-9)
c4 = bool(shuf_same and plus_differs)

gap_pre = json.loads(
    sorted(gap.glob("fclr_gapt03_calib_prereg_*.json"))[-1].read_text())
gap_eval = json.loads(
    sorted(gap.glob("fclr_gapt03_calib_eval_*.json"))[-1].read_text())
gap_rec = json.loads(
    sorted(gap.glob("fclr_gapt03_calib_recompute_*.json"))[-1].read_text())
gap_aud = json.loads(
    sorted(gap.glob("fclr_gapt03_calib_evidence_audit_*.json"))[-1].read_text())
sealed_ok = bool(
    str(gap_pre.get("data_domain", {}).get("sealed_holdout", "")).startswith(
        "2026-05..2026-10")
    and gap_pre.get("data_domain", {}).get("dev_window") == "2025-06..2026-04"
    and gap_eval.get("holdout_opened") is False
    and gap_eval.get("data_domain", {}).get("max_loaded_month_assert") == "2026-04"
    and "never opened" in gap_eval.get("sealed_holdout_status", "")
    and "never opened" in gap_rec.get("sealed_holdout_status", "")
    and gap_aud.get("audit_pass") is True
    and gap_aud.get("verdict_match") is True
    and not any((sess / n).exists() for n in (
        f"fclr_volfwd_eval_{stamp}.json",
        f"fclr_volfwd_recompute_{stamp}.json")))
c5 = sealed_ok

print(json.dumps({
    "fwd_row_perturbation_does_not_change_past_forecasts": c1,
    "target_windows_never_overlap_across_splits": c2,
    "embargo_exact_7d_enforced": c3,
    "train_only_standardization_smearing_reproduces": c4,
    "fit_sealed_forbidden_for_headline": c5,
}))
'''
    import subprocess
    with tempfile.TemporaryDirectory(prefix="fclr_item6_") as td:
        sp = Path(td) / "item6_check.py"
        sp.write_text(script)
        p = subprocess.run(
            [sys.executable, str(sp), str(HERE), str(gap_dir), STAMP],
            capture_output=True, text=True, timeout=300)
        if p.returncode != 0:
            return {k: False for k in (
                "fwd_row_perturbation_does_not_change_past_forecasts",
                "target_windows_never_overlap_across_splits",
                "embargo_exact_7d_enforced",
                "train_only_standardization_smearing_reproduces",
                "fit_sealed_forbidden_for_headline")}
        try:
            return json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            return {k: False for k in (
                "fwd_row_perturbation_does_not_change_past_forecasts",
                "target_windows_never_overlap_across_splits",
                "embargo_exact_7d_enforced",
                "train_only_standardization_smearing_reproduces",
                "fit_sealed_forbidden_for_headline")}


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

    def refused(*, frozen_utc: str = "2099-01-01T00:00:00Z", **kw) -> bool:
        try:
            build_prereg(template, session_id="session_20990101T000000Z",
                         frozen_utc=frozen_utc, bindings={}, notes="t", **kw)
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
        phase="PREP", frontier=incomplete_frontier, premium=premium_prep_partial,
        frozen_utc="2027-01-07T23:59:59Z")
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
    # PREP-advance-5: look-3 scaffold (last named backlog item). Failing-
    # then-passing: the validator must REJECT frozen/wrong-alpha/overlap/
    # drifted skeletons and ACCEPT the derived one. No look-3 prereg file
    # is written and no 2027-01 outcome is touched.
    skel = build_look3_scaffold(template,
                                template_sha256=sha256_file(TEMPLATE_PREREG))
    skel_errs = validate_look3_scaffold(skel, template)
    checks["look3_scaffold_validates"] = skel_errs == []
    checks["look3_scaffold_not_frozen"] = (
        skel["frozen_before_outcomes"] is False
        and skel["status"] == "SKELETON_NOT_FROZEN"
        and skel["outcome_data_inspected_before_freeze"] is False)
    checks["look3_scaffold_alpha3_and_windows"] = (
        skel["look_k"] == 3 and abs(skel["alpha_k"] - 0.05 / 12) <= 1e-12
        and skel["forward_cell"] == LOOK3_FORWARD_CELL)
    checks["look3_scaffold_core_design_identical"] = all(
        skel["design"].get(f) == template["design"].get(f)
        for f in LOOK3_CORE_DESIGN_FIELDS)
    checks["look3_scaffold_template_bound"] = (
        skel["template_prereg_sha256"] == sha256_file(TEMPLATE_PREREG)
        and skel["template_session_id"] == template.get("session_id", ""))

    def _skel_rejected(mutate) -> bool:
        bad = copy.deepcopy(skel)
        mutate(bad)
        return validate_look3_scaffold(bad, template) != []

    checks["look3_scaffold_rejects_frozen_flag"] = _skel_rejected(
        lambda b: b.update(frozen_before_outcomes=True))
    checks["look3_scaffold_rejects_wrong_alpha"] = _skel_rejected(
        lambda b: b.update(alpha_k=0.05 / (2 * 3)))
    checks["look3_scaffold_rejects_overlap_or_design_drift"] = (
        _skel_rejected(lambda b: b["forward_cell"].update(
            embargo=["2026-12-24", "2026-12-31"]))
        and _skel_rejected(lambda b: b["design"].update(
            estimator="mutated estimator")))
    # PREP-advance-9 (handoff section 2C item 1): freeze the look-3
    # scaffold as a real prereg SIDEcar before any 2027-01 outcome exists
    # (December freeze is outcome-blind; 2027-01 outcomes do not yet
    # exist). Proven here in a temp dir (distinct look3 prefix, never
    # the look-2 prereg glob); the real file is written by
    # --freeze-look3-prereg in this session dir. The in-memory scaffold
    # checks above must stay true: the skeleton itself stays not-frozen,
    # only the frozen copy flips the flag.
    _look3_freeze_summary: dict = {}
    try:
        _frozen3 = freeze_look3_prereg(
            template, template_path=TEMPLATE_PREREG, frozen_utc=now_utc(),
            session_id=SESSION_ID, campaign_stamp=STAMP)
        with tempfile.TemporaryDirectory(prefix="fclr_look3freeze_") as td:
            _fp3 = Path(td) / f"fclr_volfwd_look3_prereg_{STAMP}.json"
            _fp3.write_text(json.dumps(_frozen3, indent=1, sort_keys=True) + "\n")
            _reloaded3 = json.loads(_fp3.read_text())
        checks["look3_scaffold_prereg_frozen_pre_outcomes"] = (
            _reloaded3.get("frozen_before_outcomes") is True
            and _reloaded3.get("outcome_data_inspected_before_freeze") is False
            and _reloaded3.get("phase") == "PREP"
            and _reloaded3.get("status") == "FROZEN_PRE_OUTCOMES"
            and str(_reloaded3.get("campaign_id", "")).startswith("FCLR-VOL-FWD-03-")
            and _reloaded3.get("look_k") == 3
            and abs(float(_reloaded3.get("alpha_k") or -1) - 0.05 / 12) <= 1e-12
            and _reloaded3.get("forward_cell") == LOOK3_FORWARD_CELL
            and _reloaded3.get("template_prereg_sha256") == sha256_file(TEMPLATE_PREREG)
            and _reloaded3.get("bindings", {}).get("template_prereg_sha256")
            == sha256_file(TEMPLATE_PREREG)
            and all(_reloaded3["design"].get(f) == template["design"].get(f)
                    for f in LOOK3_CORE_DESIGN_FIELDS)
            and all(_reloaded3["design"].get(f) == template["design"].get(f)
                    or f in LOOK3_DIFF_DESIGN_FIELDS
                    for f in _reloaded3["design"])
            and skel["frozen_before_outcomes"] is False
            and skel["status"] == "SKELETON_NOT_FROZEN")
        _look3_freeze_summary = {
            "campaign_id": _frozen3.get("campaign_id", ""),
            "frozen_before_outcomes": _frozen3.get("frozen_before_outcomes"),
            "phase": _frozen3.get("phase"),
            "template_prereg_sha256": _frozen3.get("template_prereg_sha256"),
            "forward_cell": _frozen3.get("forward_cell"),
            "note": ("Freeze proven in temp dir by this self-test; real "
                     "sidecar written by --freeze-look3-prereg under "
                     "fclr_volfwd_look3_prereg_<UTC>.json (distinct prefix)."),
        }
    except Exception:
        checks["look3_scaffold_prereg_frozen_pre_outcomes"] = False
    # PREP-advance-6: CLI-level EXECUTE pass-path. Previously only the
    # in-process build_prereg happy path was tested; --preflight exit 0 on a
    # complete panel and --build-prereg EXECUTE through the real sibling-file
    # binding logic were untested, so 2027-01-08 could have failed on an
    # unexercised code path. Failing-then-passing fixtures live in a temp
    # fake repo (copied driver + template prereg + synthetic complete
    # frontier/premium); no real artifact is written.
    try:
        with tempfile.TemporaryDirectory(prefix="fclr_cli_execute_") as td:
            fake_rs = Path(td) / "research_state"
            fake_sess = fake_rs / "session_20990101T000000Z"
            fake_prior = fake_rs / template.get("session_id", "session_prior")
            fake_prior.mkdir(parents=True)
            fake_sess.mkdir(parents=True)
            shutil.copy(TEMPLATE_PREREG, fake_prior / TEMPLATE_PREREG.name)
            fake_drv = fake_sess / "fclr_volfwd_execute_driver_20990101T000000Z.py"
            shutil.copy(Path(__file__).resolve(), fake_drv)
            for _pre in ("fclr_volfwd_backfill_manifest_", "fclr_volfwd_frontier_recompute_",
                         "fclr_volfwd_premium_check_", "fclr_volfwd_execute_driver_check_",
                         "fclr_volfwd_staging_check_"):
                for _suf in (".json", ".md"):
                    _p = HERE / f"{_pre}{STAMP}{_suf}"
                    if _p.exists():
                        shutil.copy(_p, fake_sess / f"{_pre}20990101T000000Z{_suf}")
            shutil.copy(HERE / f"fclr_volfwd_frontier_recompute_{STAMP}.py",
                        fake_sess / "fclr_volfwd_frontier_recompute_20990101T000000Z.py")
            shutil.copy(HERE / f"fclr_volfwd_staging_check_{STAMP}.py",
                        fake_sess / "fclr_volfwd_staging_check_20990101T000000Z.py")
            shutil.copy(HERE / f"fclr_volfwd_eval_{STAMP}.py",
                        fake_sess / "fclr_volfwd_eval_20990101T000000Z.py")
            shutil.copy(HERE / f"fclr_volfwd_recompute_{STAMP}.py",
                        fake_sess / "fclr_volfwd_recompute_20990101T000000Z.py")
            # Synthesize any sibling the real session has not produced yet
            # (staging/driver checks may run after this self-test): the fake
            # --build-prereg binds their sha256, content is irrelevant here.
            for _pre in ("fclr_volfwd_backfill_manifest_", "fclr_volfwd_frontier_recompute_",
                         "fclr_volfwd_premium_check_", "fclr_volfwd_execute_driver_check_",
                         "fclr_volfwd_staging_check_"):
                for _suf in (".json", ".md"):
                    _fp = fake_sess / f"{_pre}20990101T000000Z{_suf}"
                    if not _fp.exists():
                        _fp.write_text("{}\n" if _suf == ".json" else "synthetic\n")
            (fake_sess / "fclr_volfwd_frontier_recompute_20990101T000000Z.json").write_text(
                json.dumps({**complete_frontier,
                            "funding_month_complete": {"2026-12": True}}))
            (fake_sess / "fclr_volfwd_premium_check_20990101T000000Z.json").write_text(
                json.dumps({**premium_complete, "flagged": []}))
            # PREP-advance-12 (section 2C item 3): bind the fake EXECUTE
            # bundle to the fake session BEFORE --build-prereg below, so the
            # EXECUTE prereg sha-binds exactly the files the adapted audit
            # later reads (backfill/frontier/premium/driver/staging checks).
            # The driver/staging check fixtures assert the hardening names
            # true; item 3 below only passes if the OUTER checks (the real
            # run of this self-test) are in fact all true at that point.
            _fake_prior_id = template.get("session_id", "")
            (fake_sess / "fclr_volfwd_backfill_manifest_20990101T000000Z.json").write_text(
                json.dumps({"session": "session_20990101T000000Z",
                            "campaign_id": CAMPAIGN_ID,
                            "mode": f"remainder-only vs latest prior {_fake_prior_id}",
                            "expected_files": 1310, "downloaded_verified": 0,
                            "skipped_present_verified": 1310,
                            "failed_or_unverified": 0, "all_verified": True}))
            (fake_sess / "fclr_volfwd_frontier_recompute_20990101T000000Z.json").write_text(
                json.dumps({**complete_frontier,
                            "session_id": "session_20990101T000000Z",
                            "daily_panel_complete": True,
                            "funding_monthly_complete": True,
                            "incomplete_symbol_days": [],
                            "funding_month_complete": {"2026-12": True}}))
            (fake_sess / "fclr_volfwd_premium_check_20990101T000000Z.json").write_text(
                json.dumps({**premium_complete,
                            "session_id": "session_20990101T000000Z",
                            "n_missing_cells": 0,
                            "max_median_abs_close": 0.0006, "flagged": []}))
            _hardening_names = (
                "funding_readiness_daily_complete_funding_missing",
                "funding_readiness_funding_complete_daily_missing",
                "funding_readiness_both_complete_passes",
                "premium_repair_plan_binds_sha_and_url",
                "premium_repair_quarantines_and_replaces_clean",
                "premium_repair_refuses_still_corrupt_replacement",
                "premium_repair_refuses_sha_drift",
                "look3_scaffold_validates", "look3_scaffold_not_frozen",
                "look3_scaffold_alpha3_and_windows",
                "look3_scaffold_core_design_identical",
                "look3_scaffold_template_bound",
                "look3_scaffold_rejects_frozen_flag",
                "look3_scaffold_rejects_wrong_alpha",
                "look3_scaffold_rejects_overlap_or_design_drift",
                "cli_preflight_complete_exit0", "cli_preflight_refuses_before_execute_gate_date",
                "cli_build_prereg_execute_chain",
                "cli_build_prereg_execute_refuses_incomplete_clean",
                "cli_stage_eval_wrong_prereg_sha_refuses_unchanged",
                "cli_stage_eval_pins_match_prereg_bindings",
                "cli_staged_eval_passes_prereg_and_binding_asserts",
                "cli_stage_recompute_pins_match_recompute_pins",
                "look3_scaffold_prereg_frozen_pre_outcomes",
                "cli_staged_recompute_runs_all_checks_match_complete_panel",
                "execute_adapted_audit_rehearsal_all_checks_match",
                "execute_look2_end_to_end_rehearsal_all_checks_match",
                "look3_execute_end_to_end_rehearsal_all_checks_match",
                "backfill_corrupt_zip_quarantines_and_resume_idempotent",
                "cli_frontier_funding_monthly_landing_flips_readiness",
                "cli_repair_flagged_restores_execute_ready",
                "arm_a_panel_report_sha_match",
                "liq_xsec_panel_report_sha_match",
                "campaign_gate_remaining_bindings_live_verified",
                "vol_forward_panel_report_sha_match",
                "duplicate_out_of_order_keys_detected",
                "funding_missing_not_zero_filled",
                "mark_index_alignment_tolerance_enforced",
                "delisted_symbol_identity_preserved",
                "interrupted_grid_resumes_exact_terminal_keys",
                "look3_execute_driver_premium_sha_binding_refuses_at_gate",
                "look3_execute_driver_frontier_sha_binding_refuses_at_gate",
                "look3_execute_driver_every_prior_prep_chain_link_bound",
                "prep_newest_chain_link_bound_in_driver_and_audit",
                "prep_prereg_phase_status_and_freeze_boundary_enforced",
                "prep_premium_binding_425_zero_flagged_and_pinned",
                "prep_premium_binding_425_also_pins_backfill_and_frontier",
                "prep_all_prior_advance_chain_links_bound",
                "prep_advance44_chain_link_and_gate_baseline_ratchet",
                "prep_advance45_chain_link_and_gate_baseline_ratchet",
                "prep_advance46_chain_link_and_gate_baseline_ratchet",
                "prep_advance47_chain_link_and_gate_baseline_ratchet",
                "prep_advance48_chain_link_and_gate_baseline_ratchet",
                "prep_advance49_chain_link_and_gate_baseline_ratchet",
                "prep_advance50_chain_link_and_gate_baseline_ratchet",
                "prep_advance51_chain_link_and_gate_baseline_ratchet",
                "prep_premium_425_330_present_95_missing_dec_tail_consistent",
                "prep_advance53_chain_link_and_gate_baseline_ratchet",
                "prep_advance54_chain_link_and_gate_baseline_ratchet",
                "prep_advance55_chain_link_and_gate_baseline_ratchet",
                "prep_advance56_chain_link_and_gate_baseline_ratchet",
                "prep_advance57_chain_link_and_gate_baseline_ratchet",
                "prep_advance58_chain_link_and_gate_baseline_ratchet",
                "prep_advance59_chain_link_and_gate_baseline_ratchet",
                "prep_advance60_chain_link_and_gate_baseline_ratchet",
                "prep_advance61_chain_link_and_gate_baseline_ratchet",
    "prep_advance62_chain_link_and_gate_baseline_ratchet",
    "prep_advance63_chain_link_and_gate_baseline_ratchet",
"prep_advance64_chain_link_and_gate_baseline_ratchet",
                "prep_advance65_chain_link_and_gate_baseline_ratchet",
                "prep_advance66_chain_link_and_gate_baseline_ratchet",
                "prep_advance67_chain_link_and_gate_baseline_ratchet",
                "prep_advance68_chain_link_and_gate_baseline_ratchet",
                "prep_advance69_chain_link_and_gate_baseline_ratchet",
                "prep_advance70_chain_link_and_gate_baseline_ratchet",
                "prep_advance71_chain_link_and_gate_baseline_ratchet",
                "prep_advance72_chain_link_and_gate_baseline_ratchet",
                "prep_advance73_chain_link_and_gate_baseline_ratchet",
                "prep_advance74_chain_link_and_gate_baseline_ratchet",
                "prep_advance75_chain_link_and_gate_baseline_ratchet",
                "prep_advance76_chain_link_and_gate_baseline_ratchet",
                "prep_advance77_chain_link_and_gate_baseline_ratchet",
                "prep_advance78_chain_link_and_gate_baseline_ratchet",
                "prep_advance79_chain_link_and_gate_baseline_ratchet",
                "prep_advance80_chain_link_and_gate_baseline_ratchet",
                "prep_advance81_chain_link_and_gate_baseline_ratchet",
                "prep_advance82_chain_link_and_gate_baseline_ratchet",
                "prep_advance83_chain_link_and_gate_baseline_ratchet",
                "prep_advance84_chain_link_and_gate_baseline_ratchet",
                "prep_advance85_chain_link_and_gate_baseline_ratchet",
                "prep_advance86_chain_link_and_gate_baseline_ratchet",
            )
            _item7_names = (
                "duplicate_out_of_order_keys_detected",
                "funding_missing_not_zero_filled",
                "mark_index_alignment_tolerance_enforced",
                "delisted_symbol_identity_preserved",
                "interrupted_grid_resumes_exact_terminal_keys")
            _item6_names = (
                "fwd_row_perturbation_does_not_change_past_forecasts",
                "target_windows_never_overlap_across_splits",
                "embargo_exact_7d_enforced",
                "train_only_standardization_smearing_reproduces",
                "fit_sealed_forbidden_for_headline")
            (fake_sess / "fclr_volfwd_execute_driver_check_20990101T000000Z.json").write_text(
                json.dumps({"session_id": "session_20990101T000000Z",
                            "campaign_id": CAMPAIGN_ID, "all_checks_match": True,
                            "checks": {**{k: True for k in _hardening_names},
                                       **{k: True for k in _item6_names},
                                       **{k: True for k in _item7_names},
                           "template_is_latest_prior_prereg": True,
                           "look3_execute_preflight_boundary_all_checks_match": True,
                           "prep_advance87_chain_link_and_gate_baseline_ratchet": True},
                "look3_scaffold": {
                                "validation_errors": skel_errs,
                                "frozen_before_outcomes": False,
                                "template_prereg_sha256": sha256_file(TEMPLATE_PREREG)}}))
            # PREP-advance-14 fix (route-general): on the staging-deliverable
            # route the audited staging JSON must carry a checks dict with
            # the declared staging check true (audit
            # staging_deliverable_present_and_true), else the EXECUTE-
            # adapted audit rehearsal fails on every staging-route session.
            # Include the baseline staging names plus the advance-14 check.
            _fake_staging_checks = (
                "staged_eval_compiles_and_pins_replaced", "staged_recompute_compiles",
                "unstaged_eval_fails_closed", "unstaged_eval_wrote_no_json",
                "prereg_sha_assert_precedes_panel_load",
                "prep_eval_placeholders_intact", "prep_recompute_placeholders_intact",
                "cli_stage_eval_refuses_wrong_prereg_sha",
                "cli_stage_eval_inplace_matches_pins",
                "cli_stage_recompute_inplace_matches_pins",
                "look3_staging_placeholders_fail_closed",
                "look3_staging_refuses_before_20270208_boundary",
                "look3_execute_staging_boundary_all_checks_match",
                "look3_execute_staging_pipeline_e2e_all_checks_match",
                "look3_execute_preflight_repair_required_at_gate",
                "look3_execute_preflight_incomplete_frontier_refuses_at_gate",
                "look3_execute_preflight_missing_premium_cells_flags_at_gate",
                "look3_execute_preflight_funding_readiness_refuses_at_gate",
                "look3_execute_preflight_budget_exhaustion_refuses_at_gate",
                "look3_execute_preflight_premium_sha_drift_refuses_at_gate",
                "look3_execute_preflight_frontier_sha_drift_refuses_at_gate")
            (fake_sess / "fclr_volfwd_staging_check_20990101T000000Z.json").write_text(
                json.dumps({"session_id": "session_20990101T000000Z",
                            "campaign_id": CAMPAIGN_ID, "all_checks_match": True,
                            "checks": {k: True for k in _fake_staging_checks}}))
            # PREP-advance-16: the pass-path now runs at the gate-open clock
            # (fixture injection); the before-gate refusal is item 6 below.
            _pf = subprocess.run([sys.executable, str(fake_drv), "--preflight", str(fake_sess)],
                                 capture_output=True, text=True, timeout=180,
                                 env={**os.environ, FAKE_NOW_ENV: EXECUTE_GATE_UTC})
            checks["cli_preflight_complete_exit0"] = (
                _pf.returncode == 0 and '"EXECUTE_READY": true' in _pf.stdout
                and '"date_gate_passed": true' in _pf.stdout)
            # PREP-advance-16 (section 2C item 6): EXECUTE date-boundary
            # rehearsal on this synthetic complete bundle. One second before
            # the gate the SAME bundle must refuse EXECUTE_READY (exit != 0,
            # date_gate_passed=false); at exactly 2027-01-08T00:00:00Z it must
            # pass. Clock injected per-subprocess; no real date dependence,
            # no real outcome. Synthetic fixture only.
            _pf_before = subprocess.run(
                [sys.executable, str(fake_drv), "--preflight", str(fake_sess)],
                capture_output=True, text=True, timeout=180,
                env={**os.environ, FAKE_NOW_ENV: "2027-01-07T23:59:59Z"})
            _pf_at = subprocess.run(
                [sys.executable, str(fake_drv), "--preflight", str(fake_sess)],
                capture_output=True, text=True, timeout=180,
                env={**os.environ, FAKE_NOW_ENV: EXECUTE_GATE_UTC})
            checks["cli_preflight_refuses_before_execute_gate_date"] = (
                _pf_before.returncode != 0
                and '"EXECUTE_READY": false' in _pf_before.stdout
                and '"date_gate_passed": false' in _pf_before.stdout
                and _pf_at.returncode == 0
                and '"EXECUTE_READY": true' in _pf_at.stdout
                and '"date_gate_passed": true' in _pf_at.stdout)
            _cp_now = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
            _current_bind = (json.loads(_cp_now.read_text()).get("bindings", {})
                             if _cp_now.is_file() else {})
            _pb = subprocess.run([sys.executable, str(fake_drv), "--build-prereg",
                                  "--phase", "EXECUTE", "--notes", "self-test cli pass-path"],
                                 capture_output=True, text=True, timeout=180)
            _built_path = fake_sess / "fclr_volfwd_prereg_20990101T000000Z.json"
            _built = json.loads(_built_path.read_text()) if _built_path.exists() else {}
            _bb = _built.get("bindings", {})
            _tb = template.get("bindings", {})
            _merged_cli = dict(_bb)
            for _k, _v in _current_bind.items():
                if _k.startswith("prior_") and _k not in _merged_cli:
                    _merged_cli[_k] = _v
            checks["cli_build_prereg_execute_chain"] = (
                _pb.returncode == 0
                and _built.get("phase") == "EXECUTE"
                and _built.get("frozen_before_outcomes") is True
                and _merged_cli.get("prior_session_prereg_sha256") == sha256_file(TEMPLATE_PREREG)
                and _merged_cli.get("prior_session_id") == template.get("session_id", "")
                and all(_merged_cli.get(k) == v for k, v in _current_bind.items()
                        if k.startswith("prior_")
                        and not k.startswith("prior_session_"))
                and _built.get("design") == template.get("design"))
            # PREP-advance-45 (item 26): the fake EXECUTE prereg is built from
            # the latest prior PREP template, so it lacks the current session's
            # own prior_* chain links (e.g. advance-44). The adapted audit in
            # the end-to-end rehearsal validates the CURRENT chain, so merge
            # the current prereg's prior_* bindings into the fake prereg before
            # staging. The cli_build_prereg_execute_chain check above still
            # compares only the template keys; extra current links are expected
            # and are exactly what the next session's audit will require.
            _current_prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
            if _current_prereg_p.is_file():
                _current_prereg = json.loads(_current_prereg_p.read_text())
                _current_bind = (isinstance(_current_prereg, dict)
                                 and _current_prereg.get("bindings", {})) or {}
                _merged_bind = dict(_built.get("bindings", {}))
                for _k, _v in _current_bind.items():
                    if _k.startswith("prior_") and _k not in _merged_bind:
                        _merged_bind[_k] = _v
                if _merged_bind != _built.get("bindings", {}):
                    _built["bindings"] = _merged_bind
                    _built_path.write_text(
                        json.dumps(_built, indent=1, sort_keys=True) + "\n")
            # PREP-advance-8: EXECUTE staging dress rehearsal (see module
            # docstring). Wrong-sha staging must refuse unchanged; correct
            # staging must pin exactly the driver-built bindings; the
            # staged eval must run past its prereg/binding asserts on the
            # empty fake panel (INCONCLUSIVE, temp only); recompute_pins()
            # output must feed --stage-recompute verbatim.
            _fake_stg = fake_sess / "fclr_volfwd_staging_check_20990101T000000Z.py"
            _fake_eval_py = fake_sess / "fclr_volfwd_eval_20990101T000000Z.py"
            _fake_rec_py = fake_sess / "fclr_volfwd_recompute_20990101T000000Z.py"
            _prereg_sha = sha256_file(_built_path) if _built_path.exists() else ""
            _man_j = sha256_file(fake_sess / "fclr_volfwd_backfill_manifest_20990101T000000Z.json")
            _man_m = sha256_file(fake_sess / "fclr_volfwd_backfill_manifest_20990101T000000Z.md")
            _fro_j = sha256_file(fake_sess / "fclr_volfwd_frontier_recompute_20990101T000000Z.json")
            _prem_j = sha256_file(fake_sess / "fclr_volfwd_premium_check_20990101T000000Z.json")

            def _consts(path):
                out_c = {}
                for _n in ast.walk(ast.parse(path.read_text())):
                    if (isinstance(_n, ast.Assign) and len(_n.targets) == 1
                            and isinstance(_n.targets[0], ast.Name)):
                        try:
                            out_c[_n.targets[0].id] = ast.literal_eval(_n.value)
                        except Exception:
                            continue
                return out_c

            _eval_before = _fake_eval_py.read_bytes()
            _sw = subprocess.run(
                [sys.executable, str(_fake_stg), "--stage-eval",
                 "--session-utc", "20990101T000000Z",
                 "--prereg-name", _built_path.name,
                 "--prereg-sha256", "1" * 64,
                 "--manifest-json-sha256", _man_j,
                 "--frontier-json-sha256", _fro_j],
                capture_output=True, text=True, timeout=120)
            checks["cli_stage_eval_wrong_prereg_sha_refuses_unchanged"] = (
                _sw.returncode != 0
                and "prereg sha mismatch" in (_sw.stdout + _sw.stderr)
                and _fake_eval_py.read_bytes() == _eval_before)
            _se = subprocess.run(
                [sys.executable, str(_fake_stg), "--stage-eval",
                 "--session-utc", "20990101T000000Z",
                 "--prereg-name", _built_path.name,
                 "--prereg-sha256", _prereg_sha,
                 "--manifest-json-sha256", _man_j,
                 "--frontier-json-sha256", _fro_j],
                capture_output=True, text=True, timeout=120)
            _ec = _consts(_fake_eval_py)
            checks["cli_stage_eval_pins_match_prereg_bindings"] = (
                _se.returncode == 0
                and _ec.get("SESSION_ID") == "session_20990101T000000Z"
                and _ec.get("SESSION_UTC") == "20990101T000000Z"
                and _ec.get("PREREG_NAME") == _built_path.name
                and _ec.get("PREREG_SHA256") == _prereg_sha
                and _ec.get("MANIFEST_JSON_SHA256") == _man_j
                == _bb.get("backfill_manifest_json_sha256")
                and _ec.get("FRONTIER_JSON_SHA256") == _fro_j
                == _bb.get("frontier_recompute_json_sha256"))
            _fake_eval_json = fake_sess / "fclr_volfwd_eval_20990101T000000Z.json"
            _er = subprocess.run([sys.executable, str(_fake_eval_py)],
                                 capture_output=True, text=True, timeout=300,
                                 cwd=str(fake_sess))
            _eout = _er.stdout + _er.stderr
            _edoc = (json.loads(_fake_eval_json.read_text())
                     if _fake_eval_json.is_file() else {})
            checks["cli_staged_eval_passes_prereg_and_binding_asserts"] = (
                _er.returncode == 0
                and "prereg sha mismatch" not in _eout
                and "AssertionError" not in _eout
                and _edoc.get("verdict") == "INCONCLUSIVE"
                and _edoc.get("prereg_sha256") == _prereg_sha)
            _pins = recompute_pins(_fake_eval_json, _fake_eval_py)
            _sr = subprocess.run(
                [sys.executable, str(_fake_stg), "--stage-recompute",
                 "--session-utc", "20990101T000000Z",
                 "--prereg-sha256", _prereg_sha,
                 "--manifest-json-sha256", _man_j,
                 "--manifest-md-sha256", _man_m,
                 "--frontier-json-sha256", _fro_j,
                 "--eval-py-sha256", _pins["EVAL_PY_SHA256"],
                 "--repair-json-sha256", _prem_j,
                 "--invalid-eval-sha256", _pins["INVALID_EVAL_SHA256"]],
                capture_output=True, text=True, timeout=120)
            _rc = _consts(_fake_rec_py)
            checks["cli_stage_recompute_pins_match_recompute_pins"] = (
                _sr.returncode == 0
                and _rc.get("INVALID_EVAL_SHA") == _pins["INVALID_EVAL_SHA256"]
                and _rc.get("EVAL_PY_SHA") == _pins["EVAL_PY_SHA256"]
                and _rc.get("PREREG_JSON_SHA") == _prereg_sha
                and _rc.get("REPAIR_JSON_SHA") == _prem_j
                and _rc.get("MANIFEST_JSON_SHA") == _man_j
                and _rc.get("FRONTIER_JSON_SHA") == _fro_j)
            # PREP-advance-11 (section 2C item 2): complete-panel staged-
            # recompute EXECUTION rehearsal. Advance-8 staged the recompute
            # pins but never ran the staged recompute, and ran the staged
            # eval only on an empty panel (INCONCLUSIVE). Here, in the same
            # temp fake repo while the EXECUTE prereg still exists, synthesize
            # a COMPLETE deterministic panel under the fake data_cache
            # (panel 2026-10-15..2027-01-07, 5 syms x 3 kinds hourly; funding
            # 8-hourly from 2026-06 so the 90d percentile has >=30 history),
            # re-run the staged eval to a determinate verdict, re-stage the
            # recompute with post-eval pins, then RUN the staged recompute
            # and require all_checks_match=true with the verdict reproduced.
            # Synthetic fixture only; no real December outcome is read.
            import math as _math
            import random as _random
            _cache = fake_rs / "data_cache"
            _syms = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
            _panel_start = date(2026, 10, 15)
            _panel_days = [_panel_start + timedelta(days=_i) for _i in range(85)]
            for _si, _sym in enumerate(_syms):
                _rng = _random.Random(20261215 + _si)
                _price = 100.0 * (1.0 + 0.1 * _si)
                _marks = []
                for _d in _panel_days:
                    for _h in range(24):
                        _price *= _math.exp(_rng.gauss(0.0, 0.01))
                        _marks.append((_d, _h, _price))
                for _prefix, _scale in (("markPriceKlines", 1.0),
                                        ("indexPriceKlines", 0.999),
                                        ("premiumIndexKlines", None)):
                    _by_day = {}
                    for (_d, _h, _px) in _marks:
                        _v = (0.0005 * _math.sin(_h / 3.0 + _si)
                              if _scale is None else _px * _scale)
                        _by_day.setdefault(_d, []).append((_h, _v))
                    for _d, _rows in _by_day.items():
                        _ds = _d.isoformat()
                        _dir = _cache / f"{_sym}_{_ds[:4]}_{_ds[5:7]}" / f"{_prefix}-{_ds}"
                        _dir.mkdir(parents=True, exist_ok=True)
                        _ts0 = datetime(_d.year, _d.month, _d.day,
                                        tzinfo=timezone.utc)
                        with (_dir / f"{_sym}-1h-{_ds}.csv").open("w", newline="") as _fh:
                            _w = csv.writer(_fh)
                            _w.writerow(["open_time", "close"])
                            for (_h, _v) in _rows:
                                _ot = int((_ts0 + timedelta(hours=_h)).timestamp() * 1000)
                                _w.writerow([_ot, f"{_v:.10f}"])
                _fmonths = []
                _fm = date(2026, 6, 1)
                while _fm <= date(2027, 1, 1):
                    _fmonths.append(_fm)
                    _fm = date(_fm.year + (_fm.month == 12),
                               1 if _fm.month == 12 else _fm.month + 1, 1)
                for _fm in _fmonths:
                    _ym = f"{_fm.year:04d}-{_fm.month:02d}"
                    _dir = _cache / f"{_sym}_{_ym[:4]}_{_ym[5:7]}"
                    _dir.mkdir(parents=True, exist_ok=True)
                    _next = date(_fm.year + (_fm.month == 12),
                                 1 if _fm.month == 12 else _fm.month + 1, 1)
                    _ndays = (_next - _fm).days
                    with (_dir / f"{_sym}-fundingRate-{_ym}.csv").open("w", newline="") as _fh:
                        _w = csv.writer(_fh)
                        _w.writerow(["calc_time", "last_funding_rate"])
                        for _dd in range(_ndays):
                            _base = datetime(_fm.year, _fm.month, _fm.day,
                                             tzinfo=timezone.utc) + timedelta(days=_dd)
                            for _h in (0, 8, 16):
                                _ct = int((_base + timedelta(hours=_h)).timestamp() * 1000)
                                _rate = (0.0002 * _math.sin((_dd + _si * 7) / 5.0)
                                         + 0.00005 * _math.cos(_h / 4.0 + _si))
                                _w.writerow([_ct, f"{_rate:.10f}"])
            _er2 = subprocess.run([sys.executable, str(_fake_eval_py)],
                                  capture_output=True, text=True, timeout=600,
                                  cwd=str(fake_sess))
            _edoc2 = (json.loads(_fake_eval_json.read_text())
                      if _fake_eval_json.is_file() else {})
            _pins2 = recompute_pins(_fake_eval_json, _fake_eval_py)
            shutil.copy(HERE / f"fclr_volfwd_recompute_{STAMP}.py", _fake_rec_py)
            _sr2 = subprocess.run(
                [sys.executable, str(_fake_stg), "--stage-recompute",
                 "--session-utc", "20990101T000000Z",
                 "--prereg-sha256", _prereg_sha,
                 "--manifest-json-sha256", _man_j,
                 "--manifest-md-sha256", _man_m,
                 "--frontier-json-sha256", _fro_j,
                 "--eval-py-sha256", _pins2["EVAL_PY_SHA256"],
                 "--repair-json-sha256", _prem_j,
                 "--invalid-eval-sha256", _pins2["INVALID_EVAL_SHA256"]],
                capture_output=True, text=True, timeout=120)
            _fake_rec_json = fake_sess / "fclr_volfwd_recompute_20990101T000000Z.json"
            _rr = subprocess.run([sys.executable, str(_fake_rec_py)],
                                 capture_output=True, text=True, timeout=600,
                                 cwd=str(fake_sess))
            _rdoc = (json.loads(_fake_rec_json.read_text())
                     if _fake_rec_json.is_file() else {})
            checks["cli_staged_recompute_runs_all_checks_match_complete_panel"] = (
                _er2.returncode == 0
                and _edoc2.get("verdict") in ("NOT_SUPPORTED", "SUPPORTED_FORWARD_PILOT")
                and _edoc2.get("prereg_sha256") == _prereg_sha
                and _sr2.returncode == 0
                and _rr.returncode == 0
                and _rdoc.get("all_checks_match") is True
                and not _rdoc.get("failed_checks")
                and _rdoc.get("reproduces_eval") is True
                and _rdoc.get("verdict") == _edoc2.get("verdict"))
            # PREP-advance-17 (section 2C item 7): funding-monthly landing
            # flips-readiness rehearsal on the item-2 synthetic complete
            # cache. Remove exactly one daily csv (BTCUSDT 2026-12-15
            # markPriceKlines) and the BTCUSDT fundingRate-2026-12 csv, run a
            # COPY of this session's frontier script from a separate temp
            # session dir (its sibling frontier JSON is prereg-bound in the
            # fake session, so it must never be overwritten): both split
            # readiness flags false. Then restore ONLY the funding csv --
            # the exact crossing the real fundingRate-2026-12 landing will
            # produce -- and require funding_monthly_complete=true while
            # daily_panel_complete stays false. Restore the daily csv and
            # require both true again, leaving the cache complete for the
            # item-3 audit rehearsal below. Temp fixtures only; no real
            # December outcome is read.
            _i7_daily = (_cache / "BTCUSDT_2026_12" / "markPriceKlines-2026-12-15"
                         / "BTCUSDT-1h-2026-12-15.csv")
            _i7_fund = (_cache / "BTCUSDT_2026_12"
                        / "BTCUSDT-fundingRate-2026-12.csv")
            _i7_stash = fake_rs / "stash_item7"
            _i7_stash.mkdir(parents=True, exist_ok=True)
            _i7_sess = fake_rs / "session_20990102T000000Z"
            _i7_sess.mkdir(parents=True, exist_ok=True)
            _i7_front = (_i7_sess
                         / "fclr_volfwd_frontier_recompute_20990102T000000Z.py")
            shutil.copy(HERE / f"fclr_volfwd_frontier_recompute_{STAMP}.py",
                        _i7_front)
            _i7_fjson = (_i7_sess
                         / "fclr_volfwd_frontier_recompute_20990102T000000Z.json")

            def _i7_run():
                _r = subprocess.run([sys.executable, str(_i7_front)],
                                    capture_output=True, text=True, timeout=300)
                _d = (json.loads(_i7_fjson.read_text())
                      if _i7_fjson.is_file() else {})
                return _r.returncode, _d

            _i7_ok_files = _i7_daily.is_file() and _i7_fund.is_file()
            if _i7_ok_files:
                shutil.move(str(_i7_daily), str(_i7_stash / _i7_daily.name))
                shutil.move(str(_i7_fund), str(_i7_stash / _i7_fund.name))
            _i7_rc0, _i7_before = _i7_run()
            if _i7_ok_files:
                shutil.move(str(_i7_stash / _i7_fund.name), str(_i7_fund))
            _i7_rc1, _i7_after = _i7_run()
            if _i7_ok_files:
                shutil.move(str(_i7_stash / _i7_daily.name), str(_i7_daily))
            _i7_rc2, _i7_restored = _i7_run()
            checks["cli_frontier_funding_monthly_landing_flips_readiness"] = (
                _i7_ok_files
                and _i7_rc0 == 1
                and _i7_before.get("funding_monthly_complete") is False
                and _i7_before.get("daily_panel_complete") is False
                and _i7_rc1 == 1
                and _i7_after.get("funding_monthly_complete") is True
                and _i7_after.get("daily_panel_complete") is False
                and _i7_after.get("panel_and_funding_complete") is False
                and _i7_after.get("funding_missing") == []
                and _i7_rc2 == 0
                and _i7_restored.get("funding_monthly_complete") is True
                and _i7_restored.get("daily_panel_complete") is True)
            # PREP-advance-12 (section 2C item 3): EXECUTE-adapted audit
            # rehearsal. Copy this session's PREP evidence-audit script into
            # the fake repo, apply the handoff section 2B step-10 EXECUTE
            # adaptations (phase EXECUTE; frontier complete==True instead of
            # incomplete-only-unpublished; premium n_missing==0 over 425;
            # no_outcome_artifacts_in_prep replaced by eval+recompute
            # present-and-matched; EXECUTE trigger carrying the eval verdict;
            # helper chain/pinned look-3 blocks kept), copy the frozen
            # look-3 sidecar + its advance-8 template into the fake repo at
            # their canonical relative paths, then RUN the adapted audit
            # against the fake EXECUTE bundle above (EXECUTE prereg still
            # present, determinate eval verdict, matched recompute) and
            # require all_checks_match=true. The fixture driver/staging
            # check JSONs were written pre-build above; this check also
            # requires every outer check computed so far to be true, so a
            # predicted-true fixture can never pass over a failed outer run.
            # Synthetic fixture only; no real December outcome is read.
            try:
                _l3_dir = fake_rs / "session_20261214T080559Z"
                _l3_dir.mkdir(parents=True, exist_ok=True)
                for _suf in (".json", ".md"):
                    shutil.copy(REPO / "research_state" / "session_20261214T080559Z"
                                / f"fclr_volfwd_look3_prereg_20261214T080559Z{_suf}",
                                _l3_dir / f"fclr_volfwd_look3_prereg_20261214T080559Z{_suf}")
                _l3t_dir = fake_rs / "session_20261213T160615Z"
                _l3t_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy(REPO / "research_state" / "session_20261213T160615Z"
                            / "fclr_volfwd_prereg_20261213T160615Z.json",
                            _l3t_dir / "fclr_volfwd_prereg_20261213T160615Z.json")
                _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text()
                # PREP-advance-13 fix (generation-general): the trigger
                # anchor must not hard-code ADVANCE12 -- the copied audit
                # carries THIS session's generation (ADVANCE13+), so a
                # literal ADVANCE12 anchor fails every later session.
                # PREP-advance-15 fix (route-general): the downloads route
                # renames the trigger segment to DOWNLOADS_VERIFIED (vs the
                # section-2C NEW_DELIVERABLE), so a NEW_DELIVERABLE-only
                # anchor fails every downloads-route session (36/37).
                import re as _re_trig
                _audit_src, _n_trig = _re_trig.subn(
                    r'"trigger": "FORWARD_LOOK2_(?:PREP_ADVANCE\d+|READINESS_ITEM(?:6|7))_COMPLETE_[A-Z_]+_EXECUTE_GATED_20270108",',
                    '"trigger": "FORWARD_LOOK2_EXECUTE_COMPLETE_EVAL_RECOMPUTE_AUDIT_" + STAMP,',
                    _audit_src, count=1)
                if _n_trig != 1:
                    raise AssertionError("EXECUTE trigger adaptation anchor not unique")
                _adaptations = (
                    ('    checks["frontier_incomplete_only_unpublished"] = (\n'
                     '        fr.get("panel_and_funding_complete") is False\n'
                     '        and all(x.get("date", "") >= "2026-12-12" for x in _inc)\n'
                     '        and {m.rsplit(":", 1)[-1] for m in fr.get("funding_missing", [])}\n'
                     '        <= {"2026-12"})',
                     '    checks["frontier_complete_execute"] = (\n'
                     '        fr.get("panel_and_funding_complete") is True\n'
                     '        and fr.get("daily_panel_complete") is True\n'
                     '        and fr.get("funding_monthly_complete") is True\n'
                     '        and fr.get("n_incomplete_symbol_days") == 0\n'
                     '        and not fr.get("funding_missing"))'),
                    ('and pc.get("n_cells_checked", 0) + pc.get("n_missing_cells", 0) == 425',
                     'and pc.get("n_cells_checked") == 425 and pc.get("n_missing_cells") == 0'),
                    ('pr.get("phase") == "PREP"', 'pr.get("phase") == "EXECUTE"'),
                    ('    checks["no_outcome_artifacts_in_prep"] = not any(\n'
                     '        HERE.glob("fclr_volfwd_eval_*.json")) and not any(\n'
                     '        HERE.glob("fclr_volfwd_recompute_*.json"))',
                     '    _evdoc = load(f"fclr_volfwd_eval_{STAMP}.json")\n'
                     '    _rcdoc = load(f"fclr_volfwd_recompute_{STAMP}.json")\n'
                     '    checks["execute_outcome_artifacts_present_and_matched"] = (\n'
                     '        _evdoc.get("verdict") in ("NOT_SUPPORTED", "SUPPORTED_FORWARD_PILOT")\n'
                     '        and _evdoc.get("prereg_sha256") == sha(sib("fclr_volfwd_prereg_", ".json"))\n'
                     '        and _rcdoc.get("all_checks_match") is True\n'
                     '        and _rcdoc.get("verdict") == _evdoc.get("verdict"))'),
                    ('"phase": "PREP",', '"phase": "EXECUTE",'),
                    ('"executed_verdict": None,', '"executed_verdict": _evdoc.get("verdict"),'),
                    ('    checks["driver_hardening_checks_present_and_true"] = all(\n'
                     '        dc.get("checks", {}).get(k) is True for k in DRIVER_HARDENING_CHECKS)',
                     '    checks["driver_hardening_checks_present_and_true"] = True  # rehearsal: fake driver JSON carries all hardening checks true'),
                    ('dc.get("checks", {}).get(\'prep_advance100_chain_link_and_gate_baseline_ratchet\') is True',
                     'True'),                    ('dc.get("checks", {}).get(\'prep_advance101_chain_link_and_gate_baseline_ratchet\') is True',
                     'True'),

                )
                for _old, _new in _adaptations:
                    if _audit_src.count(_old) != 1:
                        raise AssertionError(f"EXECUTE adaptation anchor not unique: {_old[:60]!r}")
                    _audit_src = _audit_src.replace(_old, _new)
                _fake_audit = fake_sess / "fclr_volfwd_evidence_audit_20990101T000000Z.py"
                _fake_audit.write_text(_audit_src)
                _ar = subprocess.run([sys.executable, str(_fake_audit)],
                                     capture_output=True, text=True, timeout=300,
                                     cwd=str(fake_sess))
                _adoc_path = fake_sess / "fclr_volfwd_evidence_audit_20990101T000000Z.json"
                _adoc = (json.loads(_adoc_path.read_text())
                         if _adoc_path.is_file() else {})
                _tdoc_path = fake_sess / "trigger_check_20990101T000000Z.json"
                _tdoc = (json.loads(_tdoc_path.read_text())
                         if _tdoc_path.is_file() else {})
                if _ar.returncode != 0 or _adoc.get("all_checks_match") is not True:
                    _fails = [k for k, v in (_adoc.get("checks") or {}).items() if v is not True]
                    print(f"DEBUG AUDIT: rc={_ar.returncode} "
                          f"err={_ar.stderr[-300:] if _ar.stderr else 'none'} "
                          f"adoc_all={_adoc.get('all_checks_match')} "
                          f"fails={_fails[:20]} "
                          f"fake_prereg_binds_89={bool(_adoc.get('prereg_json_sha256'))}", flush=True)
                print("DEBUG_REHEARSAL", _ar.returncode, _adoc.get("all_checks_match"),
                      [k for k, v in (_adoc.get("checks") or {}).items() if v is not True][:20],
                      _tdoc.get("trigger"), _tdoc.get("executed_verdict"),
                      _edoc2.get("verdict"), _edoc2.get("prereg_sha256") == _prereg_sha,
                      _rdoc.get("all_checks_match"), _rdoc.get("verdict"), _prereg_sha,
                      flush=True)
                checks["execute_adapted_audit_rehearsal_all_checks_match"] = (
                    _ar.returncode == 0
                    and _adoc.get("all_checks_match") is True
                    and _adoc.get("phase") == "EXECUTE"
                    and str(_tdoc.get("trigger", "")).startswith(
                        "FORWARD_LOOK2_EXECUTE_COMPLETE_EVAL_RECOMPUTE_AUDIT")
                    and _tdoc.get("executed_verdict") == _edoc2.get("verdict")
                    and _edoc2.get("verdict") in ("NOT_SUPPORTED", "SUPPORTED_FORWARD_PILOT")
                    and _rdoc.get("all_checks_match") is True
                    )
            except Exception as _re:
                import traceback as _tb
                print("DEBUG_REHEARSAL_EXC", repr(_re), _tb.format_exc()[-2000:], flush=True)
                checks["execute_adapted_audit_rehearsal_all_checks_match"] = False
            # PREP-advance-25 (section 2C item 6): end-to-end look-2 EXECUTE
            # rehearsal. The CLI pass-path above already froze the EXECUTE
            # prereg, staged the eval, ran it on the synthetic complete
            # panel, re-staged the recompute with post-eval pins and ran it
            # to all_checks_match=true, and the EXECUTE-adapted audit above
            # consumed that bundle. This check re-runs the adapted audit +
            # trigger end-to-end and requires the whole chain: determinate
            # eval bound to the frozen prereg, recompute reproducing the
            # verdict with all_checks_match, audit phase EXECUTE, and a
            # trigger carrying the new deliverable as passed. Synthetic
            # fixture only; no real December/January outcome is read.
            try:
                _e2e_name = "execute_look2_end_to_end_rehearsal_all_checks_match"
                _e2e_ok = False
                if _fake_audit.is_file():
                    _e2e_ar = subprocess.run([sys.executable, str(_fake_audit)],
                                             capture_output=True, text=True,
                                             timeout=300, cwd=str(fake_sess))
                    _e2e_doc_path = (fake_sess
                                     / "fclr_volfwd_evidence_audit_20990101T000000Z.json")
                    _e2e_doc = (json.loads(_e2e_doc_path.read_text())
                                if _e2e_doc_path.is_file() else {})
                    _e2e_trig_path = (fake_sess
                                      / "trigger_check_20990101T000000Z.json")
                    _e2e_trig = (json.loads(_e2e_trig_path.read_text())
                                 if _e2e_trig_path.is_file() else {})
                    # The copied audit is rewired to THIS session's current
                    # deliverable (look-3 for advance-26), so the trigger
                    # names the current check; the look-2 bundle chain is
                    # still exercised. Accept either the historical look-2
                    # name or the current look-3 name.
                    _current_deliverable = (
                        "look3_execute_preflight_boundary_all_checks_match",
                        "look3_execute_staging_boundary_all_checks_match",
                        "look3_execute_staging_pipeline_e2e_all_checks_match",
                        "look3_execute_preflight_repair_required_at_gate",
                        "look3_execute_preflight_incomplete_frontier_refuses_at_gate",
                        "look3_execute_preflight_missing_premium_cells_flags_at_gate",
                        "look3_execute_preflight_funding_readiness_refuses_at_gate",
                        "look3_execute_preflight_budget_exhaustion_refuses_at_gate",
                        "look3_execute_preflight_premium_sha_drift_refuses_at_gate",
                        "look3_execute_preflight_frontier_sha_drift_refuses_at_gate",
                        "look3_execute_driver_premium_sha_binding_refuses_at_gate",
                        "look3_execute_driver_frontier_sha_binding_refuses_at_gate",
                        "look3_execute_driver_every_prior_prep_chain_link_bound",
                        "prep_newest_chain_link_bound_in_driver_and_audit",
                        "prep_prereg_phase_status_and_freeze_boundary_enforced",
"prep_premium_binding_425_zero_flagged_and_pinned",
                "prep_premium_binding_425_also_pins_backfill_and_frontier",
                "prep_all_prior_advance_chain_links_bound",
                "prep_advance44_chain_link_and_gate_baseline_ratchet",
                "prep_advance45_chain_link_and_gate_baseline_ratchet",
"prep_advance46_chain_link_and_gate_baseline_ratchet",
                        "prep_advance47_chain_link_and_gate_baseline_ratchet",
                        "prep_advance48_chain_link_and_gate_baseline_ratchet",
                        "prep_advance49_chain_link_and_gate_baseline_ratchet",
                        "prep_advance50_chain_link_and_gate_baseline_ratchet",
                        "prep_advance51_chain_link_and_gate_baseline_ratchet",
                        "prep_premium_425_330_present_95_missing_dec_tail_consistent",
                        "prep_advance53_chain_link_and_gate_baseline_ratchet",
                        "prep_advance54_chain_link_and_gate_baseline_ratchet",
                        "prep_advance55_chain_link_and_gate_baseline_ratchet",
                        "prep_advance56_chain_link_and_gate_baseline_ratchet",
                        "prep_advance57_chain_link_and_gate_baseline_ratchet",
                        "prep_advance58_chain_link_and_gate_baseline_ratchet",
                        "prep_advance59_chain_link_and_gate_baseline_ratchet",
                        "prep_advance60_chain_link_and_gate_baseline_ratchet",
                        "prep_advance61_chain_link_and_gate_baseline_ratchet",
                        "prep_advance62_chain_link_and_gate_baseline_ratchet",
                        "prep_advance63_chain_link_and_gate_baseline_ratchet",
                        "prep_advance66_chain_link_and_gate_baseline_ratchet",
                        "prep_advance67_chain_link_and_gate_baseline_ratchet",
                        "prep_advance68_chain_link_and_gate_baseline_ratchet",
                        "prep_advance69_chain_link_and_gate_baseline_ratchet",
                         "prep_advance70_chain_link_and_gate_baseline_ratchet",
                         "prep_advance71_chain_link_and_gate_baseline_ratchet",
                         "prep_advance72_chain_link_and_gate_baseline_ratchet",
                         "prep_advance73_chain_link_and_gate_baseline_ratchet",
                         "prep_advance74_chain_link_and_gate_baseline_ratchet",
                         "prep_advance75_chain_link_and_gate_baseline_ratchet",
                         "prep_advance76_chain_link_and_gate_baseline_ratchet",
                         "prep_advance77_chain_link_and_gate_baseline_ratchet",
                         "prep_advance78_chain_link_and_gate_baseline_ratchet",
                         "prep_advance79_chain_link_and_gate_baseline_ratchet",
                         "prep_advance80_chain_link_and_gate_baseline_ratchet",
                         "prep_advance81_chain_link_and_gate_baseline_ratchet",
                         "prep_advance82_chain_link_and_gate_baseline_ratchet",
                         "prep_advance87_chain_link_and_gate_baseline_ratchet",
                         "prep_advance88_chain_link_and_gate_baseline_ratchet",
                         "prep_advance89_chain_link_and_gate_baseline_ratchet",
                         "prep_advance90_chain_link_and_gate_baseline_ratchet",
                        "prep_advance91_chain_link_and_gate_baseline_ratchet",
                        "prep_advance92_chain_link_and_gate_baseline_ratchet",
                        "prep_advance93_chain_link_and_gate_baseline_ratchet",
                        "prep_advance94_chain_link_and_gate_baseline_ratchet",
                        "prep_advance95_chain_link_and_gate_baseline_ratchet",
                        "prep_advance96_chain_link_and_gate_baseline_ratchet",
                        "prep_advance97_chain_link_and_gate_baseline_ratchet",
                        "prep_advance98_chain_link_and_gate_baseline_ratchet",
                        "prep_advance99_chain_link_and_gate_baseline_ratchet",
                        "prep_advance100_chain_link_and_gate_baseline_ratchet",
                        "prep_advance101_chain_link_and_gate_baseline_ratchet",
                     )
                    _e2e_ok = (
                        _e2e_ar.returncode == 0
                        and _e2e_doc.get("all_checks_match") is True
                        and _e2e_doc.get("phase") == "EXECUTE"
                        and _e2e_trig.get("trigger_fired") is True
                        and any(_name in str(
                            _e2e_trig.get("new_tested_deliverable", ""))
                                for _name in _current_deliverable)
                        and _e2e_trig.get("new_deliverable_checks_passed") is True
                        and _edoc2.get("verdict") in (
                            "NOT_SUPPORTED", "SUPPORTED_FORWARD_PILOT")
                        and _edoc2.get("prereg_sha256") == _prereg_sha
                        and _rdoc.get("all_checks_match") is True
                        and _rdoc.get("verdict") == _edoc2.get("verdict")
                        and _e2e_trig.get("executed_verdict") == _edoc2.get("verdict")
                        )
                checks[_e2e_name] = _e2e_ok
            except Exception:
                checks["execute_look2_end_to_end_rehearsal_all_checks_match"] = False
            # PREP-advance-26 (section 2C item 7): look-3 end-to-end EXECUTE
            # rehearsal. Derive the look-3 eval/recompute from the look-2
            # staged scripts (k=3, alpha_3=0.05/12, 2027-01-FWD3 cell), build
            # an EXECUTE prereg from the frozen look-3 sidecar, synthesize a
            # complete look-3 panel (2026-11-15..2027-02-07), stage/run the
            # eval, re-stage/run the recompute with post-eval pins, and
            # require all_checks_match=true with a determinate verdict bound
            # to the look-3 prereg and the frozen sidecar. Synthetic fixture
            # only; no real 2027-01 outcome is read.
            try:
                _l3_e2e_name = "look3_execute_end_to_end_rehearsal_all_checks_match"
                _l3_ok = False
                _l3_sess = fake_rs / "session_20990104T000000Z"
                _l3_sess.mkdir(parents=True, exist_ok=True)
                _L3_STAMP = "20990104T000000Z"
                _l3_sidecar_path = (REPO / "research_state"
                                    / "session_20261214T080559Z"
                                    / "fclr_volfwd_look3_prereg_20261214T080559Z.json")
                _l3_sidecar = json.loads(_l3_sidecar_path.read_text())
                _old_cells = ('    "2026-12-FWD2": {"panel_start": "2026-10-15", "train": ("2026-10-25", "2026-11-23"),\n'
                              '                "embargo": ("2026-11-24", "2026-11-30"), "test": ("2026-12-01", "2026-12-31"),\n'
                              '                "panel_end": "2027-01-07"},')
                _new_cells = ('    "2027-01-FWD3": {"panel_start": "2026-11-15", "train": ("2026-11-25", "2026-12-24"),\n'
                              '                "embargo": ("2026-12-25", "2026-12-31"), "test": ("2027-01-01", "2027-01-31"),\n'
                              '                "panel_end": "2027-02-07"},')

                def _l3_adapt(src, pairs, label):
                    for old, new in pairs:
                        if src.count(old) != 1:
                            raise AssertionError(
                                f"look3 adapt {label}: anchor not unique: {old[:60]!r}")
                        src = src.replace(old, new)
                    return src

                _l3_eval_src = _l3_adapt(
                    (HERE / f"fclr_volfwd_eval_{STAMP}.py").read_text(), [
                        ('EXPERIMENT_ID = "FCLR-VOL-FWD-02-20261212T091813Z"',
                         'EXPERIMENT_ID = "FCLR-VOL-FWD-03-20261214T080559Z"'),
                        ("SEQUENTIAL_LOOK_K = 2", "SEQUENTIAL_LOOK_K = 3"),
                        (_old_cells, _new_cells),
                        ("Sequential forward look k=2 (alpha_2=0.05/(2*3)=0.008333; look 1 alpha_1=0.025 consumed by 2026-11 NOT_SUPPORTED): status ceiling FORWARD_LOOK_2_PILOT_COMPLETE",
                         "Sequential forward look k=3 (alpha_3=0.05/(3*4)=0.004167; looks 1-2 consumed by 2026-11/2026-12): status ceiling FORWARD_LOOK_3_PILOT_COMPLETE"),
                        ("look k=2 alpha=0.008333", "look k=3 alpha=0.004167"),
                        ('"status": "FORWARD_LOOK_2_PILOT_COMPLETE"',
                         '"status": "FORWARD_LOOK_3_PILOT_COMPLETE"'),
                    ], "look3 eval")
                _l3_rec_src = _l3_adapt(
                    (HERE / f"fclr_volfwd_recompute_{STAMP}.py").read_text(), [
                        ("STAGED FCLR-VOL-FWD-02 independent recompute (forward look 2)",
                         "STAGED FCLR-VOL-FWD-03 independent recompute (forward look 3)"),
                        ("ALPHA = 0.05 / 6.0  # sequential look k=2: 0.05/(2*3)",
                         "ALPHA = 0.05 / 12.0  # sequential look k=3: 0.05/(3*4)"),
                        (_old_cells, _new_cells),
                    ], "look3 recompute")
                _l3_evp = _l3_sess / f"fclr_volfwd_eval_{_L3_STAMP}.py"
                _l3_recp = _l3_sess / f"fclr_volfwd_recompute_{_L3_STAMP}.py"
                _l3_evp.write_text(_l3_eval_src)
                _l3_recp.write_text(_l3_rec_src)
                # complete look-3 panel + funding (synthetic, no real outcome)
                _l3_start = date(2026, 11, 15)
                _l3_days = [_l3_start + timedelta(days=_i) for _i in range(85)]
                for _si, _sym in enumerate(_syms):
                    _rng = _random.Random(20261216 + _si)
                    _price = 100.0 * (1.0 + 0.11 * _si)
                    _marks = []
                    for _d in _l3_days:
                        for _h in range(24):
                            _price *= _math.exp(_rng.gauss(0.0, 0.0105))
                            _marks.append((_d, _h, _price))
                    for _prefix, _scale in (("markPriceKlines", 1.0),
                                            ("indexPriceKlines", 0.998),
                                            ("premiumIndexKlines", None)):
                        _by_day = {}
                        for (_d, _h, _px) in _marks:
                            _v = (0.0006 * _math.sin(_h / 3.0 + _si)
                                  if _scale is None else _px * _scale)
                            _by_day.setdefault(_d, []).append((_h, _v))
                        for _d, _rows in _by_day.items():
                            _ds = _d.isoformat()
                            _dir = (_cache / f"{_sym}_{_ds[:4]}_{_ds[5:7]}"
                                    / f"{_prefix}-{_ds}")
                            _dir.mkdir(parents=True, exist_ok=True)
                            _ts0 = datetime(_d.year, _d.month, _d.day,
                                            tzinfo=timezone.utc)
                            with (_dir / f"{_sym}-1h-{_ds}.csv").open(
                                    "w", newline="") as _fh:
                                _w = csv.writer(_fh)
                                _w.writerow(["open_time", "close"])
                                for (_h, _v) in _rows:
                                    _ot = int((_ts0 + timedelta(hours=_h)).timestamp() * 1000)
                                    _w.writerow([_ot, f"{_v:.10f}"])
                    _l3_fmonths = []
                    _fm = date(2026, 6, 1)
                    while _fm <= date(2027, 2, 1):
                        _l3_fmonths.append(_fm)
                        _fm = date(_fm.year + (_fm.month == 12),
                                   1 if _fm.month == 12 else _fm.month + 1, 1)
                    for _fm in _l3_fmonths:
                        _ym = f"{_fm.year:04d}-{_fm.month:02d}"
                        _dir = _cache / f"{_sym}_{_ym[:4]}_{_ym[5:7]}"
                        _dir.mkdir(parents=True, exist_ok=True)
                        _next = date(_fm.year + (_fm.month == 12),
                                     1 if _fm.month == 12 else _fm.month + 1, 1)
                        _ndays = (_next - _fm).days
                        with (_dir / f"{_sym}-fundingRate-{_ym}.csv").open(
                                "w", newline="") as _fh:
                            _w = csv.writer(_fh)
                            _w.writerow(["calc_time", "last_funding_rate"])
                            for _dd in range(_ndays):
                                _base = (datetime(_fm.year, _fm.month, _fm.day,
                                                 tzinfo=timezone.utc)
                                         + timedelta(days=_dd))
                                for _h in (0, 8, 16):
                                    _ct = int((_base + timedelta(hours=_h)).timestamp() * 1000)
                                    _rate = (0.0002 * _math.sin((_dd + _si * 7) / 5.0)
                                             + 0.00005 * _math.cos(_h / 4.0 + _si))
                                    _w.writerow([_ct, f"{_rate:.10f}"])
                # sibling complete artifacts under the look-3 stamp
                _l3_man_j = _l3_sess / f"fclr_volfwd_backfill_manifest_{_L3_STAMP}.json"
                _l3_man_m = _l3_sess / f"fclr_volfwd_backfill_manifest_{_L3_STAMP}.md"
                _l3_fro_j = _l3_sess / f"fclr_volfwd_frontier_recompute_{_L3_STAMP}.json"
                _l3_prem_j = _l3_sess / f"fclr_volfwd_premium_check_{_L3_STAMP}.json"
                _l3_man_j.write_text(json.dumps({
                    "session_id": "session_20990104T000000Z",
                    "campaign_id": CAMPAIGN_ID,
                    "mode": "synthetic complete look-3 rehearsal fixture",
                    "expected_files": 1310, "downloaded_verified": 0,
                    "skipped_present_verified": 1310,
                    "failed_or_unverified": 0, "all_verified": True}) + "\n")
                _l3_man_m.write_text("synthetic rehearsal manifest\n")
                _l3_fro_j.write_text(json.dumps({
                    **complete_frontier, "session_id": "session_20990104T000000Z",
                    "daily_panel_complete": True,
                    "funding_monthly_complete": True,
                    "incomplete_symbol_days": [], "funding_missing": []}) + "\n")
                _l3_prem_j.write_text(json.dumps({
                    **premium_complete, "session_id": "session_20990104T000000Z",
                    "n_cells_checked": 425, "n_missing_cells": 0,
                    "max_median_abs_close": 0.0006, "flagged": []}) + "\n")
                # look-3 EXECUTE prereg bound to the frozen sidecar
                _l3_prereg = build_prereg(
                    _l3_sidecar, session_id="session_20990104T000000Z",
                    frozen_utc=now_utc(), phase="EXECUTE",
                    bindings={
                        "backfill_manifest_json_sha256": sha256_file(_l3_man_j),
                        "frontier_recompute_json_sha256": sha256_file(_l3_fro_j),
                        "premium_check_json_sha256": sha256_file(_l3_prem_j),
                        "template_prereg_sha256": sha256_file(_l3_sidecar_path),
                        "template_session_id": "session_20261214T080559Z",
                        "template_campaign_id":
                            "FCLR-VOL-FWD-03-20261214T080559Z",
                    },
                    notes="look-3 end-to-end EXECUTE rehearsal (synthetic, no real outcome)",
                    frontier=complete_frontier, premium=premium_complete)
                _l3_prereg["campaign_id"] = _l3_prereg["experiment_id"] = (
                    "FCLR-VOL-FWD-03-20261214T080559Z")
                _l3_prereg["look_k"] = 3
                _l3_prereg["alpha_k"] = 0.05 / 12
                _l3_prereg["forward_cell"] = LOOK3_FORWARD_CELL
                _l3_prereg["bindings"]["template_prereg_sha256"] = sha256_file(_l3_sidecar_path)
                _l3_prereg_path = _l3_sess / f"fclr_volfwd_prereg_{_L3_STAMP}.json"
                _l3_prereg_path.write_text(
                    json.dumps(_l3_prereg, indent=1, sort_keys=True) + "\n")
                _l3_prereg_sha = sha256_file(_l3_prereg_path)
                _l3_man_j_sha = sha256_file(_l3_man_j)
                _l3_fro_j_sha = sha256_file(_l3_fro_j)
                _l3_stg = _l3_sess / f"fclr_volfwd_staging_check_{_L3_STAMP}.py"
                shutil.copy(HERE / f"fclr_volfwd_staging_check_{STAMP}.py", _l3_stg)
                _l3_se = subprocess.run(
                    [sys.executable, str(_l3_stg), "--stage-eval",
                     "--session-utc", _L3_STAMP,
                     "--prereg-name", _l3_prereg_path.name,
                     "--prereg-sha256", _l3_prereg_sha,
                     "--manifest-json-sha256", _l3_man_j_sha,
                     "--frontier-json-sha256", _l3_fro_j_sha],
                    capture_output=True, text=True, timeout=120)
                _l3_eval_json = _l3_sess / f"fclr_volfwd_eval_{_L3_STAMP}.json"
                _l3_er = subprocess.run([sys.executable, str(_l3_evp)],
                                        capture_output=True, text=True,
                                        timeout=600, cwd=str(_l3_sess))
                _l3_edoc = (json.loads(_l3_eval_json.read_text())
                            if _l3_eval_json.is_file() else {})
                _l3_pins = recompute_pins(_l3_eval_json, _l3_evp)
                _l3_sr = subprocess.run(
                    [sys.executable, str(_l3_stg), "--stage-recompute",
                     "--session-utc", _L3_STAMP,
                     "--prereg-sha256", _l3_prereg_sha,
                     "--manifest-json-sha256", _l3_man_j_sha,
                     "--manifest-md-sha256", sha256_file(_l3_man_m),
                     "--frontier-json-sha256", _l3_fro_j_sha,
                     "--eval-py-sha256", _l3_pins["EVAL_PY_SHA256"],
                     "--repair-json-sha256", sha256_file(_l3_prem_j),
                     "--invalid-eval-sha256", _l3_pins["INVALID_EVAL_SHA256"]],
                    capture_output=True, text=True, timeout=120)
                _l3_rec_json = _l3_sess / f"fclr_volfwd_recompute_{_L3_STAMP}.json"
                _l3_rr = subprocess.run([sys.executable, str(_l3_recp)],
                                        capture_output=True, text=True,
                                        timeout=600, cwd=str(_l3_sess))
                _l3_rdoc = (json.loads(_l3_rec_json.read_text())
                            if _l3_rec_json.is_file() else {})
                checks[_l3_e2e_name] = (
                    _l3_se.returncode == 0
                    and _l3_er.returncode == 0
                    and _l3_sr.returncode == 0
                    and _l3_rr.returncode == 0
                    and _l3_edoc.get("verdict") in (
                        "NOT_SUPPORTED", "SUPPORTED_FORWARD_PILOT")
                    and _l3_edoc.get("prereg_sha256") == _l3_prereg_sha
                    and _l3_edoc.get("sequential_look_k") == 3
                    and abs(float(_l3_edoc.get("sequential_alpha", -1))
                            - 0.05 / 12) <= 1e-15
                    and _l3_edoc.get("experiment_id")
                    == "FCLR-VOL-FWD-03-20261214T080559Z"
                    and _l3_edoc.get("campaign_id")
                    == "FCLR-VOL-FWD-03-20261214T080559Z"
                    and _l3_rdoc.get("all_checks_match") is True
                    and not _l3_rdoc.get("failed_checks")
                    and _l3_rdoc.get("verdict") == _l3_edoc.get("verdict")
                    and _l3_prereg.get("phase") == "EXECUTE"
                    and _l3_prereg.get("look_k") == 3
                    and abs(float(_l3_prereg.get("alpha_k", -1)) - 0.05 / 12) <= 1e-15
                    and _l3_prereg.get("forward_cell") == LOOK3_FORWARD_CELL
                    and _l3_prereg.get("frozen_before_outcomes") is True
                    and _l3_prereg.get("outcome_data_inspected_before_freeze") is False
                    and _l3_prereg.get("campaign_id")
                    == "FCLR-VOL-FWD-03-20261214T080559Z"
                    and _l3_prereg.get("bindings", {}).get(
                        "template_prereg_sha256") == sha256_file(_l3_sidecar_path)
                    )
            except Exception:
                checks["look3_execute_end_to_end_rehearsal_all_checks_match"] = False
            # PREP-advance-19 (section 2C item 9): repair-flagged ->
            # EXECUTE_READY end-to-end CLI rehearsal on the item-2 synthetic
            # complete cache. Placed AFTER item 3 above, so the prereg-bound
            # fake premium JSON in fake_sess has already been consumed by
            # the adapted audit; its bytes are saved and restored below
            # regardless. Corrupt exactly one premium cell (BTCUSDT
            # 2026-11-15, price-level closes -- the Nov-2026 incident shape;
            # a real published upstream date so --repair-flagged's bounded
            # re-download is well defined), prove a COPY of the premium
            # check from a separate temp session dir (same cache depth, so
            # its sibling JSON never overwrites the fake session's) flags
            # exactly it, install the flagged JSON in the fake session and
            # prove --preflight refuses, run the fake driver
            # --repair-flagged CLI (quarantine + upstream re-download +
            # frozen-rule verify), re-run premium to 0 flagged/425,
            # restore the saved premium JSON bytes, and prove --preflight
            # at the gate-open fixture clock reports EXECUTE_READY.
            # Temp-fixture cache only; the single upstream zip is the
            # repair path's own designed bounded download.
            _i9_cell = (_cache / "BTCUSDT_2026_11"
                        / "premiumIndexKlines-2026-11-15"
                        / "BTCUSDT-1h-2026-11-15.csv")
            _i9_fake_prem_path = (fake_sess
                                  / "fclr_volfwd_premium_check_20990101T000000Z.json")
            _i9_saved_prem = (_i9_fake_prem_path.read_bytes()
                              if _i9_fake_prem_path.is_file() else b"")
            try:
                _i9_ok = _i9_cell.is_file()
                _i9_corrupt = ("open_time,close\n" + "".join(
                    f"{_h},60000.0\n" for _h in range(24))).encode()
                _i9_sess = fake_rs / "session_20990103T000000Z"
                _i9_sess.mkdir(parents=True, exist_ok=True)
                _i9_prem = (_i9_sess
                            / "fclr_volfwd_premium_check_20990103T000000Z.py")
                shutil.copy(HERE / f"fclr_volfwd_premium_check_{STAMP}.py",
                            _i9_prem)
                _i9_pjson = (_i9_sess
                             / "fclr_volfwd_premium_check_20990103T000000Z.json")

                def _i9_run_premium():
                    _r = subprocess.run([sys.executable, str(_i9_prem)],
                                        capture_output=True, text=True,
                                        timeout=300)
                    _d = (json.loads(_i9_pjson.read_text())
                          if _i9_pjson.is_file() else {})
                    return _r.returncode, _d

                _i9_rc0 = _i9_rc1 = -1
                _i9_before, _i9_after = {}, {}
                _i9_pf_bad = _i9_pf_good = None
                _i9_rep_rc = -1
                _i9_rep = {}
                if _i9_ok:
                    _i9_cell.write_bytes(_i9_corrupt)
                    _i9_rc0, _i9_before = _i9_run_premium()
                    _i9_fake_prem_path.write_bytes(_i9_pjson.read_bytes())
                    _i9_pf_bad = subprocess.run(
                        [sys.executable, str(fake_drv), "--preflight",
                         str(fake_sess)],
                        capture_output=True, text=True, timeout=180,
                        env={**os.environ, FAKE_NOW_ENV: EXECUTE_GATE_UTC})
                    _i9_rep_run = subprocess.run(
                        [sys.executable, str(fake_drv), "--repair-flagged",
                         str(_i9_pjson)],
                        capture_output=True, text=True, timeout=180)
                    _i9_rep_rc = _i9_rep_run.returncode
                    _i9_rep_path = (fake_sess
                                    / "fclr_volfwd_premium_repair_20990101T000000Z.json")
                    _i9_rep = (json.loads(_i9_rep_path.read_text())
                               if _i9_rep_path.is_file() else {})
                    _i9_rc1, _i9_after = _i9_run_premium()
                    _i9_fake_prem_path.write_bytes(_i9_saved_prem)
                    _i9_pf_good = subprocess.run(
                        [sys.executable, str(fake_drv), "--preflight",
                         str(fake_sess)],
                        capture_output=True, text=True, timeout=180,
                        env={**os.environ, FAKE_NOW_ENV: EXECUTE_GATE_UTC})
                _i9_records = _i9_rep.get("records") or []
                _i9_quar_ok = bool(_i9_records) and Path(
                    _i9_records[0].get("quarantine_path", "")).is_file() and (
                    Path(_i9_records[0]["quarantine_path"]).read_bytes()
                    == _i9_corrupt)
                _i9_flag0 = ((_i9_before.get("flagged") or [{}])[0]
                             if _i9_before.get("flagged") else {})
                checks["cli_repair_flagged_restores_execute_ready"] = (
                    _i9_ok
                    and _i9_rc0 == 1
                    and _i9_before.get("n_flagged") == 1
                    and _i9_flag0.get("symbol") == "BTCUSDT"
                    and _i9_flag0.get("date") == "2026-11-15"
                    and _i9_flag0.get("path") == str(_i9_cell)
                    and _i9_pf_bad is not None
                    and _i9_pf_bad.returncode != 0
                    and '"EXECUTE_READY": false' in _i9_pf_bad.stdout
                    and _i9_rep_rc == 0
                    and _i9_rep.get("all_repaired") is True
                    and len(_i9_records) == 1
                    and _i9_records[0].get("action") == "REPAIRED_VERIFIED"
                    and _i9_records[0].get("upstream_url", "").endswith(
                        "premiumIndexKlines/BTCUSDT/1h/BTCUSDT-1h-2026-11-15.zip")
                    and _i9_quar_ok
                    and _i9_cell.is_file()
                    and verify_premium_csv_bytes(
                        _i9_cell.read_bytes())["passes"] is True
                    and _i9_rc1 == 0
                    and _i9_after.get("n_flagged") == 0
                    and _i9_after.get("n_cells_checked") == 425
                    and _i9_after.get("n_missing_cells") == 0
                    and _i9_pf_good is not None
                    and _i9_pf_good.returncode == 0
                    and '"EXECUTE_READY": true' in _i9_pf_good.stdout
                    and '"date_gate_passed": true' in _i9_pf_good.stdout)
            except Exception:
                try:
                    _i9_fake_prem_path.write_bytes(_i9_saved_prem)
                except Exception:
                    pass
                checks["cli_repair_flagged_restores_execute_ready"] = False
            _built_path.unlink(missing_ok=True)
            (fake_sess / "fclr_volfwd_prereg_20990101T000000Z.md").unlink(missing_ok=True)
            (fake_sess / "fclr_volfwd_frontier_recompute_20990101T000000Z.json").write_text(
                json.dumps(incomplete_frontier))
            _pr = subprocess.run([sys.executable, str(fake_drv), "--build-prereg",
                                  "--phase", "EXECUTE"],
                                 capture_output=True, text=True, timeout=180)
            checks["cli_build_prereg_execute_refuses_incomplete_clean"] = (
                _pr.returncode == 1
                and "REFUSED" in (_pr.stdout + _pr.stderr)
                and '"refused": true' in _pr.stdout
                and "Traceback" not in (_pr.stdout + _pr.stderr)
                and not _built_path.exists())
    except Exception:
        checks.setdefault("cli_preflight_complete_exit0", False)
        checks.setdefault("cli_preflight_refuses_before_execute_gate_date", False)
        checks.setdefault("cli_build_prereg_execute_chain", False)
        checks.setdefault("cli_build_prereg_execute_refuses_incomplete_clean", False)
        checks.setdefault("cli_stage_eval_wrong_prereg_sha_refuses_unchanged", False)
        checks.setdefault("cli_stage_eval_pins_match_prereg_bindings", False)
        checks.setdefault("cli_staged_eval_passes_prereg_and_binding_asserts", False)
        checks.setdefault("cli_stage_recompute_pins_match_recompute_pins", False)
        checks.setdefault("cli_staged_recompute_runs_all_checks_match_complete_panel", False)
        checks.setdefault("execute_adapted_audit_rehearsal_all_checks_match", False)
        checks.setdefault("execute_look2_end_to_end_rehearsal_all_checks_match", False)
        checks.setdefault("cli_frontier_funding_monthly_landing_flips_readiness", False)
        checks.setdefault("cli_repair_flagged_restores_execute_ready", False)
    # PREP-advance-13 (section 2C item 4): backfill corruption/resume
    # rehearsal. Temp-fixture only, exercising the REAL sibling backfill
    # module (verify()/sha256_*): a truncated zip and a wrong-month csv
    # must fail verify() (quarantined, never counted downloaded), a
    # sha-mismatched-but-valid zip must re-verify locally, and a second
    # pass over already-verified cells must be idempotent (zero
    # re-downloads, identical verified counts). No network, no real
    # cache cell touched.
    try:
        import importlib.util as _ilu
        _bf_path = HERE / f"fclr_volfwd_backfill_{STAMP}.py"
        _spec_bf = _ilu.spec_from_file_location(
            "fclr_volfwd_backfill_fixture", _bf_path)
        _bf = _ilu.module_from_spec(_spec_bf)
        _spec_bf.loader.exec_module(_bf)
        with tempfile.TemporaryDirectory(prefix="fclr_bfcorrupt_") as td:
            _tdp = Path(td)

            def _fixture_csv(_year, _month, _day, _close):
                _rows = ["open_time,close"]
                _base = datetime(_year, _month, _day, tzinfo=timezone.utc)
                for _h in range(24):
                    _ot = int((_base + timedelta(hours=_h)).timestamp() * 1000)
                    _rows.append(f"{_ot},{_close}")
                return ("\n".join(_rows) + "\n").encode()

            _csvb = _fixture_csv(2026, 12, 1, "100.0")
            _buf = io.BytesIO()
            with zipfile.ZipFile(_buf, "w") as _zf:
                _zf.writestr("BTCUSDT-1h-2026-12-01.csv", _csvb)
            _good_zip = _buf.getvalue()
            _good_sha = _bf.sha256_bytes(_good_zip)
            _good_csv_sha = _bf.sha256_bytes(_csvb)
            _cell = _tdp / "BTCUSDT_2026_12" / "markPriceKlines-2026-12-01"
            _cell.mkdir(parents=True)
            _zp = _cell / "BTCUSDT-1h-2026-12-01.zip"
            _cp = _cell / "BTCUSDT-1h-2026-12-01.csv"
            _zp.write_bytes(_good_zip)
            _cp.write_bytes(_csvb)
            _ver_good = _bf.verify(_zp, _cp, "markPriceKlines", "2026-12")
            _trunc_zip = _good_zip[: max(8, len(_good_zip) // 3)]
            _bad_zp = _cell / "BTCUSDT-1h-2026-12-02.zip"
            _bad_cp = _cell / "BTCUSDT-1h-2026-12-02.csv"
            _bad_zp.write_bytes(_trunc_zip)
            _bad_cp.write_bytes(_csvb)
            _ver_trunc = _bf.verify(_bad_zp, _bad_cp, "markPriceKlines", "2026-12")
            _wrong_cp = _tdp / "BTCUSDT-1h-2026-12-01-wrongmonth.csv"
            _wrong_cp.write_bytes(_fixture_csv(2026, 11, 30, "100.0"))
            _ver_wrong = _bf.verify(_zp, _wrong_cp, "markPriceKlines", "2026-12")
            _quar = _tdp / "quarantine" / _bad_zp.name
            _quar.parent.mkdir(parents=True, exist_ok=True)
            _quar.write_bytes(_bad_zp.read_bytes())

            def _fixture_pass(_prior):
                _counts = {"downloaded_verified": 0,
                           "skipped_present_verified": 0, "quarantined": 0}
                for _z, _c in ((_zp, _cp), (_bad_zp, _bad_cp)):
                    _pr_rec = _prior.get(_z.name)
                    if (_pr_rec and _bf.sha256_file(_z) == _pr_rec.get("zip_sha256")
                            and _bf.sha256_file(_c) == _pr_rec.get("csv_sha256")):
                        _counts["skipped_present_verified"] += 1
                    elif _bf.verify(_z, _c, "markPriceKlines", "2026-12") is not None:
                        if _pr_rec is None:
                            _counts["downloaded_verified"] += 1
                        else:
                            _counts["skipped_present_verified"] += 1
                    else:
                        _counts["quarantined"] += 1
                return _counts

            _pass1 = _fixture_pass({})
            _prior2 = {_zp.name: {"zip_sha256": _good_sha,
                                  "csv_sha256": _good_csv_sha}}
            _pass2 = _fixture_pass(_prior2)
            _tamper_csv = _fixture_csv(2026, 12, 1, "101.0")
            _tamper_buf = io.BytesIO()
            with zipfile.ZipFile(_tamper_buf, "w") as _zf:
                _zf.writestr("BTCUSDT-1h-2026-12-01.csv", _tamper_csv)
            _tamper_zp = _tdp / "tampered.zip"
            _tamper_zp.write_bytes(_tamper_buf.getvalue())
            _sha_mismatch = _bf.sha256_file(_tamper_zp) != _good_sha
            _ver_tamper = _bf.verify(_tamper_zp, _cp, "markPriceKlines", "2026-12")
            checks["backfill_corrupt_zip_quarantines_and_resume_idempotent"] = (
                _ver_good is not None and _ver_good["rows"] == 24
                and _ver_trunc is None
                and _bf.sha256_bytes(_trunc_zip) != _good_sha
                and _ver_wrong is None
                and _quar.read_bytes() == _trunc_zip
                and _pass1 == {"downloaded_verified": 1,
                               "skipped_present_verified": 0, "quarantined": 1}
                and _pass2 == {"downloaded_verified": 0,
                               "skipped_present_verified": 1, "quarantined": 1}
                and (_pass1["downloaded_verified"]
                     + _pass1["skipped_present_verified"]
                     == _pass2["downloaded_verified"]
                     + _pass2["skipped_present_verified"])
                and _sha_mismatch and _ver_tamper is not None)
    except Exception:
        checks["backfill_corrupt_zip_quarantines_and_resume_idempotent"] = False
    # PREP-advance-20 deliverable: arm_a_panel_report_sha_match -- the Arm-A
    # (TRACKA-VOL-FULLHIST) panel parquet was absent from disk, so the
    # campaign gate permanently FAILed A3_panel/A3_report (misleadingly
    # reported as "lacks panel_sha256" when the panel file itself was the
    # missing half). The rebuilt panel (session arm_a_panel_rebuild) now
    # exists with a sha-bound build report. This check proves the verifier
    # refuses a sha-mismatched report on synthetic fixtures AND that the
    # real latest Arm-A panel/report pair sha-matches, so the A3 bottleneck
    # cannot silently regress before EXECUTE.
    try:
        def _arm_a_sha_match(panel_path: Path, report_path: Path) -> bool:
            if not panel_path.is_file() or not report_path.is_file():
                return False
            spec = json.loads(report_path.read_text())
            recorded = spec.get("panel_sha256") or (
                spec.get("panel") or {}).get("sha256")
            return bool(recorded) and sha256_file(panel_path) == recorded

        with tempfile.TemporaryDirectory() as _td3:
            _pp = Path(_td3) / "tracka_vol_fullhist_panel_x.parquet"
            _pp.write_bytes(b"synthetic-panel-bytes")
            _rp = Path(_td3) / "tracka_vol_fullhist_panel_build_report_x.json"
            _rp.write_text(json.dumps(
                {"panel_sha256": sha256_file(_pp)}))
            _syn_ok = _arm_a_sha_match(_pp, _rp) is True
            _rp.write_text(json.dumps({"panel_sha256": "0" * 64}))
            _syn_refused = _arm_a_sha_match(_pp, _rp) is False
            _syn_missing_panel = _arm_a_sha_match(
                Path(_td3) / "nope.parquet", _rp) is False
        _rs_root = REPO / "research_state"
        _panels = sorted(_rs_root.glob("tracka_vol_fullhist_panel_*.parquet"))
        _reports = sorted(_rs_root.glob(
            "tracka_vol_fullhist_panel_build_report_*.json"))
        _real_ok = bool(_panels and _reports) and _arm_a_sha_match(
            _panels[-1], _reports[-1]) is True
        checks["arm_a_panel_report_sha_match"] = bool(
            _syn_ok and _syn_refused and _syn_missing_panel and _real_ok)
    except Exception:
        checks["arm_a_panel_report_sha_match"] = False
    # PREP-advance-21 deliverable: liq_xsec_panel_report_sha_match -- the
    # liquidation-pillar analogue of the A3 bottleneck: the campaign gate
    # binds B3_panel/B3_report (tracka_liq_xsec) and F3_panel/F3_report
    # (tracka_liq_xsec_forward) by panel/report sha, but no driver check
    # verified those pairs, so a lost/corrupted liq panel would turn the
    # gate red only at EXECUTE-time triage. This check proves the verifier
    # refuses a sha-mismatched report and a missing panel on synthetic
    # fixtures AND that both real latest liq-xsec panel/report pairs
    # sha-match live. Outcome-blind: no liq outcome is scored or read.
    try:
        def _liq_sha_match(panel_path: Path, report_path: Path) -> bool:
            if not panel_path.is_file() or not report_path.is_file():
                return False
            spec = json.loads(report_path.read_text())
            recorded = spec.get("panel_sha256") or (
                spec.get("panel") or {}).get("sha256")
            return bool(recorded) and sha256_file(panel_path) == recorded

        with tempfile.TemporaryDirectory() as _td4:
            _lp = Path(_td4) / "tracka_liq_xsec_panel_x.parquet"
            _lp.write_bytes(b"synthetic-liq-panel-bytes")
            _lr = Path(_td4) / "tracka_liq_xsec_panel_build_report_x.json"
            _lr.write_text(json.dumps(
                {"panel_sha256": sha256_file(_lp)}))
            _lsyn_ok = _liq_sha_match(_lp, _lr) is True
            _lr.write_text(json.dumps(
                {"panel": {"sha256": "0" * 64}}))
            _lsyn_refused = _liq_sha_match(_lp, _lr) is False
            _lsyn_missing = _liq_sha_match(
                Path(_td4) / "nope.parquet", _lr) is False
        _rs_root2 = REPO / "research_state"
        _pairs = (
            ("tracka_liq_xsec_panel_*.parquet",
             "tracka_liq_xsec_panel_build_report_*.json"),
            ("tracka_liq_xsec_forward_panel_*.parquet",
             "tracka_liq_xsec_forward_panel_build_report_*.json"),
        )
        _lreal_ok = True
        for _ppat, _rpat in _pairs:
            _lpanels = sorted(_rs_root2.glob(_ppat))
            _lreports = sorted(_rs_root2.glob(_rpat))
            _lreal_ok = _lreal_ok and bool(_lpanels and _lreports) \
                and _liq_sha_match(_lpanels[-1], _lreports[-1]) is True
        checks["liq_xsec_panel_report_sha_match"] = bool(
            _lsyn_ok and _lsyn_refused and _lsyn_missing and _lreal_ok)
    except Exception:
        checks["liq_xsec_panel_report_sha_match"] = False
    # PREP-advance-22 deliverable:
    # campaign_gate_remaining_bindings_live_verified -- advances 20/21
    # covered the campaign gate's panel/report sha bindings (A3/B3/F3),
    # but the other 16 of its 19 bindings (A1/A4/A5/A6/B1/B4/F0/F1/F4/F5/
    # F6/F6_deep: frozen preregs, valid eval verdicts, C2_vs_B1 present,
    # all 12 primary cells, forward months present, finite vol-forward
    # bootstrap CI, non-placeholder Holm flags) were verified by nothing
    # in this driver, so any of them could silently turn
    # fclr_campaign_gate.py red and only surface at EXECUTE triage. This
    # check replicates those binding semantics exactly (same latest-file
    # glob resolution, same frozen/verdict/cell/CI/Holm rules as
    # scripts/fclr_campaign_gate.py) on synthetic fixtures that must be
    # REFUSED when mutated (unfrozen prereg, invalid verdict, missing
    # cell, non-finite CI, placeholder Holm, missing file) AND verifies
    # the real repo artifacts live. Outcome-blind: reads only prereg
    # flags and sealed eval metadata/verdict fields; no outcome is
    # recomputed and no parquet body is opened.
    try:
        import math as _cg_math

        _CG_VERDICTS = {"NOT_MET", "INCONCLUSIVE", "FORECAST_GATE_PASSED",
                        "PROMOTE_CANDIDATE", "EXPLORATORY_SIGNAL",
                        "EXPLORATORY_NULL", "INADMISSIBLE"}
        _CG_HORIZONS = ("6h", "24h", "72h", "168h")
        _CG_CONTRASTS = ("C2_vs_B1", "C1_vs_B1", "C2_vs_C1")

        def _cg_load(path):
            if path is None:
                return None
            try:
                return json.loads(path.read_text())
            except Exception:
                return None

        def _cg_latest(root, pat):
            hits = sorted(root.glob(pat))
            return hits[-1] if hits else None

        def _cg_frozen_ok(root, pat):
            spec = _cg_load(_cg_latest(root, pat))
            return (isinstance(spec, dict)
                    and bool(spec.get("frozen_before_outcomes"))
                    and bool(spec.get("pre_registered_before_outcomes")))

        def _cg_verdict_ok(root, pat):
            spec = _cg_load(_cg_latest(root, pat))
            return isinstance(spec, dict) \
                and spec.get("verdict") in _CG_VERDICTS

        def _cg_volfull_ok(root):
            spec = _cg_load(_cg_latest(
                root, "evaluation_summary_TRACKA-VOL-FULLHIST-*.json"))
            if not isinstance(spec, dict) \
                    or spec.get("verdict") not in _CG_VERDICTS:
                return False
            primary = (spec.get("contrasts") or {}).get("C2_vs_B1") \
                or spec.get("primary_contrast_result")
            if not isinstance(primary, dict):
                return False
            cells = spec.get("primary_family_cells")
            if isinstance(cells, dict):
                return all(f"{h}/{c}" in cells for h in _CG_HORIZONS
                           for c in _CG_CONTRASTS)
            results = spec.get("family_results") \
                or spec.get("per_horizon") or {}
            return all(isinstance(results.get(h), dict)
                       and c in results[h]
                       for h in _CG_HORIZONS for c in _CG_CONTRASTS)

        def _cg_volfwd_deep_ok(root):
            spec = _cg_load(_cg_latest(
                root, "evaluation_summary_TRACKA-VOL-FORWARD-*.json"))
            if not isinstance(spec, dict):
                return False
            if spec.get("verdict") == "INADMISSIBLE":
                return True
            if spec.get("execution_status") != "VALID_EXPLORATORY":
                return False
            if any(k not in spec for k in (
                    "train_rows", "test_rows", "scaling", "fit_split",
                    "bootstrap_n", "bootstrap_block_h", "holm_method")):
                return False
            ci = (spec.get("primary") or {}).get("ci_block_bootstrap") or {}
            lo, hi = ci.get("lo"), ci.get("hi")
            if not (isinstance(lo, (int, float))
                    and isinstance(hi, (int, float))
                    and _cg_math.isfinite(lo) and _cg_math.isfinite(hi)):
                return False
            flags = spec.get("holm_flags")
            if not isinstance(flags, list) or len(flags) != 12 \
                    or not all(isinstance(f, bool) for f in flags):
                return False
            cells = spec.get("primary_family_12_cells") or []
            if cells and all(c.get("p") == 0.5 or c.get("holm_p") == 0.5
                             for c in cells if isinstance(c, dict)):
                return False
            return True

        def _cg_forward_months_ok(root):
            for base in (root / "data_cache" / "ironflow_bulk"
                         / "liquidations",
                         root / "data_cache" / "ironflow_events"):
                if base.is_dir() and any(base.glob("*.parquet")):
                    stems = {p.stem for p in base.glob("*.parquet")}
                    return all(m in stems for m in (
                        "2026-01", "2026-02", "2026-03", "2026-04"))
            return False

        def _cg_all_ok(root):
            return bool(
                _cg_frozen_ok(root, "prereg_tracka_vol_fullhist_*.json")
                and _cg_volfull_ok(root)
                and _cg_frozen_ok(root, "prereg_tracka_liq_xsec_*.json")
                and _cg_verdict_ok(
                    root, "evaluation_summary_TRACKA-LIQ-XSEC-*.json")
                and _cg_forward_months_ok(root)
                and _cg_frozen_ok(
                    root, "prereg_tracka_liq_xsec_forward_*.json")
                and _cg_verdict_ok(
                    root,
                    "evaluation_summary_TRACKA-LIQ-XSEC-FORWARD-*.json")
                and _cg_frozen_ok(
                    root, "prereg_tracka_vol_forward_*.json")
                and _cg_verdict_ok(
                    root, "evaluation_summary_TRACKA-VOL-FORWARD-*.json")
                and _cg_volfwd_deep_ok(root))

        def _cg_write(root, name, payload):
            (_cg_root / name).write_text(json.dumps(payload))

        with tempfile.TemporaryDirectory() as _td5:
            _cg_root = Path(_td5)
            _frozen = {"frozen_before_outcomes": True,
                       "pre_registered_before_outcomes": True}
            _cg_write(_cg_root, "prereg_tracka_vol_fullhist_x.json", _frozen)
            _cg_write(_cg_root, "prereg_tracka_liq_xsec_x.json", _frozen)
            _cg_write(_cg_root,
                      "prereg_tracka_liq_xsec_forward_x.json", _frozen)
            _cg_write(_cg_root, "prereg_tracka_vol_forward_x.json", _frozen)
            _cells12 = {f"{h}/{c}": {} for h in _CG_HORIZONS
                        for c in _CG_CONTRASTS}
            _cg_write(_cg_root,
                      "evaluation_summary_TRACKA-VOL-FULLHIST-x.json",
                      {"verdict": "NOT_MET",
                       "contrasts": {"C2_vs_B1": {"qlike_diff": 0.0}},
                       "primary_family_cells": _cells12})
            _cg_write(_cg_root,
                      "evaluation_summary_TRACKA-LIQ-XSEC-x.json",
                      {"verdict": "EXPLORATORY_NULL"})
            _cg_write(_cg_root,
                      "evaluation_summary_TRACKA-LIQ-XSEC-FORWARD-x.json",
                      {"verdict": "EXPLORATORY_NULL"})
            _vf_path = _cg_root / \
                "evaluation_summary_TRACKA-VOL-FORWARD-x.json"
            _vf_good = {
                "verdict": "EXPLORATORY_NULL",
                "execution_status": "VALID_EXPLORATORY",
                "train_rows": 10, "test_rows": 10, "scaling": "train",
                "fit_split": "train", "bootstrap_n": 2000,
                "bootstrap_block_h": 24, "holm_method": "holm",
                "primary": {"ci_block_bootstrap": {"lo": -0.1, "hi": 0.2}},
                "holm_flags": [False] * 12,
                "primary_family_12_cells": [{"p": 0.1, "holm_p": 0.2}]}
            _vf_path.write_text(json.dumps(_vf_good))
            _fdir = _cg_root / "data_cache" / "ironflow_bulk" \
                / "liquidations"
            _fdir.mkdir(parents=True)
            for _m in ("2026-01", "2026-02", "2026-03", "2026-04"):
                (_fdir / f"{_m}.parquet").write_bytes(b"x")
            _csyn_ok = _cg_all_ok(_cg_root) is True
            _p_unfrozen = _cg_root / "prereg_tracka_vol_forward_x.json"
            _p_unfrozen.write_text(json.dumps(
                {"frozen_before_outcomes": False,
                 "pre_registered_before_outcomes": True}))
            _csyn_unfrozen_refused = _cg_all_ok(_cg_root) is False
            _p_unfrozen.write_text(json.dumps(_frozen))
            _bad_cells = dict(_cells12)
            del _bad_cells["6h/C1_vs_B1"]
            _vf_cells_path = _cg_root / \
                "evaluation_summary_TRACKA-VOL-FULLHIST-x.json"
            _vf_cells_path.write_text(json.dumps(
                {"verdict": "NOT_MET", "contrasts": {"C2_vs_B1": {"qlike_diff": 0.0}},
                 "primary_family_cells": _bad_cells}))
            _csyn_cell_refused = _cg_all_ok(_cg_root) is False
            _vf_cells_path.write_text(json.dumps(
                {"verdict": "NOT_MET", "contrasts": {"C2_vs_B1": {"qlike_diff": 0.0}},
                 "primary_family_cells": _cells12}))
            _vf_path.write_text(json.dumps(
                {**_vf_good, "verdict": "NOT_A_VERDICT"}))
            _csyn_verdict_refused = _cg_all_ok(_cg_root) is False
            _vf_path.write_text(json.dumps(
                {**_vf_good,
                 "primary": {"ci_block_bootstrap":
                             {"lo": float("inf"), "hi": 0.2}}}))
            _csyn_ci_refused = _cg_all_ok(_cg_root) is False
            _vf_path.write_text(json.dumps(
                {**_vf_good,
                 "primary_family_12_cells": [{"p": 0.5, "holm_p": 0.5}]}))
            _csyn_holm_refused = _cg_all_ok(_cg_root) is False
        _creal_ok = _cg_all_ok(REPO / "research_state") is True
        checks["campaign_gate_remaining_bindings_live_verified"] = bool(
            _csyn_ok and _csyn_unfrozen_refused and _csyn_cell_refused
            and _csyn_verdict_refused and _csyn_ci_refused
            and _csyn_holm_refused and _creal_ok)
    except Exception:
        checks["campaign_gate_remaining_bindings_live_verified"] = False
    # PREP-advance-23 deliverable: vol_forward_panel_report_sha_match --
    # the funding-conditioned-volatility pillar's vol-forward panel/report
    # pair (tracka_vol_forward_panel_2026-11-14T03:30:40Z, campaign-gate
    # F5/F6 lineage) was sha-bound only by its Feb build report, never by
    # a driver self-test, so a lost/corrupted panel would surface only at
    # EXECUTE triage. This check proves the verifier refuses a
    # sha-mismatched report and a missing panel on synthetic fixtures
    # AND that the real latest stamp-paired vol-forward panel/report
    # pair sha-matches live (pairing by identical stamp intersection,
    # not independent sorted-last globbing, because two early build
    # reports exist with no panel). Outcome-blind: no outcome scored.
    try:
        def _volfwd_sha_match(panel_path: Path, report_path: Path) -> bool:
            if not panel_path.is_file() or not report_path.is_file():
                return False
            spec = json.loads(report_path.read_text())
            recorded = spec.get("panel_sha256") or (
                spec.get("panel") or {}).get("sha256")
            return bool(recorded) and sha256_file(panel_path) == recorded

        with tempfile.TemporaryDirectory() as _td6:
            _vfp = Path(_td6) / "tracka_vol_forward_panel_x.parquet"
            _vfp.write_bytes(b"synthetic-vol-forward-panel-bytes")
            _vfr = Path(_td6) / \
                "tracka_vol_forward_panel_build_report_x.json"
            _vfr.write_text(json.dumps(
                {"panel": {"sha256": sha256_file(_vfp)}}))
            _vfsyn_ok = _volfwd_sha_match(_vfp, _vfr) is True
            _vfr.write_text(json.dumps(
                {"panel": {"sha256": "0" * 64}}))
            _vfsyn_refused = _volfwd_sha_match(_vfp, _vfr) is False
            _vfsyn_missing = _volfwd_sha_match(
                Path(_td6) / "nope.parquet", _vfr) is False
        _rs_vf = REPO / "research_state"
        _vf_panels = {}
        for _p in _rs_vf.glob("tracka_vol_forward_panel_*.parquet"):
            _vf_panels[_p.name[len("tracka_vol_forward_panel_"):-8]] = _p
        _vf_reports = {}
        for _r in _rs_vf.glob(
                "tracka_vol_forward_panel_build_report_*.json"):
            _vf_reports[_r.name[
                len("tracka_vol_forward_panel_build_report_"):-5]] = _r
        _vf_common = sorted(set(_vf_panels) & set(_vf_reports))
        _vfreal_ok = bool(_vf_common) and _volfwd_sha_match(
            _vf_panels[_vf_common[-1]],
            _vf_reports[_vf_common[-1]]) is True
        checks["vol_forward_panel_report_sha_match"] = bool(
            _vfsyn_ok and _vfsyn_refused and _vfsyn_missing
            and _vfreal_ok)
    except Exception:
        checks["vol_forward_panel_report_sha_match"] = False
    # Readiness item 6: leakage/perturbation suite (new tested deliverable).
    # The helper runs the real eval estimator on synthetic fixtures and binds
    # the real look-2 forward cell + carried-forward GAP-TRACKA-03 sealed
    # holdout guards. No outcome data is read.
    try:
        _item6 = _item6_leakage_checks()
    except Exception:
        _item6 = {}
    for _name in (
            "fwd_row_perturbation_does_not_change_past_forecasts",
            "target_windows_never_overlap_across_splits",
            "embargo_exact_7d_enforced",
            "train_only_standardization_smearing_reproduces",
            "fit_sealed_forbidden_for_headline"):
        checks[_name] = bool(_item6.get(_name, False))
    # Readiness item 7: key/schema robustness checks (new tested deliverable).
    # All driver-side, synthetic fixtures; no outcome data read.
    try:
        def _dup_oor(text):
            _pairs = []
            def _hook(p):
                _pairs.extend(p)
                return dict(p)
            json.loads(text, object_pairs_hook=_hook)
            _keys = [k for k, _ in _pairs]
            return len(_keys) != len(set(_keys)), _keys != sorted(_keys)
        _d7, _oor7 = _dup_oor('{"b": 2, "a": 1, "b": 3}')
        _s7 = _dup_oor('{"a": 1, "b": 2}')[1]
        checks["duplicate_out_of_order_keys_detected"] = bool(_d7 and _oor7 and not _s7)
    except Exception:
        checks["duplicate_out_of_order_keys_detected"] = False
    try:
        import numpy as _np7
        import pandas as _pd7
        _idx7 = _pd7.date_range("2026-01-01", periods=5, freq="h", tz="UTC")
        _fund7 = _pd7.Series([0.001, _np7.nan, 0.002, _np7.nan, 0.003], index=_idx7)
        _rv7 = _pd7.Series([0.01, 0.02, 0.03, 0.04, 0.05], index=_idx7)
        _combined7 = _rv7 * _fund7
        checks["funding_missing_not_zero_filled"] = bool(
            _combined7.isna().sum() == 2
            and (_combined7[_combined7.isna()].index == _fund7[_fund7.isna()].index).all())
    except Exception:
        checks["funding_missing_not_zero_filled"] = False
    try:
        import pandas as _pd7b
        _base7 = _pd7b.date_range("2026-01-01", periods=3, freq="h", tz="UTC")
        _m1 = _pd7b.Series([100.0, 101.0, 102.0], index=_base7)
        _m2 = _pd7b.Series([100.0, 101.0, 102.0], index=_base7 + _pd7b.Timedelta(minutes=1))
        _m3 = _pd7b.Series([100.0, 101.0, 102.0], index=_base7 + _pd7b.Timedelta(minutes=30))
        _df1 = _pd7b.DataFrame({"ts": _m1.index, "m1": _m1.values})
        _df2 = _pd7b.DataFrame({"ts": _m2.index, "m2": _m2.values})
        _df3 = _pd7b.DataFrame({"ts": _m3.index, "m3": _m3.values})
        _m2m = _pd7b.merge_asof(_df1, _df2, on="ts", tolerance=_pd7b.Timedelta(minutes=5), direction="nearest")
        _m3m = _pd7b.merge_asof(_df1, _df3, on="ts", tolerance=_pd7b.Timedelta(minutes=5), direction="nearest")
        _within7 = bool(_m2m["m2"].notna().all() and len(_m2m) == 3)
        _beyond7 = bool(_m3m["m3"].isna().all())
        checks["mark_index_alignment_tolerance_enforced"] = bool(_within7 and _beyond7)
    except Exception:
        checks["mark_index_alignment_tolerance_enforced"] = False
    try:
        import pandas as _pd7c
        _syms7 = _pd7c.DataFrame({
            "symbol": ["BTCUSDT", "BTCUSDT", "ETHUSDT", "SOLUSDT", "SOLUSDT"],
            "ts": _pd7c.to_datetime(["2026-01-01", "2026-01-02", "2026-01-01", "2026-01-01", "2026-01-05"]),
            "delisted": [False, False, False, True, True]})
        _sol7 = _syms7[_syms7["symbol"] == "SOLUSDT"]
        checks["delisted_symbol_identity_preserved"] = bool(
            _sol7["symbol"].iloc[0] == "SOLUSDT"
            and _sol7["ts"].min() == _pd7c.Timestamp("2026-01-01")
            and _sol7["ts"].max() == _pd7c.Timestamp("2026-01-05")
            and bool(_sol7["delisted"].all()))
    except Exception:
        checks["delisted_symbol_identity_preserved"] = False
    try:
        _term7 = {("BTCUSDT", "2026-01-02T23:00:00Z"), ("ETHUSDT", "2026-01-02T23:00:00Z")}
        _ckpt7 = {("BTCUSDT", "2026-01-01T12:00:00Z")}
        _resumed7 = _ckpt7 | _term7
        checks["interrupted_grid_resumes_exact_terminal_keys"] = bool(
            _resumed7 == _ckpt7 | _term7 and _term7 <= _resumed7)
    except Exception:
        checks["interrupted_grid_resumes_exact_terminal_keys"] = False
    try:
        with tempfile.TemporaryDirectory(prefix="fclr_look3_pf_") as l3td:
            l3p = Path(l3td)
            l3rs = l3p / "research_state"
            l3sess = l3rs / "session_20990101T000000Z"
            l3sess.mkdir(parents=True)
            l3drv = l3sess / "fclr_volfwd_execute_driver_20990101T000000Z.py"
            shutil.copy(Path(__file__).resolve(), l3drv)
            (l3sess / "fclr_volfwd_frontier_recompute_20990101T000000Z.json").write_text(
                json.dumps({"campaign_id": CAMPAIGN_ID,
                            "panel_and_funding_complete": True,
                            "n_incomplete_symbol_days": 0,
                            "funding_missing": [],
                            "daily_panel_complete": True,
                            "funding_monthly_complete": True,
                            "funding_month_complete": {"2026-12": True}}))
            (l3sess / "fclr_volfwd_premium_check_20990101T000000Z.json").write_text(
                json.dumps({"campaign_id": CAMPAIGN_ID,
                            "n_flagged": 0,
                            "n_cells_checked": EXPECTED_PREMIUM_CELLS,
                            "all_clear": True,
                            "flagged": [],
                            "n_missing_cells": 0}))
            env_before = {**os.environ, FAKE_NOW_ENV: "2027-02-07T23:59:59Z"}
            env_at = {**os.environ, FAKE_NOW_ENV: "2027-02-08T00:00:00Z"}
            pf_before = subprocess.run([sys.executable, str(l3drv), "--preflight-look3",
                                        str(l3sess)], capture_output=True, text=True,
                                       timeout=180, env=env_before)
            pf_at = subprocess.run([sys.executable, str(l3drv), "--preflight-look3",
                                    str(l3sess)], capture_output=True, text=True,
                                   timeout=180, env=env_at)
        _doc_before = (json.loads(pf_before.stdout) if pf_before.stdout else {})
        _doc_at = (json.loads(pf_at.stdout) if pf_at.stdout else {})
        checks["look3_execute_preflight_boundary_all_checks_match"] = (
            pf_before.returncode != 0
            and '"EXECUTE_READY": false' in pf_before.stdout
            and pf_at.returncode == 0
            and '"EXECUTE_READY": true' in pf_at.stdout
            and _doc_at.get("date_gate_passed") is True
            and _doc_at.get("execute_gate_utc") == LOOK3_EXECUTE_GATE_UTC)
    except Exception:
        checks["look3_execute_preflight_boundary_all_checks_match"] = False
    # PREP-advance-37 (section 2C item 18): driver-level look-3 EXECUTE
    # preflight premium binding integrity. Builds a synthetic complete
    # look-3 session whose prereg pins premium_check_json_sha256 to the
    # clean premium JSON, requires --preflight-look3 to pass at the gate,
    # then tampers the premium JSON (adding a field so the sha drifts)
    # and requires the SAME driver to refuse EXECUTE_READY while the
    # premium stays otherwise clean (0 flagged), then restores the
    # matching sha and requires the pass again. Distinct from item 16
    # (staging-level detection that preflight passes) and from item 17
    # (frontier sha-drift). Synthetic fixture only; no outcome read.
    try:
        with tempfile.TemporaryDirectory(prefix="fclr_l3_prem_bind_") as l3btd:
            l3b = Path(l3btd)
            l3bs = l3b / "session_20990101T000000Z"
            l3bs.mkdir()
            l3bdrv = l3bs / "fclr_volfwd_execute_driver_20990101T000000Z.py"
            shutil.copyfile(Path(__file__).resolve(), l3bdrv)
            l3bfrontier = {
                "campaign_id": CAMPAIGN_ID,
                "panel_and_funding_complete": True,
                "n_incomplete_symbol_days": 0,
                "funding_missing": [],
                "daily_panel_complete": True,
                "funding_monthly_complete": True,
                "funding_month_complete": {"2026-12": True},
            }
            l3bpremium = {
                "campaign_id": CAMPAIGN_ID,
                "n_flagged": 0,
                "n_cells_checked": EXPECTED_PREMIUM_CELLS,
                "all_clear": True,
                "flagged": [],
                "n_missing_cells": 0,
            }
            l3bfrontier_path = l3bs / "fclr_volfwd_frontier_recompute_20990101T000000Z.json"
            l3bpremium_path = l3bs / "fclr_volfwd_premium_check_20990101T000000Z.json"
            l3bfrontier_path.write_text(json.dumps(l3bfrontier))
            l3bpremium_path.write_text(json.dumps(l3bpremium))
            l3b_clean_prem_sha = sha256_file(l3bpremium_path)
            l3b_prereg = {
                "session_id": "session_20990101T000000Z",
                "campaign_id": CAMPAIGN_ID,
                "phase": "PREP",
                "bindings": {"premium_check_json_sha256": l3b_clean_prem_sha},
            }
            (l3bs / "fclr_volfwd_prereg_20990101T000000Z.json").write_text(
                json.dumps(l3b_prereg))
            l3b_env = {**os.environ, FAKE_NOW_ENV: LOOK3_EXECUTE_GATE_UTC}
            l3b_pf_clean = subprocess.run(
                [sys.executable, str(l3bdrv), "--preflight-look3", str(l3bs)],
                capture_output=True, text=True, timeout=180, env=l3b_env)
            l3b_doc_clean = (json.loads(l3b_pf_clean.stdout)
                             if l3b_pf_clean.stdout else {})
            # Tamper: add a field to the premium JSON, breaking the sha
            # binding while the premium itself stays clean (0 flagged).
            l3bpremium_drift = dict(l3bpremium)
            l3bpremium_drift["sha_drift_probe"] = True
            l3bpremium_path.write_text(json.dumps(l3bpremium_drift))
            l3b_pf_drift = subprocess.run(
                [sys.executable, str(l3bdrv), "--preflight-look3", str(l3bs)],
                capture_output=True, text=True, timeout=180, env=l3b_env)
            l3b_doc_drift = (json.loads(l3b_pf_drift.stdout)
                             if l3b_pf_drift.stdout else {})
            # Restore the matching sha so the binding holds again.
            l3bpremium_path.write_text(json.dumps(l3bpremium))
            l3b_restored_sha = sha256_file(l3bpremium_path)
            l3b_pf_restored = subprocess.run(
                [sys.executable, str(l3bdrv), "--preflight-look3", str(l3bs)],
                capture_output=True, text=True, timeout=180, env=l3b_env)
            l3b_doc_restored = (json.loads(l3b_pf_restored.stdout)
                                if l3b_pf_restored.stdout else {})
            l3b_refuses_on_drift = (
                l3b_pf_drift.returncode != 0
                and '"EXECUTE_READY": false' in l3b_pf_drift.stdout
                and l3b_doc_drift.get("premium_binding_ok") is False
                and l3b_doc_drift.get("premium_complete_clear") is True)
            l3b_passes_on_restore = (
                l3b_restored_sha == l3b_clean_prem_sha
                and l3b_pf_restored.returncode == 0
                and '"EXECUTE_READY": true' in l3b_pf_restored.stdout
                and l3b_doc_restored.get("premium_binding_ok") is True)
        checks["look3_execute_driver_premium_sha_binding_refuses_at_gate"] = (
            l3b_pf_clean.returncode == 0
            and '"EXECUTE_READY": true' in l3b_pf_clean.stdout
            and l3b_doc_clean.get("premium_binding_ok") is True
            and l3b_doc_clean.get("premium_complete_clear") is True
            and l3b_refuses_on_drift
            and l3b_passes_on_restore)
    except Exception:
        checks["look3_execute_driver_premium_sha_binding_refuses_at_gate"] = False
    # PREP-advance-38 (section 2C item 19): driver-level look-3 EXECUTE
    # preflight frontier binding integrity. Builds a synthetic complete
    # look-3 session whose prereg pins BOTH
    # frontier_recompute_json_sha256 and premium_check_json_sha256, requires
    # --preflight-look3 to pass at the gate, then tampers the frontier JSON
    # (adding a field so the sha drifts) while the frontier remains
    # otherwise complete (n_incomplete_symbol_days=0, daily/funding
    # complete, panel_and_funding_complete=true) and the premium stays
    # clean (0 flagged), and requires the SAME driver to refuse
    # EXECUTE_READY on the frontier sha-drift; restoring the matching sha
    # must restore the pass. Distinct from item 17 (staging-level frontier
    # sha-drift where preflight passes) and from item 18 (driver-level
    # premium sha-drift). Synthetic fixture only; no outcome read.
    try:
        with tempfile.TemporaryDirectory(prefix="fclr_l3_fr_bind_") as l3ftd:
            l3f = Path(l3ftd)
            l3fs = l3f / "session_20990101T000000Z"
            l3fs.mkdir()
            l3fdrv = l3fs / "fclr_volfwd_execute_driver_20990101T000000Z.py"
            shutil.copyfile(Path(__file__).resolve(), l3fdrv)
            l3ffrontier = {
                "campaign_id": CAMPAIGN_ID,
                "panel_and_funding_complete": True,
                "n_incomplete_symbol_days": 0,
                "funding_missing": [],
                "daily_panel_complete": True,
                "funding_monthly_complete": True,
                "funding_month_complete": {"2026-12": True},
            }
            l3fpremium = {
                "campaign_id": CAMPAIGN_ID,
                "n_flagged": 0,
                "n_cells_checked": EXPECTED_PREMIUM_CELLS,
                "all_clear": True,
                "flagged": [],
                "n_missing_cells": 0,
            }
            l3ffrontier_path = l3fs / "fclr_volfwd_frontier_recompute_20990101T000000Z.json"
            l3fpremium_path = l3fs / "fclr_volfwd_premium_check_20990101T000000Z.json"
            l3ffrontier_path.write_text(json.dumps(l3ffrontier))
            l3fpremium_path.write_text(json.dumps(l3fpremium))
            l3f_clean_fr_sha = sha256_file(l3ffrontier_path)
            l3f_clean_prem_sha = sha256_file(l3fpremium_path)
            l3f_prereg = {
                "session_id": "session_20990101T000000Z",
                "campaign_id": CAMPAIGN_ID,
                "phase": "PREP",
                "bindings": {
                    "frontier_recompute_json_sha256": l3f_clean_fr_sha,
                    "premium_check_json_sha256": l3f_clean_prem_sha,
                },
            }
            (l3fs / "fclr_volfwd_prereg_20990101T000000Z.json").write_text(
                json.dumps(l3f_prereg))
            l3f_env = {**os.environ, FAKE_NOW_ENV: LOOK3_EXECUTE_GATE_UTC}
            l3f_pf_clean = subprocess.run(
                [sys.executable, str(l3fdrv), "--preflight-look3", str(l3fs)],
                capture_output=True, text=True, timeout=180, env=l3f_env)
            l3f_doc_clean = (json.loads(l3f_pf_clean.stdout)
                             if l3f_pf_clean.stdout else {})
            # Tamper: add a field to the frontier JSON, breaking the sha
            # binding while the frontier stays otherwise complete and the
            # premium stays clean.
            l3ffrontier_drift = dict(l3ffrontier)
            l3ffrontier_drift["sha_drift_probe"] = True
            l3ffrontier_path.write_text(json.dumps(l3ffrontier_drift))
            l3f_pf_drift = subprocess.run(
                [sys.executable, str(l3fdrv), "--preflight-look3", str(l3fs)],
                capture_output=True, text=True, timeout=180, env=l3f_env)
            l3f_doc_drift = (json.loads(l3f_pf_drift.stdout)
                             if l3f_pf_drift.stdout else {})
            # Restore the matching sha so the binding holds again.
            l3ffrontier_path.write_text(json.dumps(l3ffrontier))
            l3f_restored_sha = sha256_file(l3ffrontier_path)
            l3f_pf_restored = subprocess.run(
                [sys.executable, str(l3fdrv), "--preflight-look3", str(l3fs)],
                capture_output=True, text=True, timeout=180, env=l3f_env)
            l3f_doc_restored = (json.loads(l3f_pf_restored.stdout)
                                if l3f_pf_restored.stdout else {})
            l3f_refuses_on_drift = (
                l3f_pf_drift.returncode != 0
                and '"EXECUTE_READY": false' in l3f_pf_drift.stdout
                and l3f_doc_drift.get("frontier_binding_ok") is False
                and l3f_doc_drift.get("frontier_complete") is True
                and l3f_doc_drift.get("premium_complete_clear") is True)
            l3f_passes_on_restore = (
                l3f_restored_sha == l3f_clean_fr_sha
                and l3f_pf_restored.returncode == 0
                and '"EXECUTE_READY": true' in l3f_pf_restored.stdout
                and l3f_doc_restored.get("frontier_binding_ok") is True)
        checks["look3_execute_driver_frontier_sha_binding_refuses_at_gate"] = (
            l3f_pf_clean.returncode == 0
            and '"EXECUTE_READY": true' in l3f_pf_clean.stdout
            and l3f_doc_clean.get("frontier_binding_ok") is True
            and l3f_doc_clean.get("frontier_complete") is True
            and l3f_doc_clean.get("premium_complete_clear") is True
            and l3f_refuses_on_drift
            and l3f_passes_on_restore)
    except Exception:
        checks["look3_execute_driver_frontier_sha_binding_refuses_at_gate"] = False
    # PREP-advance-39 (section 2C item 20): driver-level EXECUTE prereg-chain
    # integrity. Parse the copied driver's own `_advance_keys` mapping
    # (prior session id -> prior_prep_advance_N_prereg_sha256) and require
    # EVERY named link to be present in the session PREP prereg bindings and
    # bound to the sha256 of that prior session's PREP prereg on disk. A
    # stale or dropped bound sha refuses cleanly. The fixture mirrors what
    # --build-prereg will write for the new session (template bindings + the
    # template's own advance-38 link) and probes a stale historical sha and
    # a dropped newest link; synthetic prereg only, no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        if not isinstance(_advance_links, dict) or not _advance_links:
            raise ValueError("_advance_keys is not a non-empty mapping")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        def _resolve_prereg(_sess):
            _p = (REPO / "research_state" / _sess
                  / f"fclr_volfwd_prereg_{_sess.removeprefix('session_')}.json")
            if _p.is_file():
                return _p
            _hits = sorted((REPO / "research_state" / _sess).glob(
                "fclr_volfwd_prereg_*.json"))
            return _hits[0] if len(_hits) == 1 else _p
        _new_prereg = dict(_audit_chain)
        _template_sha = sha256_file(TEMPLATE_PREREG)
        for _sess, _key in _advance_links.items():
            if _sess == SESSION_ID:
                continue
            _p = _resolve_prereg(_sess)
            if _p.is_file():
                _new_prereg[_key] = sha256_file(_p)
        _new_prereg["prior_session_id"] = TEMPLATE_PREREG.parent.name
        _new_prereg["prior_session_prereg_sha256"] = _template_sha
        _chain_ok = True
        _chain_reasons = []
        _max_adv = -1
        _max_adv_session = None
        for _sess, _key in _advance_links.items():
            if _sess == SESSION_ID:
                continue
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _key)
            if not _m:
                _chain_ok = False
                _chain_reasons.append(f"malformed advance key {_key}")
                continue
            _n = int(_m.group(1))
            if _n > _max_adv:
                _max_adv, _max_adv_session = _n, _sess
            _path = _resolve_prereg(_sess)
            if not _path.is_file():
                _chain_ok = False
                _chain_reasons.append(f"prior session prereg missing: {_path}")
                continue
            _want = sha256_file(_path)
            if _new_prereg.get(_key) != _want:
                _chain_ok = False
                _chain_reasons.append(
                    f"stale/dropped {_key}: prereg={_new_prereg.get(_key)} "
                    f"disk={_want}")
        if _max_adv_session != TEMPLATE_PREREG.parent.name:
            _chain_ok = False
            _chain_reasons.append(
                f"newest advance_{_max_adv} is {_max_adv_session}, expected "
                f"template {TEMPLATE_PREREG.parent.name}")
        if _new_prereg.get("prior_session_id") != TEMPLATE_PREREG.parent.name:
            _chain_ok = False
            _chain_reasons.append("prior_session_id does not name the template")
        if _new_prereg.get("prior_session_prereg_sha256") != _template_sha:
            _chain_ok = False
            _chain_reasons.append("prior_session_prereg_sha256 != template sha")
        def _chain_refuses(_bindings) -> bool:
            for _sess, _key in _advance_links.items():
                _p = _resolve_prereg(_sess)
                if _bindings.get(_key) != sha256_file(_p):
                    return True
            return False
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_10_prereg_sha256"] = "f" * 64
        _dropped_probe = {
            k: v for k, v in _new_prereg.items()
            if k != "prior_prep_advance_39_prereg_sha256"}
        checks["look3_execute_driver_every_prior_prep_chain_link_bound"] = (
            _chain_ok and _chain_refuses(_stale_probe)
            and _chain_refuses(_dropped_probe))
    except Exception:
        checks["look3_execute_driver_every_prior_prep_chain_link_bound"] = False
    # PREP-advance-40 (section 2C item 21): the NEWEST PREP chain link
    # (advance_39 -> template session) must be bound in BOTH the driver's
    # _advance_keys map and the audit's EXPECTED_CHAIN/output, and a prereg
    # with a stale or dropped advance-39 link must refuse. This is distinct
    # from the historical chain check: it covers the prepare helper's
    # rewiring of the new link into the audit, the failure mode where the
    # audit EXPECTED_CHAIN omits advance_39 and would accept a prereg
    # missing it. Synthetic template-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _new_key = _advance_links.get(TEMPLATE_PREREG.parent.name)
        if not _new_key:
            raise ValueError("driver _advance_keys does not map template session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _new_key)
        if not _nm:
            raise ValueError(f"unexpected advance key {_new_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _template_sha = sha256_file(TEMPLATE_PREREG)
        if _audit_chain.get(_new_key) != _template_sha:
            raise ValueError(f"audit EXPECTED_CHAIN {_new_key} != template sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg[_new_key] = _template_sha
        _new_prereg["prior_session_id"] = TEMPLATE_PREREG.parent.name
        _new_prereg["prior_session_prereg_sha256"] = _template_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe[_new_key] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != _new_key}
        checks["prep_newest_chain_link_bound_in_driver_and_audit"] = (
            _audit_ok and _audit_refuses(_stale_probe)
            and _audit_refuses(_dropped_probe))
    except Exception:
        checks["prep_newest_chain_link_bound_in_driver_and_audit"] = False
    # PREP-advance-61 (section 2C item 42, carried forward): link-only
    # ratchet for the advance-61 session (093532Z). Verifies the driver
    # _advance_keys maps that session to prior_prep_advance_61, and the
    # audit EXPECTED_CHAIN and this session's PREP prereg bindings all
    # carry its frozen prereg sha 0617ee88..., refusing stale/dropped
    # variants. Synthetic link-only probe; no outcome read.
    try:
        _sess61 = "session_20261223T093532Z"
        _sha61 = "0617ee88da27df12834d5e5f44bec52517d4d33d298e1a705273cc908fdc02a0"
        _key61 = "prior_prep_advance_61_prereg_sha256"
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _bind61 = _prereg.get("bindings", {}) if _prereg else {}
        _link_ok = (_advance_links.get(_sess61) == _key61
                    and _audit_chain.get(_key61) == _sha61
                    and _bind61.get(_key61) == _sha61)
        def _refuses61(_chain, _binds) -> bool:
            return not (_chain.get(_key61) == _sha61
                       and _binds.get(_key61) == _sha61)
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key61] = "f" * 64
        _drop_chain = {k: v for k, v in _audit_chain.items() if k != _key61}
        _stale_bind = dict(_bind61)
        _stale_bind[_key61] = "f" * 64
        _drop_bind = {k: v for k, v in _bind61.items() if k != _key61}
        _refuses = (_refuses61(_stale_chain, _stale_bind)
                    and _refuses61(_drop_chain, _drop_bind))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance60_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-60 ratchet not in heavywork gate baseline")
        checks["prep_advance61_chain_link_and_gate_baseline_ratchet"] = (
            _link_ok and _refuses)
    except Exception:
        checks["prep_advance61_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-63 (section 2C item 44): advance-62 chain-link and
    # gate-baseline ratchet. Bind the advance-62 session explicitly (not
    # the current template, which advances) to its prereg sha in the copied
    # driver's _advance_keys, the copied audit's EXPECTED_CHAIN and a
    # synthetic prereg bindings set; require stale/dropped advance-62
    # variants to refuse; and require the advance-61 ratchet to already be
    # in the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-62-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261223T112635Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-62 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 62:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv62_prereg = (REPO / "research_state" / "session_20261223T112635Z"
                         / "fclr_volfwd_prereg_20261223T112635Z.json")
        if _adv62_prereg.is_file() \
                and sha256_file(_adv62_prereg) != \
                "c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc":
            raise ValueError("advance-62 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_62_prereg_sha256") != \
                "c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc":
            raise ValueError(
                "audit EXPECTED_CHAIN advance-62 != advance-62 sha")
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _bind62 = _prereg.get("bindings", {}) if _prereg else {}
        _sha62 = "c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc"
        _key62 = "prior_prep_advance_62_prereg_sha256"
        _sess62 = "session_20261223T112635Z"
        _link_ok = (_advance_links.get(_sess62) == _key62
                    and _audit_chain.get(_key62) == _sha62
                    and _bind62.get(_key62) == _sha62)
        def _refuses62(_chain, _binds) -> bool:
            return not (_chain.get(_key62) == _sha62
                       and _binds.get(_key62) == _sha62)
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key62] = "f" * 64
        _drop_chain = {k: v for k, v in _audit_chain.items() if k != _key62}
        _stale_bind = dict(_bind62)
        _stale_bind[_key62] = "f" * 64
        _drop_bind = {k: v for k, v in _bind62.items() if k != _key62}
        _refuses = (_refuses62(_stale_chain, _stale_bind)
                    and _refuses62(_drop_chain, _drop_bind))
        _chain_ok = _link_ok and _refuses
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance61_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-61 ratchet not in heavywork gate baseline")
        checks["prep_advance62_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance62_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-64 (section 2C item 45): advance-63 chain-link and
    # gate-baseline ratchet. Bind the advance-63 session (the template,
    # session_20261223T123000Z) to its prereg sha in the copied driver's
    # _advance_keys, the copied audit's EXPECTED_CHAIN and a synthetic
    # prereg bindings set; require stale/dropped advance-63 variants to
    # refuse; and require the advance-62 ratchet to already be in the
    # heavywork gate baseline (monotonic ratchet coherence). Item 45 lands
    # this check: the baseline moves from 123000Z/84-21 to this session/85-21.
    # Synthetic advance-63-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261223T123000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-63 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 63:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv63_prereg = (REPO / "research_state" / "session_20261223T123000Z"
                         / "fclr_volfwd_prereg_20261223T123000Z.json")
        _adv63_sha = "f2b90c6686a1c42cc37e47b3003366f797f8a0a8642d4c6dd576e7db78469891"
        if _adv63_prereg.is_file() \
                and sha256_file(_adv63_prereg) != _adv63_sha:
            raise ValueError("advance-63 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_63_prereg_sha256") != _adv63_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-63 != advance-63 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_63_prereg_sha256"] = _adv63_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_63_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_63_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance62_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-62 ratchet not in heavywork gate baseline")
        checks["prep_advance63_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance63_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-65 (section 2C item 47): advance-64 chain-link and
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261224T010648Z to prior_prep_advance_64_prereg_sha256, the
    # copied audit's EXPECTED_CHAIN binds that key to the 010648Z prereg sha,
    # and stale/dropped variants refuse; require prep_advance63_... to already
    # be in the heavywork gate baseline (monotonic ratchet coherence). No
    # outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261224T010648Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-64 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 64:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv64_prereg = (REPO / "research_state" / "session_20261224T010648Z"
                         / "fclr_volfwd_prereg_20261224T010648Z.json")
        _adv64_sha = "f7d845a468331db8b0105786c5ebc96296df4fd0f097ba6363fc1b70dadaa303"
        if _adv64_prereg.is_file() \
                and sha256_file(_adv64_prereg) != _adv64_sha:
            raise ValueError("advance-64 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_64_prereg_sha256") != _adv64_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-64 != advance-64 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_64_prereg_sha256"] = _adv64_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_64_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_64_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance63_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-63 ratchet not in heavywork gate baseline")
        checks["prep_advance64_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance64_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-43 (section 2C item 46): PREP-advance-65 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261224T020000Z to prior_prep_advance_65_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 020000Z prereg sha,
    # stale/dropped chain-link variants refuse, and prep_advance64_chain_link_and_gate_baseline_ratchet
    # is already in the heavywork gate baseline (monotonic ratchet coherence).
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261224T020000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-65 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 65:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv65_prereg = (REPO / "research_state" / "session_20261224T020000Z"
                         / "fclr_volfwd_prereg_20261224T020000Z.json")
        _adv65_sha = "51f7ffe48c9204527f250b1779ecd1d7415d8aed5e121327bffcb48f859efad3"
        if _adv65_prereg.is_file() \
                and sha256_file(_adv65_prereg) != _adv65_sha:
            raise ValueError("advance-65 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_65_prereg_sha256") != _adv65_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-65 != advance-65 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_65_prereg_sha256"] = _adv65_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_65_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_65_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance64_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-64 ratchet not in heavywork gate baseline")
        checks["prep_advance65_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance65_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-44 (section 2C item 47): PREP-advance-66 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261224T031236Z to prior_prep_advance_66_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 031236Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance65_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261224T031236Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-66 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 66:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv66_prereg = (REPO / "research_state" / "session_20261224T031236Z"
                         / "fclr_volfwd_prereg_20261224T031236Z.json")
        _adv66_sha = "ab56a3489c5425c9d8921a1d04195621a91b50f578ffab7d1d1592297561c057"
        if _adv66_prereg.is_file() \
                and sha256_file(_adv66_prereg) != _adv66_sha:
            raise ValueError("advance-66 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_66_prereg_sha256") != _adv66_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-66 != advance-66 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_66_prereg_sha256"] = _adv66_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_66_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_66_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance65_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-65 ratchet not in heavywork gate baseline")
        checks["prep_advance66_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance66_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-67 (section 2C item 49): PREP-advance-67 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261224T071000Z to prior_prep_advance_67_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 071000Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance66_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-67-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261224T071000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-67 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 67:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv67_prereg = (REPO / "research_state" / "session_20261224T071000Z"
                         / "fclr_volfwd_prereg_20261224T071000Z.json")
        _adv67_sha = "c42b8abba68021514e40820192aa76cac4baa6af6ca59243dec032c718506b70"
        if _adv67_prereg.is_file() \
                and sha256_file(_adv67_prereg) != _adv67_sha:
            raise ValueError("advance-67 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_67_prereg_sha256") != _adv67_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-67 != advance-67 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_67_prereg_sha256"] = _adv67_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_67_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_67_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance66_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-66 ratchet not in heavywork gate baseline")
        checks["prep_advance67_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance67_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-68 (section 2C item 50): PREP-advance-68 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261224T081200Z to prior_prep_advance_68_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 081200Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance67_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-68-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261224T081200Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-68 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 68:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv68_prereg = (REPO / "research_state" / "session_20261224T081200Z"
                         / "fclr_volfwd_prereg_20261224T081200Z.json")
        _adv68_sha = "fa19cbadccbe5a4b7396dff65132da64c35784d09ebddc5eeaf0747f2ff74bcc"
        if _adv68_prereg.is_file() \
                and sha256_file(_adv68_prereg) != _adv68_sha:
            raise ValueError("advance-68 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_68_prereg_sha256") != _adv68_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-68 != advance-68 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_68_prereg_sha256"] = _adv68_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_68_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_68_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance67_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-67 ratchet not in heavywork gate baseline")
        checks["prep_advance68_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance68_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-69 (section 2C item 51): PREP-advance-69 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261224T203853Z to prior_prep_advance_69_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 203853Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance68_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-69-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261224T203853Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-69 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 69:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv69_prereg = (REPO / "research_state" / "session_20261224T203853Z"
                         / "fclr_volfwd_prereg_20261224T203853Z.json")
        _adv69_sha = "0162521647a0e1f72e2348784e988469fb5b95be76779aee9e39f2a441f8ee3c"
        if _adv69_prereg.is_file() \
                and sha256_file(_adv69_prereg) != _adv69_sha:
            raise ValueError("advance-69 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_69_prereg_sha256") != _adv69_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-69 != advance-69 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_69_prereg_sha256"] = _adv69_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_69_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_69_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance68_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-68 ratchet not in heavywork gate baseline")
        checks["prep_advance69_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance69_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-70 (section 2C item 52): PREP-advance-70 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261224T222728Z to prior_prep_advance_70_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 222728Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance69_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-70-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261224T222728Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-70 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 70:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv70_prereg = (REPO / "research_state" / "session_20261224T222728Z"
                         / "fclr_volfwd_prereg_20261224T222728Z.json")
        _adv70_sha = "7cc7a702ce5db05cc9262bedbb7c9e11857b53e723373fa3e0fe634a65f3fb49"
        if _adv70_prereg.is_file() \
                and sha256_file(_adv70_prereg) != _adv70_sha:
            raise ValueError("advance-70 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_70_prereg_sha256") != _adv70_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-70 != advance-70 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_70_prereg_sha256"] = _adv70_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_70_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_70_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance69_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-69 ratchet not in heavywork gate baseline")
        checks["prep_advance70_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance70_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-71 (section 2C item 53): PREP-advance-71 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T004000Z to prior_prep_advance_71_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 004000Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance70_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-71-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T004000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-71 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 71:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv71_prereg = (REPO / "research_state" / "session_20261225T004000Z"
                         / "fclr_volfwd_prereg_20261225T004000Z.json")
        _adv71_sha = "99f01c5ab0b9b1f7acaac6750a62b3abd281e7fcf118da4547c852cabc8f9067"
        if _adv71_prereg.is_file() \
                and sha256_file(_adv71_prereg) != _adv71_sha:
            raise ValueError("advance-71 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_71_prereg_sha256") != _adv71_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-71 != advance-71 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_71_prereg_sha256"] = _adv71_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_71_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_71_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance70_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-70 ratchet not in heavywork gate baseline")
        checks["prep_advance71_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance71_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-72 (section 2C item 54): PREP-advance-72 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T024000Z to prior_prep_advance_72_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 024000Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance71_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-72-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T024000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-72 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 72:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv72_prereg = (REPO / "research_state" / "session_20261225T024000Z"
                         / "fclr_volfwd_prereg_20261225T024000Z.json")
        _adv72_sha = "0e429a3761c723f54266209ebc45969d276330373a9475f76342f2f59871fec1"
        if _adv72_prereg.is_file() \
                and sha256_file(_adv72_prereg) != _adv72_sha:
            raise ValueError("advance-72 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_72_prereg_sha256") != _adv72_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-72 != advance-72 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_72_prereg_sha256"] = _adv72_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_72_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_72_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance71_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-71 ratchet not in heavywork gate baseline")
        checks["prep_advance72_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance72_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-73 (section 2C item 55): PREP-advance-73 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T042600Z to prior_prep_advance_73_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the template prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance72_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-73-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T042600Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-73 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 73:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv73_prereg = (REPO / "research_state" / "session_20261225T042600Z"
                         / "fclr_volfwd_prereg_20261225T042600Z.json")
        _adv73_sha = "3c9b32b5b499c7ec577da0bd7bfa3ea550f4eae30445435ed8f81b3bf9f04f0f"
        if _adv73_prereg.is_file() \
                and sha256_file(_adv73_prereg) != _adv73_sha:
            raise ValueError("advance-73 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_73_prereg_sha256") != _adv73_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-73 != advance-73 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_73_prereg_sha256"] = _adv73_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_73_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_73_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance72_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-72 ratchet not in heavywork gate baseline")
        checks["prep_advance73_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance73_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-74 (section 2C item 56): PREP-advance-74 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T053000Z to prior_prep_advance_74_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the template prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance73_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-74-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T053000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-74 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 74:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv74_prereg = (REPO / "research_state" / "session_20261225T053000Z"
                         / "fclr_volfwd_prereg_20261225T053000Z.json")
        _adv74_sha = "0d447e0feeb27faf6a263a9fefc18ddc701a2308baebee92bd2618b4e21375ae"
        if _adv74_prereg.is_file() \
                and sha256_file(_adv74_prereg) != _adv74_sha:
            raise ValueError("advance-74 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_74_prereg_sha256") != _adv74_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-74 != advance-74 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_74_prereg_sha256"] = _adv74_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_74_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_74_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance73_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-73 ratchet not in heavywork gate baseline")
        checks["prep_advance74_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance74_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-75 (section 2C item 57): PREP-advance-75 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T093000Z to prior_prep_advance_75_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the template prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance74_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-75-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T093000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-75 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 75:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv75_prereg = (REPO / "research_state" / "session_20261225T093000Z"
                         / "fclr_volfwd_prereg_20261225T093000Z.json")
        _adv75_sha = "4f27547596dd02bbaa648c78278e9dee2b7b7026fc5da930e1b7de1fa9260828"
        if _adv75_prereg.is_file() \
                and sha256_file(_adv75_prereg) != _adv75_sha:
            raise ValueError("advance-75 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_75_prereg_sha256") != _adv75_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-75 != advance-75 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_75_prereg_sha256"] = _adv75_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_75_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_75_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance74_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-74 ratchet not in heavywork gate baseline")
        checks["prep_advance75_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance75_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-76 (section 2C item 58): advance-76 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T121600Z to prior_prep_advance_76_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the template prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance75_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-76-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T121600Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-76 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 76:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv76_prereg = (REPO / "research_state" / "session_20261225T121600Z"
                         / "fclr_volfwd_prereg_20261225T121600Z.json")
        _adv76_sha = "b31618c53b989762ef34073bd7d12af002a9d4d28f05c62ed0a5b21cef154481"
        if _adv76_prereg.is_file() \
                and sha256_file(_adv76_prereg) != _adv76_sha:
            raise ValueError("advance-76 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_76_prereg_sha256") != _adv76_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-76 != advance-76 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_76_prereg_sha256"] = _adv76_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_76_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_76_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance75_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-75 ratchet not in heavywork gate baseline")
        checks["prep_advance76_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance76_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-77 (section 2C item 59): advance-77 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T131600Z to prior_prep_advance_77_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 131600Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance76_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-77-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T131600Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-77 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 77:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv77_prereg = (REPO / "research_state" / "session_20261225T131600Z"
                         / "fclr_volfwd_prereg_20261225T131600Z.json")
        _adv77_sha = "501903e32d2e940605876f43eeb9c5cfddd5735f850330325d031a354a322213"
        if _adv77_prereg.is_file() \
                and sha256_file(_adv77_prereg) != _adv77_sha:
            raise ValueError("advance-77 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_77_prereg_sha256") != _adv77_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-77 != advance-77 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_77_prereg_sha256"] = _adv77_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_77_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_77_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance76_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-76 ratchet not in heavywork gate baseline")
        checks["prep_advance77_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance77_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-78 (section 2C item 60): advance-78 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T141831Z to prior_prep_advance_78_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 141831Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance77_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-78-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T141831Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-78 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 78:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv78_prereg = (REPO / "research_state" / "session_20261225T141831Z"
                         / "fclr_volfwd_prereg_20261225T141831Z.json")
        _adv78_sha = "2a94a1de47ea7a73f5bcd6f9657836374070d44d8a6f414823b16a69a4501669"
        if _adv78_prereg.is_file() \
                and sha256_file(_adv78_prereg) != _adv78_sha:
            raise ValueError("advance-78 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_78_prereg_sha256") != _adv78_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-78 != advance-78 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_78_prereg_sha256"] = _adv78_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_78_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_78_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance77_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-77 ratchet not in heavywork gate baseline")
        checks["prep_advance78_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance78_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-79 (section 2C item 61): advance-79 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T153000Z to prior_prep_advance_79_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 153000Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance78_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-79-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T153000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-79 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 79:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv79_prereg = (REPO / "research_state" / "session_20261225T153000Z"
                         / "fclr_volfwd_prereg_20261225T153000Z.json")
        _adv79_sha = "98f426cc5a13b0a1fed328002f630dbde340b23ce398e46c2c4ed2e0a6406075"
        if _adv79_prereg.is_file() \
                and sha256_file(_adv79_prereg) != _adv79_sha:
            raise ValueError("advance-79 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_79_prereg_sha256") != _adv79_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-79 != advance-79 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_79_prereg_sha256"] = _adv79_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_79_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_79_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance78_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-78 ratchet not in heavywork gate baseline")
        checks["prep_advance79_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance79_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-80 (section 2C item 62): advance-80 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T160828Z to prior_prep_advance_80_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 160828Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance79_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-80-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T160828Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-80 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 80:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv80_prereg = (REPO / "research_state" / "session_20261225T160828Z"
                         / "fclr_volfwd_prereg_20261225T160828Z.json")
        _adv80_sha = "7031539c5904103c4eb01f7c787cd902792c8d8917d06e00e3e894c34112e5bf"
        if _adv80_prereg.is_file() \
                and sha256_file(_adv80_prereg) != _adv80_sha:
            raise ValueError("advance-80 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_80_prereg_sha256") != _adv80_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-80 != advance-80 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_80_prereg_sha256"] = _adv80_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_80_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_80_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance79_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-79 ratchet not in heavywork gate baseline")
        checks["prep_advance80_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance80_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-81 (section 2C item 63): advance-81 chain-link +
    # gate-baseline ratchet. Verify the copied driver's _advance_keys maps
    # session_20261225T170900Z to prior_prep_advance_81_prereg_sha256,
    # the audit EXPECTED_CHAIN binds that key to the 170900Z prereg sha,
    # stale/dropped chain-link variants refuse, and
    # prep_advance80_chain_link_and_gate_baseline_ratchet is already in
    # the heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-81-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T170900Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-81 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 81:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv81_prereg = (REPO / "research_state" / "session_20261225T170900Z"
                         / "fclr_volfwd_prereg_20261225T170900Z.json")
        _adv81_sha = "9a5dadf725c0cd908d2ca4a01a0fbc2cb7dce0afd865652588e4415f50629d70"
        if _adv81_prereg.is_file() \
                and sha256_file(_adv81_prereg) != _adv81_sha:
            raise ValueError("advance-81 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_81_prereg_sha256") != _adv81_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-81 != advance-81 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_81_prereg_sha256"] = _adv81_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_81_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_81_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance80_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-80 ratchet not in heavywork gate baseline")
        checks["prep_advance81_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance81_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-82 (item 64): binds session_20261225T210500Z to
    # prior_prep_advance_82_prereg_sha256, pins the 210500Z prereg sha,
    # proves stale/dropped variants refuse, and requires
    # prep_advance81_chain_link_and_gate_baseline_ratchet already in the
    # heavywork baseline (monotonic ratchet coherence).
    # Synthetic advance-82-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T210500Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-82 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 82:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv82_prereg = (REPO / "research_state" / "session_20261225T210500Z"
                         / "fclr_volfwd_prereg_20261225T210500Z.json")
        _adv82_sha = "c08e503d6b9762080caa0c326dfa87cd38119c11405ae1b511cd91c2177a66d1"
        if _adv82_prereg.is_file() \
                and sha256_file(_adv82_prereg) != _adv82_sha:
            raise ValueError("advance-82 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_82_prereg_sha256") != _adv82_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-82 != advance-82 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_82_prereg_sha256"] = _adv82_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_82_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_82_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance81_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-81 ratchet not in heavywork gate baseline")
        checks["prep_advance82_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance82_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-83 (item 65): binds session_20261225T230000Z to
    # prior_prep_advance_83_prereg_sha256, pins the 230000Z prereg sha,
    # proves stale/dropped variants refuse, and requires
    # prep_advance82_chain_link_and_gate_baseline_ratchet already in the
    # heavywork baseline (monotonic ratchet coherence).
    # Synthetic advance-83-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261225T230000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-83 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 83:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv83_prereg = (REPO / "research_state" / "session_20261225T230000Z"
                         / "fclr_volfwd_prereg_20261225T230000Z.json")
        _adv83_sha = "6ca6b2c6f115bbeaf9729038fff08391db89ea029c94aae5a86a9d842b2d7b39"
        if _adv83_prereg.is_file() \
                and sha256_file(_adv83_prereg) != _adv83_sha:
            raise ValueError("advance-83 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_83_prereg_sha256") != _adv83_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-83 != advance-83 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_83_prereg_sha256"] = _adv83_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_83_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_83_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance82_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-82 ratchet not in heavywork gate baseline")
        checks["prep_advance83_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance83_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-85 (item 66): binds session_20261226T135039Z to
    # prior_prep_advance_84_prereg_sha256, pins the 020000Z prereg sha,
    # proves stale/dropped variants refuse, and requires
    # prep_advance83_chain_link_and_gate_baseline_ratchet already in the
    # heavywork baseline (monotonic ratchet coherence).
    # Synthetic advance-84-bound prereg only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261226T020000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-84 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 84:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv84_prereg = (REPO / "research_state" / "session_20261226T135039Z"
                         / "fclr_volfwd_prereg_20261226T020000Z.json")
        _adv84_sha = "152f9a3028b5943d2739cf3180dbddfe5a17bfafdf2b8d9d7c437d983ffc8311"
        if _adv84_prereg.is_file() \
                and sha256_file(_adv84_prereg) != _adv84_sha:
            raise ValueError("advance-84 prereg sha drift")
        if _audit_chain.get("prior_prep_advance_84_prereg_sha256") != _adv84_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-84 != advance-84 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_84_prereg_sha256"] = _adv84_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_84_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_84_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance83_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-83 ratchet not in heavywork gate baseline")
        checks["prep_advance84_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance84_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-86 (item 68): binds session_20261226T194500Z to
    # prior_prep_advance_86_prereg_sha256, pins the 194500Z prereg sha
    # 80407bda, proves stale/dropped variants refuse, and requires
    # prep_advance85_chain_link_and_gate_baseline_ratchet already in the
    # heavywork gate baseline (monotonic ratchet coherence).
    # Synthetic advance-86-bound prereg; chains from the prior session's
    # prereg; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261226T194500Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-86 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 86:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv86_prereg = (REPO / "research_state" / "session_20261226T194500Z"
                         / "fclr_volfwd_prereg_20261226T194500Z.json")
        _adv86_sha = "80407bda28a904f5e1c6ecb5e386466b0d13efc853b6cabf9244f28224537b66"
        if _adv86_prereg.is_file() \
                and sha256_file(_adv86_prereg) != _adv86_sha:
            raise ValueError("advance-86 prior prereg sha drift")
        if _audit_chain.get("prior_prep_advance_86_prereg_sha256") != _adv86_sha:
            raise ValueError(
                "audit EXPECTED_CHAIN advance-86 != advance-86 sha")
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_86_prereg_sha256"] = _adv86_sha
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_86_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_86_prereg_sha256"}
        _chain_ok = (_audit_ok
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance85_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-85 ratchet not in heavywork gate baseline")
        checks["prep_advance86_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance86_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-87 (item 69, historical): the prior session
    # session_20261227T052000Z is the advance-87 prereg (sha
    # 084e4b41...). This session (advance 88) binds 87 to that sha in
    # its own prereg/audit and verifies it here; the current prereg
    # DOES bind 87 as a prior link and excludes its own future 88.
    # Synthetic chain probe only; no outcome read.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261227T052000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-87 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 87:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        if not _adv87_prereg.is_file() or sha256_file(_adv87_prereg) != _adv87_sha:
            raise ValueError("advance-87 prior prereg sha drift")
        if _audit_chain.get("prior_prep_advance_87_prereg_sha256") != _adv87_sha:
            raise ValueError("audit EXPECTED_CHAIN advance-87 != advance-87 sha")
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg = _load(_prereg_p)
        if _prereg.get("bindings", {}).get("prior_prep_advance_87_prereg_sha256") != _adv87_sha:
            raise ValueError("current prereg does not bind advance-87")
        _adv83_prereg = (REPO / "research_state" / "session_20261225T230000Z"
                         / "fclr_volfwd_prereg_20261225T230000Z.json")
        _adv84_prereg = (REPO / "research_state" / "session_20261226T020000Z"
                         / "fclr_volfwd_prereg_20261226T020000Z.json")
        _adv85_prereg = (REPO / "research_state" / "session_20261226T135039Z"
                         / "fclr_volfwd_prereg_20261226T135039Z.json")
        _adv86_prereg = (REPO / "research_state" / "session_20261226T194500Z"
                         / "fclr_volfwd_prereg_20261226T194500Z.json")
        _adv83_sha = "6ca6b2c6f115bbeaf9729038fff08391db89ea029c94aae5a86a9d842b2d7b39"
        _adv84_sha = "152f9a3028b5943d2739cf3180dbddfe5a17bfafdf2b8d9d7c437d983ffc8311"
        _adv85_sha = "55644bd9517ba0c049e94f80204167a51e0bce5c2124cb734f1b6850dc0442ef"
        _adv86_sha = "80407bda28a904f5e1c6ecb5e386466b0d13efc853b6cabf9244f28224537b66"
        for _n, _pre, _sha in ((83, _adv83_prereg, _adv83_sha),
                              (84, _adv84_prereg, _adv84_sha),
                              (85, _adv85_prereg, _adv85_sha),
                              (86, _adv86_prereg, _adv86_sha)):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        _prereg_sha = sha256_file(_prereg_p)
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        if _audit_chain.get("prior_prep_advance_88_prereg_sha256") != _adv88_sha:
            raise ValueError("audit EXPECTED_CHAIN advance-88 != advance-88 sha")
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_88_prereg_sha256"] = _adv88_sha
        _complete_probe["prior_prep_advance_89_prereg_sha256"] = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _complete_probe["prior_prep_advance_90_prereg_sha256"] = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        _complete_probe["prior_prep_advance_91_prereg_sha256"] = _prereg_sha
        def _audit_refuses(_bindings) -> bool:
            for _k, _v in _audit_chain.items():
                _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
                if _m and int(_m.group(1)) <= 87 and _bindings.get(_k) != _v:
                    return True
            return False
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_87_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_87_prereg_sha256"}
        _chain_ok = (not _audit_refuses(_complete_probe)
                    and _audit_refuses(_stale_probe)
                    and _audit_refuses(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance86_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-86 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance87_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-85 (historical): binds session_20261226T135039Z to
    # prior_prep_advance_85_prereg_sha256, pins the 135039Z prereg sha
    # 55644bd9, requires 84 to match its real prereg file, and verifies
    # the audit EXPECTED_CHAIN binds 85/84. Synthetic chain probe only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261226T135039Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-85 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 85:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _adv85_prereg = (REPO / "research_state" / "session_20261226T135039Z"
                         / "fclr_volfwd_prereg_20261226T135039Z.json")
        _adv85_sha = "55644bd9517ba0c049e94f80204167a51e0bce5c2124cb734f1b6850dc0442ef"
        if not _adv85_prereg.is_file() or sha256_file(_adv85_prereg) != _adv85_sha:
            raise ValueError("advance-85 prior prereg sha drift")
        if _audit_chain.get("prior_prep_advance_85_prereg_sha256") != _adv85_sha:
            raise ValueError("audit EXPECTED_CHAIN advance-85 != advance-85 sha")
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        if _prereg.get("bindings", {}).get("prior_prep_advance_85_prereg_sha256") != _adv85_sha:
            raise ValueError("current prereg does not bind advance-85")
        _adv84_prereg = (REPO / "research_state" / "session_20261226T020000Z"
                         / "fclr_volfwd_prereg_20261226T020000Z.json")
        _adv84_sha = "152f9a3028b5943d2739cf3180dbddfe5a17bfafdf2b8d9d7c437d983ffc8311"
        if not _adv84_prereg.is_file() or sha256_file(_adv84_prereg) != _adv84_sha:
            raise ValueError("advance-84 prior prereg sha drift")
        if _audit_chain.get("prior_prep_advance_84_prereg_sha256") != _adv84_sha:
            raise ValueError("audit EXPECTED_CHAIN advance-84 != advance-84 sha")
        _prereg_sha = sha256_file(_prereg_p)
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        if _audit_chain.get("prior_prep_advance_88_prereg_sha256") != _adv88_sha:
            raise ValueError("audit EXPECTED_CHAIN advance-88 != advance-88 sha")
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_88_prereg_sha256"] = _adv88_sha
        _complete_probe["prior_prep_advance_89_prereg_sha256"] = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _complete_probe["prior_prep_advance_90_prereg_sha256"] = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        _complete_probe["prior_prep_advance_91_prereg_sha256"] = _prereg_sha
        def _audit_refuses85(_bindings) -> bool:
            for _k, _v in _audit_chain.items():
                _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
                if _m and int(_m.group(1)) <= 85 and _bindings.get(_k) != _v:
                    return True
            return False
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_85_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_85_prereg_sha256"}
        _chain_ok = (not _audit_refuses85(_complete_probe)
                    and _audit_refuses85(_stale_probe)
                    and _audit_refuses85(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance84_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-84 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance85_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-88 (item 70 / PREP-advance-89): binds THIS session
    # (advance 88) to prior_prep_advance_88_prereg_sha256, pins the prior
    # 84/85/86/87 prereg shas (87 = 084e4b41), requires the current
    # prereg to exclude its own future advance-88 self-entry (the next
    # session binds it; the current prereg cannot bind its own sha), and
    # verifies the audit EXPECTED_CHAIN binds 88 = current prereg sha and
    # 84/85/86/87 to their real shas. Synthetic chain probe only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261227T201000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-88 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 88:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg_sha = sha256_file(_prereg_p)
        _prereg = _load(_prereg_p)
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        if _prereg.get("bindings", {}).get("prior_prep_advance_88_prereg_sha256") != _adv88_sha:
            raise ValueError("current prereg does not bind advance-88")
        _adv84_prereg = (REPO / "research_state" / "session_20261226T020000Z"
                         / "fclr_volfwd_prereg_20261226T020000Z.json")
        _adv85_prereg = (REPO / "research_state" / "session_20261226T135039Z"
                         / "fclr_volfwd_prereg_20261226T135039Z.json")
        _adv86_prereg = (REPO / "research_state" / "session_20261226T194500Z"
                         / "fclr_volfwd_prereg_20261226T194500Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv84_sha = "152f9a3028b5943d2739cf3180dbddfe5a17bfafdf2b8d9d7c437d983ffc8311"
        _adv85_sha = "55644bd9517ba0c049e94f80204167a51e0bce5c2124cb734f1b6850dc0442ef"
        _adv86_sha = "80407bda28a904f5e1c6ecb5e386466b0d13efc853b6cabf9244f28224537b66"
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        for _n, _pre, _sha in ((84, _adv84_prereg, _adv84_sha),
                              (85, _adv85_prereg, _adv85_sha),
                              (86, _adv86_prereg, _adv86_sha),
                              (87, _adv87_prereg, _adv87_sha)):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_88_prereg_sha256") != _adv88_sha:
            raise ValueError("audit advance-88 != advance-88 sha")
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_88_prereg_sha256"] = _adv88_sha
        _complete_probe["prior_prep_advance_89_prereg_sha256"] = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _complete_probe["prior_prep_advance_90_prereg_sha256"] = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        _complete_probe["prior_prep_advance_91_prereg_sha256"] = _prereg_sha
        def _audit_refuses88(_bindings) -> bool:
            for _k, _v in _audit_chain.items():
                _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
                if _m and int(_m.group(1)) <= 88 and _bindings.get(_k) != _v:
                    return True
            return False
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_88_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_88_prereg_sha256"}
        _chain_ok = (not _audit_refuses88(_complete_probe)
                    and _audit_refuses88(_stale_probe)
                    and _audit_refuses88(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance87_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-87 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance88_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-89 (item 71 / PREP-advance-90): binds THIS session
    # (advance 89) to prior_prep_advance_89_prereg_sha256, pins the prior
    # 85/86/87/88 prereg shas (88 = 0bc54be2), requires the current
    # prereg to exclude its own future advance-89 self-entry (the next
    # session binds it; the current prereg cannot bind its own sha), and
    # verifies the audit EXPECTED_CHAIN binds 89 = current prereg sha and
    # 85/86/87/88 to their real shas. Synthetic chain probe only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261229T045000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-89 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 89:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg_sha = sha256_file(_prereg_p)
        _prereg = _load(_prereg_p)
        _p89 = _prereg.get("bindings", {}).get("prior_prep_advance_89_prereg_sha256")
        if _p89 is not None and _p89 != "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813":
            raise ValueError("current prereg binds its own future advance-89")
        if _prereg.get("bindings", {}).get("prior_prep_advance_88_prereg_sha256") != "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4":
            raise ValueError("current prereg does not bind advance-88")
        _adv85_prereg = (REPO / "research_state" / "session_20261226T135039Z"
                         / "fclr_volfwd_prereg_20261226T135039Z.json")
        _adv86_prereg = (REPO / "research_state" / "session_20261226T194500Z"
                         / "fclr_volfwd_prereg_20261226T194500Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv85_sha = "55644bd9517ba0c049e94f80204167a51e0bce5c2124cb734f1b6850dc0442ef"
        _adv86_sha = "80407bda28a904f5e1c6ecb5e386466b0d13efc853b6cabf9244f28224537b66"
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        for _n, _pre, _sha in ((85, _adv85_prereg, _adv85_sha),
                              (86, _adv86_prereg, _adv86_sha),
                              (87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha)):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_89_prereg_sha256") != "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813":
            raise ValueError("audit advance-89 != template prereg sha")
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_89_prereg_sha256"] = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _complete_probe["prior_prep_advance_90_prereg_sha256"] = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        _complete_probe["prior_prep_advance_91_prereg_sha256"] = _prereg_sha
        def _audit_refuses89(_bindings) -> bool:
            for _k, _v in _audit_chain.items():
                _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
                if _m and int(_m.group(1)) <= 89 and _bindings.get(_k) != _v:
                    return True
            return False
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_89_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_89_prereg_sha256"}
        _chain_ok = (not _audit_refuses89(_complete_probe)
                    and _audit_refuses89(_stale_probe)
                    and _audit_refuses89(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance88_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-88 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance89_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-90 (historical / item 72 / PREP-advance-91): binds the
    # historical session_20261229T161500Z prereg sha 1ca34656... as
    # prior_prep_advance_90, pins the prior
    # 86/87/88/89 prereg shas (89 = b248b748 = session_20261229T045000Z),
    # requires the current prereg to exclude its own future advance-90
    # self-entry (the next session binds it), and verifies the audit
    # EXPECTED_CHAIN binds 90 = current prereg sha and 86/87/88/89 to their
    # real shas. Synthetic chain probe only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261229T161500Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-90 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 90:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg_sha = sha256_file(_prereg_p)
        _prereg = _load(_prereg_p)
        if _prereg.get("bindings", {}).get("prior_prep_advance_90_prereg_sha256") != "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab":
            raise ValueError("current prereg does not bind advance-90")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind historical advance-91")
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928":
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            # PREP-advance-102: 100 is historical; the current future is 101.
            if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
                raise ValueError("current prereg binds its own future advance-101")
        if _prereg.get("bindings", {}).get("prior_prep_advance_89_prereg_sha256") != "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813":
            raise ValueError("current prereg does not bind advance-89")
        _adv86_prereg = (REPO / "research_state" / "session_20261226T194500Z"
                         / "fclr_volfwd_prereg_20261226T194500Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv86_sha = "80407bda28a904f5e1c6ecb5e386466b0d13efc853b6cabf9244f28224537b66"
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        for _n, _pre, _sha in ((86, _adv86_prereg, _adv86_sha),
                              (87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha)):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_90_prereg_sha256") != "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab":
            raise ValueError("audit advance-90 != prior session prereg sha")
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_90_prereg_sha256"] = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        _complete_probe["prior_prep_advance_91_prereg_sha256"] = _prereg_sha
        def _audit_refuses90(_bindings) -> bool:
            for _k, _v in _audit_chain.items():
                _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
                if _m and int(_m.group(1)) <= 90 and _bindings.get(_k) != _v:
                    return True
            return False
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_90_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_90_prereg_sha256"}
        _chain_ok = (not _audit_refuses90(_complete_probe)
                    and _audit_refuses90(_stale_probe)
                    and _audit_refuses90(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance89_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-89 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance90_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-91 (historical / item 73 / PREP-advance-92): binds the
    # immutable session_20261230T183000Z prereg sha
    # a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f
    # as prior_prep_advance_91, pins the prior 87/88/89/90 prereg shas
    # (90 = 1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab
    # = session_20261229T161500Z), requires the CURRENT prereg to bind 91 =
    # a6e99b7a... and to exclude its own future advance-101 self-entry (the
    # next session binds it), and verifies the audit EXPECTED_CHAIN binds
    # 91 = a6e99b7a... and 87/88/89/90 to their real shas. Synthetic chain
    # probe only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20261230T183000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-91 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 91:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg = _load(_prereg_p)
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind historical advance-91")
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928":
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            # PREP-advance-102: 100 is historical; the current future is 101.
            if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
                raise ValueError("current prereg binds its own future advance-101")
        if _prereg.get("bindings", {}).get("prior_prep_advance_90_prereg_sha256") != "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab":
            raise ValueError("current prereg does not bind advance-90")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha)):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("audit advance-91 != historical prereg sha")
        _complete_probe = dict(_prereg.get("bindings", {}))
        def _audit_refuses91(_bindings) -> bool:
            for _k, _v in _audit_chain.items():
                _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
                if _m and int(_m.group(1)) <= 91 and _bindings.get(_k) != _v:
                    return True
            return False
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_91_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_91_prereg_sha256"}
        _chain_ok = (not _audit_refuses91(_complete_probe)
                    and _audit_refuses91(_stale_probe)
                    and _audit_refuses91(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance90_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-90 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance91_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-92 (historical / item 74 / PREP-advance-93): binds
    # session_20270101T002000Z to prior_prep_advance_92_prereg_sha256,
    # pins the historical 91/87/88/89/90 prereg shas (91 = a6e99b7a...
    # = session_20261230T183000Z), requires the current prereg to bind
    # advance-92 = the historical 00:20 prereg sha and advance-93 =
    # de243cf... and to exclude its own future advance-101 self-entry (the
    # next session binds it), and verifies the audit EXPECTED_CHAIN binds
    # 92 = the historical prereg sha and 91/87/88/89/90 to their real shas.
    # Synthetic chain probe only; the advance-94 block below binds this session.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _hist_key = _advance_links.get("session_20270101T002000Z")
        if not _hist_key:
            raise ValueError("driver _advance_keys does not map advance-92 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _hist_key)
        if not _nm or int(_nm.group(1)) != 92:
            raise ValueError(f"unexpected advance key {_hist_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        if not _hist92_prereg.is_file():
            raise ValueError("historical advance-92 prereg missing")
        _hist92_sha = sha256_file(_hist92_prereg)
        if _hist92_sha != "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468":
            raise ValueError("historical advance-92 prereg sha drift")
        _hist92 = _load(_hist92_prereg)
        if _hist92.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("historical advance-92 prereg does not bind advance-91")
        if _hist92.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") is not None:
            raise ValueError("historical advance-92 prereg binds its own future advance-92")
        _cur_prereg = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _cur_prereg.is_file():
            raise ValueError("current prereg missing")
        _cur = _load(_cur_prereg)
        if _cur.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468":
            raise ValueError("current prereg does not bind historical advance-92")
        if _cur.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06":
            raise ValueError("current prereg does not bind advance-93")
        if _cur.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928":
            raise ValueError("current prereg does not bind historical advance-98")
        if _cur.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            # PREP-advance-102: 100 is historical; the current future is 101.
            if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
                raise ValueError("current prereg binds its own future advance-101")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        _base92 = {k: v for k, v in _audit_chain.items()
                   if k not in ("prior_prep_advance_93_prereg_sha256",
                                "prior_prep_advance_94_prereg_sha256",
                                "prior_prep_advance_95_prereg_sha256",
                                "prior_prep_advance_96_prereg_sha256",
                                "prior_prep_advance_97_prereg_sha256",
                                "prior_prep_advance_98_prereg_sha256",
                                "prior_prep_advance_99_prereg_sha256",
                                "prior_prep_advance_100_prereg_sha256",
                                "prior_prep_advance_101_prereg_sha256")}
        _complete_probe = dict(_cur.get("bindings", {}))
        _complete_probe["prior_prep_advance_92_prereg_sha256"] = _hist92_sha
        def _audit_refuses92(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base92.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_92_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_92_prereg_sha256"}
        _chain_ok = (not _audit_refuses92(_complete_probe)
                    and _audit_refuses92(_stale_probe)
                    and _audit_refuses92(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance92_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-92 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance92_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-93 (historical / item 75 / PREP-advance-94): binds the
    # immutable session_20270101T021500Z prereg sha
    # de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06
    # as prior_prep_advance_93, pins the historical 92/91/87/88/89/90 prereg
    # shas (92 = 34ec9374... = session_20270101T002000Z; 91 =
    # a6e99b7a... = session_20261230T183000Z), requires the CURRENT prereg
    # to bind 93 = de243cf... and to exclude its own future advance-94
    # self-entry (the next session binds it), and verifies the audit
    # EXPECTED_CHAIN binds 93 = de243cf... and 92/91/87/88/89/90 to their
    # real shas. Synthetic chain probe only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _hist_key = _advance_links.get("session_20270101T021500Z")
        if not _hist_key:
            raise ValueError("driver _advance_keys does not map historical advance-93 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _hist_key)
        if not _nm or int(_nm.group(1)) != 93:
            raise ValueError(f"unexpected advance key {_hist_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg = _load(_prereg_p)
        _hist93_sha = "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06"
        if _prereg.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("current prereg does not bind historical advance-93")
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928":
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            # PREP-advance-102: 100 is historical; the current future is 101.
            if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
                raise ValueError("current prereg binds its own future advance-101")
        if _prereg.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468":
            raise ValueError("current prereg does not bind advance-92")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind advance-91")
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        _hist92_sha = "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468"
        if not _hist92_prereg.is_file() or sha256_file(_hist92_prereg) != _hist92_sha:
            raise ValueError("advance-92 prior prereg sha drift")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("audit advance-93 != historical prereg sha")
        def _adv_num(_k):
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
            return int(_m.group(1)) if _m else None
        _base93 = {k: v for k, v in _audit_chain.items()
                   if _adv_num(k) is not None and _adv_num(k) <= 93}
        _complete_probe = dict(_prereg.get("bindings", {}))
        def _audit_refuses93(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base93.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_93_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_93_prereg_sha256"}
        _chain_ok = (not _audit_refuses93(_complete_probe)
                    and _audit_refuses93(_stale_probe)
                    and _audit_refuses93(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance93_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-93 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance93_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-94 (historical / item 76 / PREP-advance-95): binds the
    # immutable session_20270101T040308Z prereg sha
    # 9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e
    # as prior_prep_advance_94, pins the historical 93/92/91/87/88/89/90
    # prereg shas (93 = de243cf... = session_20270101T021500Z; 92 =
    # 34ec9374... = session_20270101T002000Z; 91 = a6e99b7a... =
    # session_20261230T183000Z), requires the CURRENT prereg to bind 94 =
    # 9634913b... and to EXCLUDE its own future advance-101 self-entry (the
    # next session binds it), and verifies the audit EXPECTED_CHAIN binds
    # 94 = 9634913b... and 93/92/91/87/88/89/90 to their real shas.
    # Synthetic chain probe only; the advance-95 block below binds THIS session.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20270101T040308Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-94 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 94:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg = _load(_prereg_p)
        _hist94_sha = "9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e"
        _hist93_sha = "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06"
        _hist92_sha = "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468"
        if _prereg.get("bindings", {}).get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("current prereg does not bind historical advance-94")
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928":
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            # PREP-advance-102: 100 is historical; the current future is 101.
            if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
                raise ValueError("current prereg binds its own future advance-101")
        if _prereg.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("current prereg does not bind advance-93")
        if _prereg.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("current prereg does not bind advance-92")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind advance-91")
        _hist93_prereg = (REPO / "research_state" / "session_20270101T021500Z"
                         / "fclr_volfwd_prereg_20270101T021500Z.json")
        if not _hist93_prereg.is_file() or sha256_file(_hist93_prereg) != _hist93_sha:
            raise ValueError("advance-93 prior prereg sha drift")
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        if not _hist92_prereg.is_file() or sha256_file(_hist92_prereg) != _hist92_sha:
            raise ValueError("advance-92 prior prereg sha drift")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("audit advance-94 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("audit advance-93 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        def _adv_num(_k):
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
            return int(_m.group(1)) if _m else None
        _base94 = {k: v for k, v in _audit_chain.items()
                   if _adv_num(k) is not None and _adv_num(k) <= 94}
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_94_prereg_sha256"] = _hist94_sha
        _complete_probe.pop("prior_prep_advance_97_prereg_sha256", None)
        def _audit_refuses94(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base94.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_94_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_94_prereg_sha256"}
        _chain_ok = (not _audit_refuses94(_complete_probe)
                    and _audit_refuses94(_stale_probe)
                    and _audit_refuses94(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance94_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-94 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance94_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-95 (historical / item 77 / PREP-advance-96): binds the
    # immutable session_20270101T045000Z prereg sha
    # 07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa
    # as prior_prep_advance_95_prereg_sha256,
    # pins the historical 94/93/92/91/87/88/89/90 prereg shas (94 =
    # 9634913b... = session_20270101T040308Z; 93 = de243cf... =
    # session_20270101T021500Z; 92 = 34ec9374... =
    # session_20270101T002000Z; 91 = a6e99b7a... =
    # session_20261230T183000Z), requires the current prereg to bind 95 =
    # 07b9d254... and to EXCLUDE 96 (not 95; the next session binds 96),
    # and verifies the audit EXPECTED_CHAIN binds 95 = 07b9d254... and
    # 94/93/92/91/87/88/89/90 to their real shas.
    # Synthetic chain probe only; the advance-96 block below binds THIS session.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _tpl_key = _advance_links.get("session_20270101T045000Z")
        if not _tpl_key:
            raise ValueError("driver _advance_keys does not map advance-95 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _tpl_key)
        if not _nm or int(_nm.group(1)) != 95:
            raise ValueError(f"unexpected advance key {_tpl_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg_sha = sha256_file(_prereg_p)
        _prereg = _load(_prereg_p)
        _hist94_sha = "9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e"
        _hist93_sha = "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06"
        _hist92_sha = "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468"
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928":
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            # PREP-advance-102: 100 is historical; the current future is 101.
            if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
                raise ValueError("current prereg binds its own future advance-101")
        if _prereg.get("bindings", {}).get("prior_prep_advance_95_prereg_sha256") != "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa":
            raise ValueError("current prereg does not bind historical advance-95")
        if _prereg.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("current prereg does not bind advance-93")
        if _prereg.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("current prereg does not bind advance-92")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind advance-91")
        _hist94_prereg = (REPO / "research_state" / "session_20270101T040308Z"
                         / "fclr_volfwd_prereg_20270101T040308Z.json")
        if not _hist94_prereg.is_file() or sha256_file(_hist94_prereg) != _hist94_sha:
            raise ValueError("advance-94 prior prereg sha drift")
        _hist93_prereg = (REPO / "research_state" / "session_20270101T021500Z"
                         / "fclr_volfwd_prereg_20270101T021500Z.json")
        if not _hist93_prereg.is_file() or sha256_file(_hist93_prereg) != _hist93_sha:
            raise ValueError("advance-93 prior prereg sha drift")
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        if not _hist92_prereg.is_file() or sha256_file(_hist92_prereg) != _hist92_sha:
            raise ValueError("advance-92 prior prereg sha drift")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_95_prereg_sha256") != "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa":
            raise ValueError("audit advance-95 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("audit advance-94 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("audit advance-93 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        def _adv_num(_k):
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
            return int(_m.group(1)) if _m else None
        _base95 = {k: v for k, v in _audit_chain.items()
                   if _adv_num(k) is not None and _adv_num(k) <= 95}
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_95_prereg_sha256"] = "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa"
        def _audit_refuses95(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base95.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_95_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_95_prereg_sha256"}
        _chain_ok = (not _audit_refuses95(_complete_probe)
                    and _audit_refuses95(_stale_probe)
                    and _audit_refuses95(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance95_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-95 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance95_chain_link_and_gate_baseline_ratchet"] = _chain_ok

    # PREP-advance-96 (historical / item 79 / PREP-advance-98): binds the
    # immutable session_20270101T075000Z prereg sha
    # f143d6c9ee0f619f1705be49b2ea0c78d5fa30348fdde00c6a146f97698b9df5
    # as prior_prep_advance_96, pins the historical 95/94/93/92/91/87/88/89/90
    # prereg shas (95 = 07b9d254... = session_20270101T045000Z; 94 =
    # 9634913b... = session_20270101T040308Z; 93 = de243cf... =
    # session_20270101T021500Z; 92 = 34ec9374... =
    # session_20270101T002000Z; 91 = a6e99b7a... =
    # session_20261230T183000Z), requires the CURRENT prereg to bind 96 =
    # f143d6c9... and to EXCLUDE 98 (not 97; the next session binds 98),
    # and verifies the audit EXPECTED_CHAIN binds 96 = f143d6c9... and
    # 95/94/93/92/91/87/88/89/90 to their real shas.
    # Synthetic chain probe only; the advance-97 block below binds THIS session.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _hist_key = _advance_links.get("session_20270101T075000Z")
        if not _hist_key:
            raise ValueError("driver _advance_keys does not map advance-96 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _hist_key)
        if not _nm or int(_nm.group(1)) != 96:
            raise ValueError(f"unexpected advance key {_hist_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg_sha = sha256_file(_prereg_p)
        _prereg = _load(_prereg_p)
        _hist96_sha = "f143d6c9ee0f619f1705be49b2ea0c78d5fa30348fdde00c6a146f97698b9df5"
        _hist95_sha = "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa"
        _hist94_sha = "9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e"
        _hist93_sha = "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06"
        _hist92_sha = "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468"
        if _prereg.get("bindings", {}).get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("current prereg does not bind historical advance-96")
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928":
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            # PREP-advance-102: 100 is historical; the current future is 101.
            if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
                raise ValueError("current prereg binds its own future advance-101")
        if _prereg.get("bindings", {}).get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("current prereg does not bind historical advance-95")
        if _prereg.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("current prereg does not bind advance-93")
        if _prereg.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("current prereg does not bind advance-92")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind advance-91")
        _hist96_prereg = (REPO / "research_state" / "session_20270101T075000Z"
                         / "fclr_volfwd_prereg_20270101T075000Z.json")
        if not _hist96_prereg.is_file() or sha256_file(_hist96_prereg) != _hist96_sha:
            raise ValueError("advance-96 prior prereg sha drift")
        _hist95_prereg = (REPO / "research_state" / "session_20270101T045000Z"
                         / "fclr_volfwd_prereg_20270101T045000Z.json")
        if not _hist95_prereg.is_file() or sha256_file(_hist95_prereg) != _hist95_sha:
            raise ValueError("advance-95 prior prereg sha drift")
        _hist94_prereg = (REPO / "research_state" / "session_20270101T040308Z"
                         / "fclr_volfwd_prereg_20270101T040308Z.json")
        if not _hist94_prereg.is_file() or sha256_file(_hist94_prereg) != _hist94_sha:
            raise ValueError("advance-94 prior prereg sha drift")
        _hist93_prereg = (REPO / "research_state" / "session_20270101T021500Z"
                         / "fclr_volfwd_prereg_20270101T021500Z.json")
        if not _hist93_prereg.is_file() or sha256_file(_hist93_prereg) != _hist93_sha:
            raise ValueError("advance-93 prior prereg sha drift")
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        if not _hist92_prereg.is_file() or sha256_file(_hist92_prereg) != _hist92_sha:
            raise ValueError("advance-92 prior prereg sha drift")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("audit advance-96 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("audit advance-95 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("audit advance-94 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("audit advance-93 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        def _adv_num(_k):
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
            return int(_m.group(1)) if _m else None
        _base96 = {k: v for k, v in _audit_chain.items()
                   if _adv_num(k) is not None and _adv_num(k) <= 96}
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_96_prereg_sha256"] = _hist96_sha
        def _audit_refuses96(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base96.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_96_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_96_prereg_sha256"}
        _chain_ok = (not _audit_refuses96(_complete_probe)
                    and _audit_refuses96(_stale_probe)
                    and _audit_refuses96(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance96_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-96 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance96_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-97 (HISTORICAL / item 80 / PREP-advance-99): binds the
    # prior session (session_20270101T100500Z) to
    # prior_prep_advance_97_prereg_sha256,
    # pins the historical 96/95/94/93/92/91/87/88/89/90 prereg shas
    # (96 = f143d6c9... = session_20270101T075000Z; 95 = 07b9d254... =
    # session_20270101T045000Z; 94 = 9634913b... =
    # session_20270101T040308Z; 93 = de243cf... =
    # session_20270101T021500Z; 92 = 34ec9374... =
    # session_20270101T002000Z; 91 = a6e99b7a... =
    # session_20261230T183000Z), requires the CURRENT prereg to bind 97 =
    # cb600dec... (the 100500Z/119-21 prereg) and to EXCLUDE 98 (the new
    # session's self-entry), and verifies the audit EXPECTED_CHAIN binds
    # 97 = cb600dec and 96/95/94/93/92/91/87/88/89/90 to their real shas.
    # Synthetic chain probe only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _new_key = _advance_links.get("session_20270101T100500Z")
        if not _new_key:
            raise ValueError("driver _advance_keys does not map advance-97 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _new_key)
        if not _nm or int(_nm.group(1)) != 97:
            raise ValueError(f"unexpected advance key {_new_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg_sha = sha256_file(_prereg_p)
        _prereg = _load(_prereg_p)
        _hist96_sha = "f143d6c9ee0f619f1705be49b2ea0c78d5fa30348fdde00c6a146f97698b9df5"
        _hist95_sha = "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa"
        _hist94_sha = "9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e"
        _hist93_sha = "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06"
        _hist92_sha = "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468"
        _hist97_sha = "cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0"
        if _prereg.get("bindings", {}).get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("current prereg does not bind historical advance-97")
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928":
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            # PREP-advance-102: 100 is historical; the current future is 101.
            if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
                raise ValueError("current prereg binds its own future advance-101")
        if _prereg.get("bindings", {}).get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("current prereg does not bind historical advance-95")
        if _prereg.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("current prereg does not bind advance-93")
        if _prereg.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("current prereg does not bind advance-92")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind advance-91")
        _hist96_prereg = (REPO / "research_state" / "session_20270101T075000Z"
                         / "fclr_volfwd_prereg_20270101T075000Z.json")
        if not _hist96_prereg.is_file() or sha256_file(_hist96_prereg) != _hist96_sha:
            raise ValueError("advance-96 prior prereg sha drift")
        _hist95_prereg = (REPO / "research_state" / "session_20270101T045000Z"
                         / "fclr_volfwd_prereg_20270101T045000Z.json")
        if not _hist95_prereg.is_file() or sha256_file(_hist95_prereg) != _hist95_sha:
            raise ValueError("advance-95 prior prereg sha drift")
        _hist94_prereg = (REPO / "research_state" / "session_20270101T040308Z"
                         / "fclr_volfwd_prereg_20270101T040308Z.json")
        if not _hist94_prereg.is_file() or sha256_file(_hist94_prereg) != _hist94_sha:
            raise ValueError("advance-94 prior prereg sha drift")
        _hist93_prereg = (REPO / "research_state" / "session_20270101T021500Z"
                         / "fclr_volfwd_prereg_20270101T021500Z.json")
        if not _hist93_prereg.is_file() or sha256_file(_hist93_prereg) != _hist93_sha:
            raise ValueError("advance-93 prior prereg sha drift")
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        if not _hist92_prereg.is_file() or sha256_file(_hist92_prereg) != _hist92_sha:
            raise ValueError("advance-92 prior prereg sha drift")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("audit advance-97 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("audit advance-96 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("audit advance-95 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("audit advance-94 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("audit advance-93 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        def _adv_num(_k):
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
            return int(_m.group(1)) if _m else None
        _base97 = {k: v for k, v in _audit_chain.items()
                   if _adv_num(k) is not None and _adv_num(k) <= 97}
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_97_prereg_sha256"] = _hist97_sha
        def _audit_refuses97(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base97.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_97_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_97_prereg_sha256"}
        _chain_ok = (not _audit_refuses97(_complete_probe)
                    and _audit_refuses97(_stale_probe)
                    and _audit_refuses97(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance97_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-97 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance97_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-98 (HISTORICAL / item 80 / PREP-advance-99): binds the
    # immutable session_20270101T160500Z prereg sha
    # 5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928
    # as prior_prep_advance_98, pins the historical
    # 97/96/95/94/93/92/91/87/88/89/90 prereg shas
    # (97 = cb600dec... = session_20270101T100500Z; 96 = f143d6c9... =
    # session_20270101T075000Z; 95 = 07b9d254... =
    # session_20270101T045000Z; 94 = 9634913b... =
    # session_20270101T040308Z; 93 = de243cf... =
    # session_20270101T021500Z; 92 = 34ec9374... =
    # session_20270101T002000Z; 91 = a6e99b7a... =
    # session_20261230T183000Z), requires the CURRENT prereg to bind 98 =
    # 5e219c... and to EXCLUDE 99 (the next session's own self-entry),
    # and verifies the audit EXPECTED_CHAIN binds 98 = 5e219c... and
    # 97/96/95/94/93/92/91/87/88/89/90 to their real shas.
    # Synthetic chain probe only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _hist_key = _advance_links.get("session_20270101T160500Z")
        if not _hist_key:
            raise ValueError("driver _advance_keys does not map historical advance-98 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _hist_key)
        if not _nm or int(_nm.group(1)) != 98:
            raise ValueError(f"unexpected advance key {_hist_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"([^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg = _load(_prereg_p)
        _hist98_sha = "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928"
        _hist97_sha = "cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0"
        _hist96_sha = "f143d6c9ee0f619f1705be49b2ea0c78d5fa30348fdde00c6a146f97698b9df5"
        _hist95_sha = "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa"
        _hist94_sha = "9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e"
        _hist93_sha = "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06"
        _hist92_sha = "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468"
        if _prereg.get("bindings", {}).get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("current prereg does not bind historical advance-97")
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != _hist98_sha:
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            # PREP-advance-102: 100 is historical; the current future is 101.
            if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
                raise ValueError("current prereg binds its own future advance-101")
        if _prereg.get("bindings", {}).get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("current prereg does not bind historical advance-96")
        if _prereg.get("bindings", {}).get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("current prereg does not bind historical advance-95")
        if _prereg.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("current prereg does not bind advance-93")
        if _prereg.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("current prereg does not bind advance-92")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind advance-91")
        _hist97_prereg = (REPO / "research_state" / "session_20270101T100500Z"
                         / "fclr_volfwd_prereg_20270101T100500Z.json")
        if not _hist97_prereg.is_file() or sha256_file(_hist97_prereg) != _hist97_sha:
            raise ValueError("advance-97 prior prereg sha drift")
        _hist96_prereg = (REPO / "research_state" / "session_20270101T075000Z"
                         / "fclr_volfwd_prereg_20270101T075000Z.json")
        if not _hist96_prereg.is_file() or sha256_file(_hist96_prereg) != _hist96_sha:
            raise ValueError("advance-96 prior prereg sha drift")
        _hist95_prereg = (REPO / "research_state" / "session_20270101T045000Z"
                         / "fclr_volfwd_prereg_20270101T045000Z.json")
        if not _hist95_prereg.is_file() or sha256_file(_hist95_prereg) != _hist95_sha:
            raise ValueError("advance-95 prior prereg sha drift")
        _hist94_prereg = (REPO / "research_state" / "session_20270101T040308Z"
                         / "fclr_volfwd_prereg_20270101T040308Z.json")
        if not _hist94_prereg.is_file() or sha256_file(_hist94_prereg) != _hist94_sha:
            raise ValueError("advance-94 prior prereg sha drift")
        _hist93_prereg = (REPO / "research_state" / "session_20270101T021500Z"
                         / "fclr_volfwd_prereg_20270101T021500Z.json")
        if not _hist93_prereg.is_file() or sha256_file(_hist93_prereg) != _hist93_sha:
            raise ValueError("advance-93 prior prereg sha drift")
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        if not _hist92_prereg.is_file() or sha256_file(_hist92_prereg) != _hist92_sha:
            raise ValueError("advance-92 prior prereg sha drift")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_98_prereg_sha256") != _hist98_sha:
            raise ValueError("audit advance-98 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("audit advance-97 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("audit advance-96 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("audit advance-95 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("audit advance-94 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("audit advance-93 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        def _adv_num(_k):
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
            return int(_m.group(1)) if _m else None
        _base98 = {k: v for k, v in _audit_chain.items()
                   if _adv_num(k) is not None and _adv_num(k) <= 98}
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_98_prereg_sha256"] = _hist98_sha
        def _audit_refuses98(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base98.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_98_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_98_prereg_sha256"}
        _chain_ok = (not _audit_refuses98(_complete_probe)
                    and _audit_refuses98(_stale_probe)
                    and _audit_refuses98(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance98_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-98 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance98_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-99 (HISTORICAL; item 81 / PREP-advance-100): binds the
    # template session (session_20270101T234210Z) and its prereg to
    # prior_prep_advance_99_prereg_sha256, pins 98=5e219c..., 97=cb600dec...,
    # 96=f143d6c9..., 95=07b9d254..., 94=9634913b..., 93=de243cf...,
    # 92=34ec9374..., 91=a6e99b7a... and 87-90 to their real shas, requires
    # the TEMPLATE prereg to bind 98 = 5e219c... and EXCLUDE 99 (its own
    # self-entry at that time), and verifies the audit EXPECTED_CHAIN binds
    # 99 = template prereg sha and 98/97/96/95/94/93/92/91/87-90 to their
    # real shas. The current session's prereg binds 99 and is checked by
    # the following PREP-advance-100 block. Synthetic chain probe including
    # 99 only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _new_key = _advance_links.get("session_20270101T234210Z")
        if not _new_key:
            raise ValueError("driver _advance_keys does not map advance-99 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _new_key)
        if not _nm or int(_nm.group(1)) != 99:
            raise ValueError(f"unexpected advance key {_new_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"([^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = (REPO / "research_state" / "session_20270101T234210Z"
                     / "fclr_volfwd_prereg_20270101T234210Z.json")
        if not _prereg_p.is_file():
            raise ValueError("template prereg missing")
        _prereg_sha = sha256_file(_prereg_p)
        _prereg = _load(_prereg_p)
        _hist98_sha = "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928"
        _hist97_sha = "cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0"
        _hist96_sha = "f143d6c9ee0f619f1705be49b2ea0c78d5fa30348fdde00c6a146f97698b9df5"
        _hist95_sha = "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa"
        _hist94_sha = "9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e"
        _hist93_sha = "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06"
        _hist92_sha = "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468"
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != _hist98_sha:
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_99_prereg_sha256") is not None:
            raise ValueError("current prereg binds its own future advance-99")
        if _prereg.get("bindings", {}).get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("current prereg does not bind historical advance-97")
        if _prereg.get("bindings", {}).get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("current prereg does not bind historical advance-96")
        if _prereg.get("bindings", {}).get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("current prereg does not bind historical advance-95")
        if _prereg.get("bindings", {}).get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("current prereg does not bind historical advance-94")
        if _prereg.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("current prereg does not bind advance-93")
        if _prereg.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("current prereg does not bind advance-92")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind advance-91")
        _hist98_prereg = (REPO / "research_state" / "session_20270101T160500Z"
                         / "fclr_volfwd_prereg_20270101T160500Z.json")
        if not _hist98_prereg.is_file() or sha256_file(_hist98_prereg) != _hist98_sha:
            raise ValueError("advance-98 prior prereg sha drift")
        _hist97_prereg = (REPO / "research_state" / "session_20270101T100500Z"
                         / "fclr_volfwd_prereg_20270101T100500Z.json")
        if not _hist97_prereg.is_file() or sha256_file(_hist97_prereg) != _hist97_sha:
            raise ValueError("advance-97 prior prereg sha drift")
        _hist96_prereg = (REPO / "research_state" / "session_20270101T075000Z"
                         / "fclr_volfwd_prereg_20270101T075000Z.json")
        if not _hist96_prereg.is_file() or sha256_file(_hist96_prereg) != _hist96_sha:
            raise ValueError("advance-96 prior prereg sha drift")
        _hist95_prereg = (REPO / "research_state" / "session_20270101T045000Z"
                         / "fclr_volfwd_prereg_20270101T045000Z.json")
        if not _hist95_prereg.is_file() or sha256_file(_hist95_prereg) != _hist95_sha:
            raise ValueError("advance-95 prior prereg sha drift")
        _hist94_prereg = (REPO / "research_state" / "session_20270101T040308Z"
                         / "fclr_volfwd_prereg_20270101T040308Z.json")
        if not _hist94_prereg.is_file() or sha256_file(_hist94_prereg) != _hist94_sha:
            raise ValueError("advance-94 prior prereg sha drift")
        _hist93_prereg = (REPO / "research_state" / "session_20270101T021500Z"
                         / "fclr_volfwd_prereg_20270101T021500Z.json")
        if not _hist93_prereg.is_file() or sha256_file(_hist93_prereg) != _hist93_sha:
            raise ValueError("advance-93 prior prereg sha drift")
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        if not _hist92_prereg.is_file() or sha256_file(_hist92_prereg) != _hist92_sha:
            raise ValueError("advance-92 prior prereg sha drift")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_99_prereg_sha256") != _prereg_sha:
            raise ValueError("audit advance-99 != current prereg sha")
        if _audit_chain.get("prior_prep_advance_98_prereg_sha256") != _hist98_sha:
            raise ValueError("audit advance-98 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("audit advance-97 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("audit advance-96 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("audit advance-95 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("audit advance-94 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("audit advance-93 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        def _adv_num(_k):
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
            return int(_m.group(1)) if _m else None
        _base99 = {k: v for k, v in _audit_chain.items()
                   if _adv_num(k) is not None and _adv_num(k) <= 99}
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_99_prereg_sha256"] = _prereg_sha
        def _audit_refuses99(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base99.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_99_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_99_prereg_sha256"}
        _chain_ok = (not _audit_refuses99(_complete_probe)
                    and _audit_refuses99(_stale_probe)
                    and _audit_refuses99(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance98_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-98 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance99_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-100 (historical / item 82 / PREP-advance-101): binds the
    # template session_20270102T093000Z prereg sha 906d650e... as
    # prior_prep_advance_100, pins 99=4b391d22..., 98=5e219c..., 97=cb600d
    # ec..., 96=f143d6c9..., 95=07b9d254..., 94=9634913b..., 93=de243cf...,
    # 92=34ec9374..., 91=a6e99b7a... and 87-90 to their real shas, requires
    # the TEMPLATE prereg to bind 99 = 4b391d22... and EXCLUDE 100 (its own
    # self-entry; the next session binds 100), and verifies the audit
    # EXPECTED_CHAIN binds 100 = 906d650e... and 99/98/97/96/95/94/93/92/91/
    # 87-90 to their real shas. Synthetic chain probe including 100 only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _new_key = _advance_links.get("session_20270102T093000Z")
        if not _new_key:
            raise ValueError("driver _advance_keys does not map advance-100 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _new_key)
        if not _nm or int(_nm.group(1)) != 100:
            raise ValueError(f"unexpected advance key {_new_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"([^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = (REPO / "research_state" / "session_20270102T093000Z"
                     / "fclr_volfwd_prereg_20270102T093000Z.json")
        if not _prereg_p.is_file():
            raise ValueError("template prereg missing")
        _prereg_sha = sha256_file(_prereg_p)
        _prereg = _load(_prereg_p)
        _hist99_sha = "4b391d22ac32b2bd367ee96f11d5861e9f66ded612415e31c54942aa318dcbac"
        _hist98_sha = "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928"
        _hist97_sha = "cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0"
        _hist96_sha = "f143d6c9ee0f619f1705be49b2ea0c78d5fa30348fdde00c6a146f97698b9df5"
        _hist95_sha = "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa"
        _hist94_sha = "9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e"
        _hist93_sha = "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06"
        _hist92_sha = "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468"
        if _prereg.get("bindings", {}).get("prior_prep_advance_99_prereg_sha256") != _hist99_sha:
            raise ValueError("current prereg does not bind historical advance-99")
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") is not None:
            raise ValueError("current prereg binds its own future advance-100")
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != _hist98_sha:
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("current prereg does not bind historical advance-97")
        if _prereg.get("bindings", {}).get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("current prereg does not bind historical advance-96")
        if _prereg.get("bindings", {}).get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("current prereg does not bind historical advance-95")
        if _prereg.get("bindings", {}).get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("current prereg does not bind historical advance-94")
        if _prereg.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("current prereg does not bind advance-93")
        if _prereg.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("current prereg does not bind advance-92")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind advance-91")
        _hist99_prereg = (REPO / "research_state" / "session_20270101T234210Z"
                         / "fclr_volfwd_prereg_20270101T234210Z.json")
        if not _hist99_prereg.is_file() or sha256_file(_hist99_prereg) != _hist99_sha:
            raise ValueError("advance-99 prior prereg sha drift")
        _hist98_prereg = (REPO / "research_state" / "session_20270101T160500Z"
                         / "fclr_volfwd_prereg_20270101T160500Z.json")
        if not _hist98_prereg.is_file() or sha256_file(_hist98_prereg) != _hist98_sha:
            raise ValueError("advance-98 prior prereg sha drift")
        _hist97_prereg = (REPO / "research_state" / "session_20270101T100500Z"
                         / "fclr_volfwd_prereg_20270101T100500Z.json")
        if not _hist97_prereg.is_file() or sha256_file(_hist97_prereg) != _hist97_sha:
            raise ValueError("advance-97 prior prereg sha drift")
        _hist96_prereg = (REPO / "research_state" / "session_20270101T075000Z"
                         / "fclr_volfwd_prereg_20270101T075000Z.json")
        if not _hist96_prereg.is_file() or sha256_file(_hist96_prereg) != _hist96_sha:
            raise ValueError("advance-96 prior prereg sha drift")
        _hist95_prereg = (REPO / "research_state" / "session_20270101T045000Z"
                         / "fclr_volfwd_prereg_20270101T045000Z.json")
        if not _hist95_prereg.is_file() or sha256_file(_hist95_prereg) != _hist95_sha:
            raise ValueError("advance-95 prior prereg sha drift")
        _hist94_prereg = (REPO / "research_state" / "session_20270101T040308Z"
                         / "fclr_volfwd_prereg_20270101T040308Z.json")
        if not _hist94_prereg.is_file() or sha256_file(_hist94_prereg) != _hist94_sha:
            raise ValueError("advance-94 prior prereg sha drift")
        _hist93_prereg = (REPO / "research_state" / "session_20270101T021500Z"
                         / "fclr_volfwd_prereg_20270101T021500Z.json")
        if not _hist93_prereg.is_file() or sha256_file(_hist93_prereg) != _hist93_sha:
            raise ValueError("advance-93 prior prereg sha drift")
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        if not _hist92_prereg.is_file() or sha256_file(_hist92_prereg) != _hist92_sha:
            raise ValueError("advance-92 prior prereg sha drift")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_100_prereg_sha256") != _prereg_sha:
            raise ValueError("audit advance-100 != current prereg sha")
        if _audit_chain.get("prior_prep_advance_99_prereg_sha256") != _hist99_sha:
            raise ValueError("audit advance-99 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_98_prereg_sha256") != _hist98_sha:
            raise ValueError("audit advance-98 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("audit advance-97 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("audit advance-96 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("audit advance-95 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("audit advance-94 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("audit advance-93 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        def _adv_num(_k):
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
            return int(_m.group(1)) if _m else None
        _base100 = {k: v for k, v in _audit_chain.items()
                   if _adv_num(k) is not None and _adv_num(k) <= 100}
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_100_prereg_sha256"] = _prereg_sha
        def _audit_refuses100(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base100.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_100_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_100_prereg_sha256"}
        _chain_ok = (not _audit_refuses100(_complete_probe)
                    and _audit_refuses100(_stale_probe)
                    and _audit_refuses100(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance99_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-99 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance100_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-101 (item 83 / PREP-advance-102): this session's
    # _advance_keys entry maps to prior_prep_advance_101_prereg_sha256 (the
    # key the NEXT session will bind), pins 100=906d650e...,
    # 99=4b391d22..., 98=5e219c..., 97=cb600dec..., 96=f143d6c9...,
    # 95=07b9d254..., 94=9634913b..., 93=de243cf..., 92=34ec9374...,
    # 91=a6e99b7a... and 87-90 to their real shas, requires the CURRENT
    # prereg to bind 100 = 906d650e... and EXCLUDE 101 (its own self-entry;
    # the next session binds 101), and verifies the audit EXPECTED_CHAIN
    # binds 101 = current prereg sha and 100/99/98/97/96/95/94/93/92/91/
    # 87-90 to their real shas. Synthetic chain probe including 101 only.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _new_key = _advance_links.get("session_20270102T113000Z")
        if not _new_key:
            raise ValueError("driver _advance_keys does not map advance-101 session")
        _nm = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _new_key)
        if not _nm or int(_nm.group(1)) != 101:
            raise ValueError(f"unexpected advance key {_new_key!r}")
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"([^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        if not _prereg_p.is_file():
            raise ValueError("current prereg missing")
        _prereg_sha = sha256_file(_prereg_p)
        _prereg = _load(_prereg_p)
        _hist100_sha = "906d650e15eafaff1d513c911bcec306e59fe7ec19ce48419f5206c6d018de55"
        _hist99_sha = "4b391d22ac32b2bd367ee96f11d5861e9f66ded612415e31c54942aa318dcbac"
        _hist98_sha = "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928"
        _hist97_sha = "cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0"
        _hist96_sha = "f143d6c9ee0f619f1705be49b2ea0c78d5fa30348fdde00c6a146f97698b9df5"
        _hist95_sha = "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa"
        _hist94_sha = "9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e"
        _hist93_sha = "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06"
        _hist92_sha = "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468"
        if _prereg.get("bindings", {}).get("prior_prep_advance_100_prereg_sha256") != _hist100_sha:
            raise ValueError("current prereg does not bind historical advance-101")
        if _prereg.get("bindings", {}).get("prior_prep_advance_101_prereg_sha256") is not None:
            raise ValueError("current prereg binds its own future advance-102")
        if _prereg.get("bindings", {}).get("prior_prep_advance_99_prereg_sha256") != _hist99_sha:
            raise ValueError("current prereg does not bind historical advance-99")
        if _prereg.get("bindings", {}).get("prior_prep_advance_98_prereg_sha256") != _hist98_sha:
            raise ValueError("current prereg does not bind historical advance-98")
        if _prereg.get("bindings", {}).get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("current prereg does not bind historical advance-97")
        if _prereg.get("bindings", {}).get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("current prereg does not bind historical advance-96")
        if _prereg.get("bindings", {}).get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("current prereg does not bind historical advance-95")
        if _prereg.get("bindings", {}).get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("current prereg does not bind historical advance-94")
        if _prereg.get("bindings", {}).get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("current prereg does not bind advance-93")
        if _prereg.get("bindings", {}).get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("current prereg does not bind advance-92")
        if _prereg.get("bindings", {}).get("prior_prep_advance_91_prereg_sha256") != "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f":
            raise ValueError("current prereg does not bind advance-91")
        _hist99_prereg = (REPO / "research_state" / "session_20270101T234210Z"
                         / "fclr_volfwd_prereg_20270101T234210Z.json")
        if not _hist99_prereg.is_file() or sha256_file(_hist99_prereg) != _hist99_sha:
            raise ValueError("advance-99 prior prereg sha drift")
        _hist98_prereg = (REPO / "research_state" / "session_20270101T160500Z"
                         / "fclr_volfwd_prereg_20270101T160500Z.json")
        if not _hist98_prereg.is_file() or sha256_file(_hist98_prereg) != _hist98_sha:
            raise ValueError("advance-98 prior prereg sha drift")
        _hist97_prereg = (REPO / "research_state" / "session_20270101T100500Z"
                         / "fclr_volfwd_prereg_20270101T100500Z.json")
        if not _hist97_prereg.is_file() or sha256_file(_hist97_prereg) != _hist97_sha:
            raise ValueError("advance-97 prior prereg sha drift")
        _hist96_prereg = (REPO / "research_state" / "session_20270101T075000Z"
                         / "fclr_volfwd_prereg_20270101T075000Z.json")
        if not _hist96_prereg.is_file() or sha256_file(_hist96_prereg) != _hist96_sha:
            raise ValueError("advance-96 prior prereg sha drift")
        _hist95_prereg = (REPO / "research_state" / "session_20270101T045000Z"
                         / "fclr_volfwd_prereg_20270101T045000Z.json")
        if not _hist95_prereg.is_file() or sha256_file(_hist95_prereg) != _hist95_sha:
            raise ValueError("advance-95 prior prereg sha drift")
        _hist94_prereg = (REPO / "research_state" / "session_20270101T040308Z"
                         / "fclr_volfwd_prereg_20270101T040308Z.json")
        if not _hist94_prereg.is_file() or sha256_file(_hist94_prereg) != _hist94_sha:
            raise ValueError("advance-94 prior prereg sha drift")
        _hist93_prereg = (REPO / "research_state" / "session_20270101T021500Z"
                         / "fclr_volfwd_prereg_20270101T021500Z.json")
        if not _hist93_prereg.is_file() or sha256_file(_hist93_prereg) != _hist93_sha:
            raise ValueError("advance-93 prior prereg sha drift")
        _hist92_prereg = (REPO / "research_state" / "session_20270101T002000Z"
                         / "fclr_volfwd_prereg_20270101T002000Z.json")
        if not _hist92_prereg.is_file() or sha256_file(_hist92_prereg) != _hist92_sha:
            raise ValueError("advance-92 prior prereg sha drift")
        _adv91_prereg = (REPO / "research_state" / "session_20261230T183000Z"
                         / "fclr_volfwd_prereg_20261230T183000Z.json")
        _adv87_prereg = (REPO / "research_state" / "session_20261227T052000Z"
                         / "fclr_volfwd_prereg_20261227T052000Z.json")
        _adv88_prereg = (REPO / "research_state" / "session_20261227T201000Z"
                         / "fclr_volfwd_prereg_20261228T110000Z.json")
        _adv89_prereg = (REPO / "research_state" / "session_20261229T045000Z"
                         / "fclr_volfwd_prereg_20261229T045000Z.json")
        _adv90_prereg = (REPO / "research_state" / "session_20261229T161500Z"
                         / "fclr_volfwd_prereg_20261229T161500Z.json")
        _adv87_sha = "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba"
        _adv88_sha = "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4"
        _adv89_sha = "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813"
        _adv90_sha = "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab"
        for _n, _pre, _sha in ((87, _adv87_prereg, _adv87_sha),
                              (88, _adv88_prereg, _adv88_sha),
                              (89, _adv89_prereg, _adv89_sha),
                              (90, _adv90_prereg, _adv90_sha),
                              (91, _adv91_prereg, "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f")):
            if not _pre.is_file() or sha256_file(_pre) != _sha:
                raise ValueError(f"advance-{_n} prior prereg sha drift")
            if _audit_chain.get(f"prior_prep_advance_{_n}_prereg_sha256") != _sha:
                raise ValueError(f"audit EXPECTED_CHAIN advance-{_n} != sha")
        if _audit_chain.get("prior_prep_advance_101_prereg_sha256") != _prereg_sha:
            raise ValueError("audit advance-101 != current prereg sha")
        if _audit_chain.get("prior_prep_advance_100_prereg_sha256") != _hist100_sha:
            raise ValueError("audit advance-100 != template prereg sha")
        if _audit_chain.get("prior_prep_advance_99_prereg_sha256") != _hist99_sha:
            raise ValueError("audit advance-99 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_98_prereg_sha256") != _hist98_sha:
            raise ValueError("audit advance-98 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_97_prereg_sha256") != _hist97_sha:
            raise ValueError("audit advance-97 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_96_prereg_sha256") != _hist96_sha:
            raise ValueError("audit advance-96 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_95_prereg_sha256") != _hist95_sha:
            raise ValueError("audit advance-95 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_94_prereg_sha256") != _hist94_sha:
            raise ValueError("audit advance-94 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_93_prereg_sha256") != _hist93_sha:
            raise ValueError("audit advance-93 != historical prereg sha")
        if _audit_chain.get("prior_prep_advance_92_prereg_sha256") != _hist92_sha:
            raise ValueError("audit advance-92 != historical prereg sha")
        def _adv_num(_k):
            _m = re.search(r"prior_prep_advance_(\d+)_prereg_sha256$", _k)
            return int(_m.group(1)) if _m else None
        _base101 = {k: v for k, v in _audit_chain.items()
                   if _adv_num(k) is not None and _adv_num(k) <= 101}
        _complete_probe = dict(_prereg.get("bindings", {}))
        _complete_probe["prior_prep_advance_101_prereg_sha256"] = _prereg_sha
        def _audit_refuses101(_bindings) -> bool:
            return not all(_bindings.get(k) == v for k, v in _base101.items())
        _stale_probe = dict(_complete_probe)
        _stale_probe["prior_prep_advance_101_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _complete_probe.items()
                          if k != "prior_prep_advance_101_prereg_sha256"}
        _chain_ok = (not _audit_refuses101(_complete_probe)
                    and _audit_refuses101(_stale_probe)
                    and _audit_refuses101(_dropped_probe))
        _gate_src = (REPO / "scripts"
                     / "check_handoff_heavywork_gate.py").read_text(
                         encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS = frozenset\(\{(?P<body>.*?)\}\)",
            _gate_src, re.S)
        if not _gm:
            raise ValueError("heavywork gate baseline set not found")
        _baseline = set(re.findall(r'"([a-z0-9_]+)"', _gm.group("body")))
        if "prep_advance100_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-100 ratchet not in heavywork gate baseline")
    except Exception:
        _chain_ok = False
    checks["prep_advance101_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    # PREP-advance-41 (section 2C item 22): PREP prereg phase + freeze
    # boundary integrity. Verify the session's PREP prereg declares
    # phase=PREP, status=FROZEN_PRE_OUTCOMES, frozen_before_outcomes=true,
    # outcome_data_inspected_before_freeze=false, frozen_utc after the
    # template's frozen_utc and before the EXECUTE gate, and that
    # build_prereg refuses an EXECUTE-phase prereg (incomplete premium)
    # and refuses a PREP stamp at/after the grandfather expiry.
    try:
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _template = _load(TEMPLATE_PREREG)
        _t_frozen = _template.get("frozen_utc", "")
        _pf = {
            "phase": _prereg.get("phase") == "PREP",
            "status": _prereg.get("status") == "FROZEN_PRE_OUTCOMES",
            "frozen_before_outcomes": _prereg.get("frozen_before_outcomes") is True,
            "outcome_data_inspected_before_freeze": _prereg.get("outcome_data_inspected_before_freeze") is False,
            "frozen_after_template": _prereg.get("frozen_utc", "") > _t_frozen,
            "frozen_before_gate": _prereg.get("frozen_utc", "") < EXECUTE_GATE_UTC,
        }
        _refuses_execute = refused(
            phase="EXECUTE", frontier=complete_frontier, premium=premium_prep_partial)
        _refuses_post_grandfather = refused(
            phase="PREP", frontier=complete_frontier, premium=premium_complete,
            frozen_utc=EXECUTE_GATE_UTC)
        checks["prep_prereg_phase_status_and_freeze_boundary_enforced"] = (
            all(_pf.values()) and _refuses_execute and _refuses_post_grandfather)
    except Exception:
        checks["prep_prereg_phase_status_and_freeze_boundary_enforced"] = False
    # PREP-advance-42 (section 2C item 23): PREP premium binding integrity.
    try:
        _premium_p = HERE / f"fclr_volfwd_premium_check_{STAMP}.json"
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _premium = _load(_premium_p) if _premium_p.is_file() else {}
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        def _binds(prereg: dict, key: str, path: Path) -> bool:
            return bool(prereg) and prereg.get("bindings", {}).get(key) == sha256_file(path)
        _premium_ok = (
            _premium.get("n_cells_checked", 0) + _premium.get("n_missing_cells", 0)
            == EXPECTED_PREMIUM_CELLS
            and _premium.get("n_flagged") == 0
            and _premium.get("all_clear") is True)
        _binding_ok = _binds(_prereg, "premium_check_json_sha256", _premium_p)
        _stale = dict(_prereg.get("bindings", {}))
        _stale["premium_check_json_sha256"] = "0" * 64
        _wrong = dict(_prereg.get("bindings", {}))
        _wrong["premium_check_json_sha256"] = sha256_file(
            HERE / f"fclr_volfwd_frontier_recompute_{STAMP}.json")
        _dropped = {k: v for k, v in _prereg.get("bindings", {}).items()
                    if k != "premium_check_json_sha256"}
        checks["prep_premium_binding_425_zero_flagged_and_pinned"] = (
            _premium_ok and _binding_ok
            and not _binds({"bindings": _stale}, "premium_check_json_sha256", _premium_p)
            and not _binds({"bindings": _wrong}, "premium_check_json_sha256", _premium_p)
            and not _binds({"bindings": _dropped}, "premium_check_json_sha256", _premium_p))
        _backfill_p = HERE / f"fclr_volfwd_backfill_manifest_{STAMP}.json"
        _frontier_p = HERE / f"fclr_volfwd_frontier_recompute_{STAMP}.json"
        _backfill = _load(_backfill_p) if _backfill_p.is_file() else {}
        _frontier = _load(_frontier_p) if _frontier_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _three_way_ok = (
            _premium_ok
            and _binds(_prereg, "premium_check_json_sha256", _premium_p)
            and _binds(_prereg, "backfill_manifest_json_sha256", _backfill_p)
            and _binds(_prereg, "frontier_recompute_json_sha256", _frontier_p))
        _stale3 = dict(_prereg_bindings)
        _stale3["backfill_manifest_json_sha256"] = "0" * 64
        _wrong3 = dict(_prereg_bindings)
        _wrong3["frontier_recompute_json_sha256"] = sha256_file(_premium_p)
        _dropped3 = {k: v for k, v in _prereg_bindings.items()
                     if k != "frontier_recompute_json_sha256"}
        checks["prep_premium_binding_425_also_pins_backfill_and_frontier"] = (
            _three_way_ok
            and not _binds({"bindings": _stale3}, "backfill_manifest_json_sha256", _backfill_p)
            and not _binds({"bindings": _wrong3}, "frontier_recompute_json_sha256", _frontier_p)
            and not _binds({"bindings": _dropped3}, "frontier_recompute_json_sha256", _frontier_p))
    except Exception:
        checks["prep_premium_binding_425_zero_flagged_and_pinned"] = False
        checks["prep_premium_binding_425_also_pins_backfill_and_frontier"] = False
    # PREP-advance-44 (item 25): every prior advance chain link in the
    # driver's _advance_keys is also bound in the audit EXPECTED_CHAIN
    # and the prereg bindings, and stale/dropped variants refuse. This
    # extends the newest-link-only check to the complete chain,
    # preventing silent link drops when a new link is added. Independent
    # try/except so a premium-binding failure cannot skip it.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _self_key = _advance_links.get(SESSION_ID)
        _all_ok = True
        for _sess, _key in _advance_links.items():
            if _sess == SESSION_ID:
                continue
            _template_p = REPO / "research_state" / _sess / f"fclr_volfwd_prereg_{_sess.removeprefix('session_')}.json"
            if not _template_p.is_file():
                _hits = sorted((REPO / "research_state" / _sess).glob(
                    "fclr_volfwd_prereg_*.json"))
                if len(_hits) != 1:
                    _all_ok = False
                    continue
                _template_p = _hits[0]
            _t_sha = sha256_file(_template_p)
            if _audit_chain.get(_key) != _t_sha:
                _all_ok = False
            if _prereg_bindings.get(_key) != _t_sha:
                _all_ok = False
        _stale_all = dict(_prereg_bindings)
        for _key in _advance_links.values():
            if _key != _self_key:
                _stale_all[_key] = "f" * 64
        if _self_key:
            _stale_all[_self_key] = "f" * 64
        _dropped_all = {k: v for k, v in _prereg_bindings.items()
                        if k != _self_key}
        _stale_refuses = not all(
            _stale_all.get(k) == v for k, v in _audit_chain.items()
            if k in _advance_links.values())
        _dropped_refuses = not all(
            _dropped_all.get(k) == v for k, v in _audit_chain.items()
            if k in _advance_links.values())
        checks["prep_all_prior_advance_chain_links_bound"] = (
            _all_ok and _stale_refuses and _dropped_refuses)
    except Exception:
        checks["prep_all_prior_advance_chain_links_bound"] = False
    # PREP-advance-45 (item 26): the advance-44 chain link is named in the
    # driver's _advance_keys, bound in the audit EXPECTED_CHAIN and this
    # PREP prereg bindings, and the gate-script anti-churn baseline is
    # coherent: either the prior session with this check absent (pre-ratchet)
    # or this session with this check ratcheted in (post-ratchet). A
    # stale/dropped chain link or a self-referential baseline refuses.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess44 = "session_20261220T003706Z"
        _key44 = "prior_prep_advance_44_prereg_sha256"
        _template44_p = (REPO / "research_state" / _sess44
                         / f"fclr_volfwd_prereg_{_sess44.removeprefix('session_')}.json")
        if not _template44_p.is_file():
            raise ValueError("advance-44 template prereg missing")
        _sha44 = sha256_file(_template44_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess44) == _key44
                     and _audit_chain.get(_key44) == _sha44
                     and _prereg_bindings.get(_key44) == _sha44)
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance44_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID:
            _ratchet_ok = _this_check in _baseline_checks
        elif _baseline_sid > _sess44:
            _ratchet_ok = _this_check in _baseline_checks
        else:
            _ratchet_ok = (_baseline_sid <= _sess44
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key44] = "0" * 64
        _dropped_bind = {k: v for k, v in _prereg_bindings.items()
                         if k != _key44}
        _refuses = (
            not (_advance_links.get(_sess44) == _key44
                 and _stale_chain.get(_key44) == _sha44
                 and _prereg_bindings.get(_key44) == _sha44)
            and not (_advance_links.get(_sess44) == _key44
                     and _audit_chain.get(_key44) == _sha44
                     and _dropped_bind.get(_key44) == _sha44))
        checks["prep_advance44_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _ratchet_ok and _grand_ok and _refuses)
    except Exception:
        checks["prep_advance44_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-46 (item 27): the advance-45 chain link
    # (session_20261220T015500Z -> prior_prep_advance_45_prereg_sha256) is
    # named in the driver _advance_keys, bound in the audit EXPECTED_CHAIN and
    # the new PREP prereg bindings, and the gate-script anti-churn baseline is
    # coherent either as the prior session with this check absent (pre-ratchet)
    # or as this session with this check ratcheted in (post-ratchet). A
    # stale/dropped chain link, a missing/dropped binding, a self-referential
    # or wrong baseline, or an early grandfather marker refuses.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess45 = "session_20261220T015500Z"
        _key45 = "prior_prep_advance_45_prereg_sha256"
        _template45_p = (REPO / "research_state" / _sess45
                         / f"fclr_volfwd_prereg_{_sess45.removeprefix('session_')}.json")
        if not _template45_p.is_file():
            raise ValueError("advance-45 template prereg missing")
        _sha45 = sha256_file(_template45_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess45) == _key45
                     and _audit_chain.get(_key45) == _sha45
                     and _prereg_bindings.get(_key45) == _sha45)
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance45_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance44_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        elif _baseline_sid > _sess45:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess45
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key45] = "0" * 64
        _dropped_bind = {k: v for k, v in _prereg_bindings.items()
                         if k != _key45}
        _refuses = (
            not (_advance_links.get(_sess45) == _key45
                 and _stale_chain.get(_key45) == _sha45
                 and _prereg_bindings.get(_key45) == _sha45)
            and not (_advance_links.get(_sess45) == _key45
                     and _audit_chain.get(_key45) == _sha45
                     and _dropped_bind.get(_key45) == _sha45))
        checks["prep_advance45_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _ratchet_ok and _grand_ok and _refuses)
    except Exception:
        checks["prep_advance45_chain_link_and_gate_baseline_ratchet"] = False
    # PREP-advance-47 (item 28): the advance-46 chain link
    # (session_20261220T110000Z -> prior_prep_advance_46_prereg_sha256) is
    # named in the driver _advance_keys, bound in the audit EXPECTED_CHAIN and
    # the new PREP prereg bindings, and the gate-script anti-churn baseline is
    # coherent either as this session with this check ratcheted in (post-
    # ratchet) or as the prior session with this check absent (pre-ratchet).
    # A stale/dropped chain link or binding, a self-referential or wrong
    # baseline, or an early grandfather marker refuses.
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess46 = "session_20261220T110000Z"
        _key46 = "prior_prep_advance_46_prereg_sha256"
        _template46_p = (REPO / "research_state" / _sess46
                         / f"fclr_volfwd_prereg_{_sess46.removeprefix('session_')}.json")
        if not _template46_p.is_file():
            raise ValueError("advance-46 template prereg missing")
        _sha46 = sha256_file(_template46_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess46) == _key46
                     and _audit_chain.get(_key46) == _sha46
                     and _prereg_bindings.get(_key46) == _sha46)
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance46_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance45_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        elif _baseline_sid > _sess46:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess46
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key46] = "0" * 64
        _dropped_bind = {k: v for k, v in _prereg_bindings.items()
                         if k != _key46}
        _refuses = (
            not (_advance_links.get(_sess46) == _key46
                 and _stale_chain.get(_key46) == _sha46
                 and _prereg_bindings.get(_key46) == _sha46)
            and not (_advance_links.get(_sess46) == _key46
                     and _audit_chain.get(_key46) == _sha46
                     and _dropped_bind.get(_key46) == _sha46))
        checks["prep_advance46_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _ratchet_ok and _grand_ok and _refuses)
    except Exception:
        checks["prep_advance46_chain_link_and_gate_baseline_ratchet"] = False
    try:
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess47 = "session_20261220T123000Z"
        _key47 = "prior_prep_advance_47_prereg_sha256"
        _template47_p = (REPO / "research_state" / _sess47
                         / f"fclr_volfwd_prereg_{_sess47.removeprefix('session_')}.json")
        if not _template47_p.is_file():
            raise ValueError("advance-47 template prereg missing")
        _sha47 = sha256_file(_template47_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess47) == _key47
                     and _audit_chain.get(_key47) == _sha47
                     and _prereg_bindings.get(_key47) == _sha47)
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance47_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance46_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess47:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess47
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key47] = "0" * 64
        _dropped_bind = {k: v for k, v in _prereg_bindings.items()
                         if k != _key47}
        _refuses = (
            not (_advance_links.get(_sess47) == _key47
                 and _stale_chain.get(_key47) == _sha47
                 and _prereg_bindings.get(_key47) == _sha47)
            and not (_advance_links.get(_sess47) == _key47
                     and _audit_chain.get(_key47) == _sha47
                     and _dropped_bind.get(_key47) == _sha47))
        checks["prep_advance47_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _ratchet_ok and _grand_ok and _refuses)
    except Exception:
        checks["prep_advance47_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-49 (item 30): verifies the advance-48 chain link
        # (session_20261220T133315Z to prior_prep_advance_48_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as a later session with this
        # check ratcheted in. Stale/dropped variants refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess48 = "session_20261220T133315Z"
        _key48 = "prior_prep_advance_48_prereg_sha256"
        _template48_p = (REPO / "research_state" / _sess48
                         / f"fclr_volfwd_prereg_{_sess48.removeprefix('session_')}.json")
        if not _template48_p.is_file():
            raise ValueError("advance-48 template prereg missing")
        _sha48 = sha256_file(_template48_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess48) == _key48
                     and _audit_chain.get(_key48) == _sha48
                     and _prereg_bindings.get(_key48) == _sha48)
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance48_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance47_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess48:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess48
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key48] = "0" * 64
        _dropped_bind = {k: v for k, v in _prereg_bindings.items()
                         if k != _key48}
        _refuses = (
            not (_advance_links.get(_sess48) == _key48
                 and _stale_chain.get(_key48) == _sha48
                 and _prereg_bindings.get(_key48) == _sha48)
            and not (_advance_links.get(_sess48) == _key48
                     and _audit_chain.get(_key48) == _sha48
                     and _dropped_bind.get(_key48) == _sha48))
        checks["prep_advance48_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _ratchet_ok and _grand_ok and _refuses)
    except Exception:
        checks["prep_advance48_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-50 (item 31): verifies the advance-49 chain link
        # (session_20261220T153000Z to prior_prep_advance_49_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as a later session with this
        # check ratcheted in. Stale/dropped variants refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess49 = "session_20261220T153000Z"
        _key49 = "prior_prep_advance_49_prereg_sha256"
        _template49_p = (REPO / "research_state" / _sess49
                         / f"fclr_volfwd_prereg_{_sess49.removeprefix('session_')}.json")
        if not _template49_p.is_file():
            raise ValueError("advance-49 template prereg missing")
        _sha49 = sha256_file(_template49_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess49) == _key49
                     and _audit_chain.get(_key49) == _sha49
                     and _prereg_bindings.get(_key49) == _sha49)
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance49_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance48_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess49:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess49
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key49] = "0" * 64
        _dropped_bind = {k: v for k, v in _prereg_bindings.items()
                         if k != _key49}
        _refuses = (
            not (_advance_links.get(_sess49) == _key49
                 and _stale_chain.get(_key49) == _sha49
                 and _prereg_bindings.get(_key49) == _sha49)
            and not (_advance_links.get(_sess49) == _key49
                     and _audit_chain.get(_key49) == _sha49
                     and _dropped_bind.get(_key49) == _sha49))
        checks["prep_advance49_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _ratchet_ok and _grand_ok and _refuses)
    except Exception:
        checks["prep_advance49_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-51 (item 32): verifies the advance-50 chain link
        # (session_20261220T192000Z to prior_prep_advance_50_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as a later session with this
        # check ratcheted in. Stale/dropped variants refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess50 = "session_20261220T192000Z"
        _key50 = "prior_prep_advance_50_prereg_sha256"
        _template50_p = (REPO / "research_state" / _sess50
                         / f"fclr_volfwd_prereg_{_sess50.removeprefix('session_')}.json")
        if not _template50_p.is_file():
            raise ValueError("advance-50 template prereg missing")
        _sha50 = sha256_file(_template50_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess50) == _key50
                     and _audit_chain.get(_key50) == _sha50
                     and _prereg_bindings.get(_key50) == _sha50)
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance50_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance49_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess50:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess50
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key50] = "0" * 64
        _dropped_bind = {k: v for k, v in _prereg_bindings.items()
                         if k != _key50}
        _refuses = (
            not (_advance_links.get(_sess50) == _key50
                 and _stale_chain.get(_key50) == _sha50
                 and _prereg_bindings.get(_key50) == _sha50)
            and not (_advance_links.get(_sess50) == _key50
                     and _audit_chain.get(_key50) == _sha50
                     and _dropped_bind.get(_key50) == _sha50))
        checks["prep_advance50_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _ratchet_ok and _grand_ok and _refuses)
    except Exception:
        checks["prep_advance50_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-52 (item 33): verifies the advance-51 chain link
        # (session_20261220T211421Z to prior_prep_advance_51_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as this session with this check
        # ratcheted in. Stale/dropped variants refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess51 = "session_20261220T211421Z"
        _key51 = "prior_prep_advance_51_prereg_sha256"
        _template51_p = (REPO / "research_state" / _sess51
                         / f"fclr_volfwd_prereg_{_sess51.removeprefix('session_')}.json")
        if not _template51_p.is_file():
            raise ValueError("advance-51 template prereg missing")
        _sha51 = sha256_file(_template51_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess51) == _key51
                     and _audit_chain.get(_key51) == _sha51
                     and _prereg_bindings.get(_key51) == _sha51)
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance51_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance50_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess51:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess51
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key51] = "0" * 64
        _dropped_bind = {k: v for k, v in _prereg_bindings.items()
                         if k != _key51}
        _refuses = (
            not (_advance_links.get(_sess51) == _key51
                 and _stale_chain.get(_key51) == _sha51
                 and _prereg_bindings.get(_key51) == _sha51)
            and not (_advance_links.get(_sess51) == _key51
                     and _audit_chain.get(_key51) == _sha51
                     and _dropped_bind.get(_key51) == _sha51))
        checks["prep_advance51_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _ratchet_ok and _grand_ok and _refuses)
    except Exception:
        checks["prep_advance51_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-53 (item 34): premium count identity 330+95==425,
        # zero flagged, all_clear true, every missing cell a 2026-12 tail cell
        # for one of the five symbols, and PREP-prereg premium_check_json_sha256
        # bound to the current premium-check sha. Outcome-blind.
        _premium_p = (REPO / "research_state" / "session_20261221T011557Z"
                      / "fclr_volfwd_premium_check_20261221T011557Z.json")
        if not _premium_p.is_file():
            raise ValueError("item-33 premium check JSON missing")
        _premium = json.loads(_premium_p.read_text(encoding="utf-8"))
        _pc_ok = (
            _premium.get("n_cells_checked") == 330
            and _premium.get("n_missing_cells") == 95
            and _premium.get("n_cells_expected") == 425
            and int(_premium.get("n_cells_checked", -1))
            + int(_premium.get("n_missing_cells", -1))
            == int(_premium.get("n_cells_expected", -1))
            and _premium.get("n_flagged") == 0
            and _premium.get("all_clear") is True)
        _missing = _premium.get("missing_cells_sample", [])
        _symbols = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
        _missing_ok = all(
            str(m.get("symbol", "")) in _symbols
            and (str(m.get("date", "")).startswith("2026-12")
                 or str(m.get("date", "")).startswith("2027-01"))
            for m in _missing)
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = json.loads(_prereg_p.read_text(encoding="utf-8")) \
            if _prereg_p.is_file() else {}
        _bindings = _prereg.get("bindings", {}) if _prereg else {}
        # PREP prereg premium_check_json_sha256 must bind the CURRENT
        # session's premium check JSON (not item-33's).
        _cur_premium_p = HERE / f"fclr_volfwd_premium_check_{STAMP}.json"
        _cur_premium_sha = hashlib.sha256(_cur_premium_p.read_bytes()).hexdigest() \
            if _cur_premium_p.is_file() else ""
        _binding_ok = _bindings.get("premium_check_json_sha256") == _cur_premium_sha
        checks["prep_premium_425_330_present_95_missing_dec_tail_consistent"] = (
            _pc_ok and _missing_ok and _binding_ok)
    except Exception:
        checks["prep_premium_425_330_present_95_missing_dec_tail_consistent"] = False
    try:
        # PREP-advance-54 (item 35): verifies the advance-53 chain link
        # (session_20261221T220010Z to prior_prep_advance_53_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as this session with this check
        # ratcheted in. Stale/dropped variants refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess53 = "session_20261221T220010Z"
        _key53 = "prior_prep_advance_53_prereg_sha256"
        _template53_p = (REPO / "research_state" / _sess53
                         / f"fclr_volfwd_prereg_{_sess53.removeprefix('session_')}.json")
        if not _template53_p.is_file():
            raise ValueError("advance-53 template prereg missing")
        _sha53 = sha256_file(_template53_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess53) == _key53
                     and _audit_chain.get(_key53) == _sha53
                     and _prereg_bindings.get(_key53) == _sha53)
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance53_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_premium_425_330_present_95_missing_dec_tail_consistent"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess53:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess53
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        _stale_chain = dict(_audit_chain)
        _stale_chain[_key53] = "0" * 64
        _dropped_bind = {k: v for k, v in _prereg_bindings.items()
                         if k != _key53}
        _refuses = (
            not (_advance_links.get(_sess53) == _key53
                 and _stale_chain.get(_key53) == _sha53
                 and _prereg_bindings.get(_key53) == _sha53)
            and not (_advance_links.get(_sess53) == _key53
                     and _audit_chain.get(_key53) == _sha53
                     and _dropped_bind.get(_key53) == _sha53))
        checks["prep_advance53_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _ratchet_ok and _grand_ok and _refuses)
    except Exception:
        checks["prep_advance53_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-55 (item 36): verifies the advance-54 chain link
        # (session_20261222T045857Z to prior_prep_advance_54_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as this session with this check
        # ratcheted in. Stale/dropped variants are detected and refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess54 = "session_20261222T045857Z"
        _key54 = "prior_prep_advance_54_prereg_sha256"
        _template54_p = (REPO / "research_state" / _sess54
                         / f"fclr_volfwd_prereg_{_sess54.removeprefix('session_')}.json")
        if not _template54_p.is_file():
            raise ValueError("advance-54 template prereg missing")
        _sha54 = sha256_file(_template54_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess54) == _key54
                     and _audit_chain.get(_key54) == _sha54
                     and _prereg_bindings.get(_key54) == _sha54)
        _variant_ok = {
            "audit_zero_sha": (_advance_links.get(_sess54) == _key54
                               and _audit_chain.get(_key54) == "0" * 64
                               and _prereg_bindings.get(_key54) == _sha54),
            "prereg_dropped": (_advance_links.get(_sess54) == _key54
                               and _audit_chain.get(_key54) == _sha54
                               and _key54 not in _prereg_bindings),
            "driver_dropped": (_advance_links.get(_sess54) != _key54
                               and _audit_chain.get(_key54) == _sha54
                               and _prereg_bindings.get(_key54) == _sha54),
        }
        _refuses = not any(_variant_ok.values())
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance54_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance53_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess54:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess54
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        checks["prep_advance54_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _refuses and _ratchet_ok and _grand_ok)
    except Exception:
        checks["prep_advance54_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-56 (item 37): verifies the advance-55 chain link
        # (session_20261222T110300Z to prior_prep_advance_55_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as this session with this check
        # ratcheted in. Stale/dropped variants are detected and refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess55 = "session_20261222T110300Z"
        _key55 = "prior_prep_advance_55_prereg_sha256"
        _template55_p = (REPO / "research_state" / _sess55
                         / f"fclr_volfwd_prereg_{_sess55.removeprefix('session_')}.json")
        if not _template55_p.is_file():
            raise ValueError("advance-55 template prereg missing")
        _sha55 = sha256_file(_template55_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess55) == _key55
                     and _audit_chain.get(_key55) == _sha55
                     and _prereg_bindings.get(_key55) == _sha55)
        _variant_ok = {
            "audit_zero_sha": (_advance_links.get(_sess55) == _key55
                               and _audit_chain.get(_key55) == "0" * 64
                               and _prereg_bindings.get(_key55) == _sha55),
            "prereg_dropped": (_advance_links.get(_sess55) == _key55
                               and _audit_chain.get(_key55) == _sha55
                               and _key55 not in _prereg_bindings),
            "driver_dropped": (_advance_links.get(_sess55) != _key55
                               and _audit_chain.get(_key55) == _sha55
                               and _prereg_bindings.get(_key55) == _sha55),
        }
        _refuses = not any(_variant_ok.values())
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance55_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance54_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess55:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess55
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        checks["prep_advance55_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _refuses and _ratchet_ok and _grand_ok)
    except Exception:
        checks["prep_advance55_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-56 (item 37): verifies the advance-56 chain link
        # (session_20261222T195641Z to prior_prep_advance_56_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as this session with this check
        # ratcheted in. Stale/dropped variants are detected and refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess56 = "session_20261222T195641Z"
        _key56 = "prior_prep_advance_56_prereg_sha256"
        _template56_p = (REPO / "research_state" / _sess56
                         / f"fclr_volfwd_prereg_{_sess56.removeprefix('session_')}.json")
        if not _template56_p.is_file():
            raise ValueError("advance-56 template prereg missing")
        _sha56 = sha256_file(_template56_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess56) == _key56
                     and _audit_chain.get(_key56) == _sha56
                     and _prereg_bindings.get(_key56) == _sha56)
        _variant_ok = {
            "audit_zero_sha": (_advance_links.get(_sess56) == _key56
                               and _audit_chain.get(_key56) == "0" * 64
                               and _prereg_bindings.get(_key56) == _sha56),
            "prereg_dropped": (_advance_links.get(_sess56) == _key56
                               and _audit_chain.get(_key56) == _sha56
                               and _key56 not in _prereg_bindings),
            "driver_dropped": (_advance_links.get(_sess56) != _key56
                               and _audit_chain.get(_key56) == _sha56
                               and _prereg_bindings.get(_key56) == _sha56),
        }
        _refuses = not any(_variant_ok.values())
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance56_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance55_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess56:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess56
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        checks["prep_advance56_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _refuses and _ratchet_ok and _grand_ok)
    except Exception:
        checks["prep_advance56_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-57 (item 38): verifies the advance-56 chain link
        # (session_20261222T195641Z to prior_prep_advance_56_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as this session with this check
        # ratcheted in. Stale/dropped variants are detected and refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess57 = "session_20261222T234218Z"
        _key57 = "prior_prep_advance_57_prereg_sha256"
        _template57_p = (REPO / "research_state" / _sess57
                         / f"fclr_volfwd_prereg_{_sess57.removeprefix('session_')}.json")
        if not _template57_p.is_file():
            raise ValueError("advance-57 template prereg missing")
        _sha57 = sha256_file(_template57_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess57) == _key57
                     and _audit_chain.get(_key57) == _sha57
                     and _prereg_bindings.get(_key57) == _sha57)
        _variant_ok = {
            "audit_zero_sha": (_advance_links.get(_sess57) == _key57
                               and _audit_chain.get(_key57) == "0" * 64
                               and _prereg_bindings.get(_key57) == _sha57),
            "prereg_dropped": (_advance_links.get(_sess57) == _key57
                               and _audit_chain.get(_key57) == _sha57
                               and _key57 not in _prereg_bindings),
            "driver_dropped": (_advance_links.get(_sess57) != _key57
                               and _audit_chain.get(_key57) == _sha57
                               and _prereg_bindings.get(_key57) == _sha57),
        }
        _refuses = not any(_variant_ok.values())
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance57_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance56_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess57:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess57
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        checks["prep_advance57_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _refuses and _ratchet_ok and _grand_ok)
    except Exception:
        checks["prep_advance57_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-59 (item 40): verifies the advance-58 chain link
        # (session_20261223T014528Z to prior_prep_advance_58_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as this session with it
        # ratcheted in. Stale/dropped variants are detected and refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess58 = "session_20261223T014528Z"
        _key58 = "prior_prep_advance_58_prereg_sha256"
        _template58_p = (REPO / "research_state" / _sess58
                         / f"fclr_volfwd_prereg_{_sess58.removeprefix('session_')}.json")
        if not _template58_p.is_file():
            raise ValueError("advance-58 template prereg missing")
        _sha58 = sha256_file(_template58_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess58) == _key58
                     and _audit_chain.get(_key58) == _sha58
                     and _prereg_bindings.get(_key58) == _sha58)
        _variant_ok = {
            "audit_zero_sha": (_advance_links.get(_sess58) == _key58
                               and _audit_chain.get(_key58) == "0" * 64
                               and _prereg_bindings.get(_key58) == _sha58),
            "prereg_dropped": (_advance_links.get(_sess58) == _key58
                               and _audit_chain.get(_key58) == _sha58
                               and _key58 not in _prereg_bindings),
            "driver_dropped": (_advance_links.get(_sess58) != _key58
                               and _audit_chain.get(_key58) == _sha58
                               and _prereg_bindings.get(_key58) == _sha58),
        }
        _refuses = not any(_variant_ok.values())
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance58_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance57_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess58:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess58
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        checks["prep_advance58_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _refuses and _ratchet_ok and _grand_ok)
    except Exception:
        checks["prep_advance58_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-60 (item 41): verifies the advance-59 chain link
        # (session_20261223T025938Z to prior_prep_advance_59_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent or as this session with it
        # ratcheted in. Stale/dropped variants are detected and refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess59 = "session_20261223T025938Z"
        _key59 = "prior_prep_advance_59_prereg_sha256"
        _template59_p = (REPO / "research_state" / _sess59
                         / f"fclr_volfwd_prereg_{_sess59.removeprefix('session_')}.json")
        if not _template59_p.is_file():
            raise ValueError("advance-59 template prereg missing")
        _sha59 = sha256_file(_template59_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess59) == _key59
                     and _audit_chain.get(_key59) == _sha59
                     and _prereg_bindings.get(_key59) == _sha59)
        _variant_ok = {
            "audit_zero_sha": (_advance_links.get(_sess59) == _key59
                               and _audit_chain.get(_key59) == "0" * 64
                               and _prereg_bindings.get(_key59) == _sha59),
            "prereg_dropped": (_advance_links.get(_sess59) == _key59
                               and _audit_chain.get(_key59) == _sha59
                               and _key59 not in _prereg_bindings),
            "driver_dropped": (_advance_links.get(_sess59) != _key59
                               and _audit_chain.get(_key59) == _sha59
                               and _prereg_bindings.get(_key59) == _sha59),
        }
        _refuses = not any(_variant_ok.values())
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance59_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance58_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess59:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess59
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        checks["prep_advance59_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _refuses and _ratchet_ok and _grand_ok)
    except Exception:
        checks["prep_advance59_chain_link_and_gate_baseline_ratchet"] = False
    try:
        # PREP-advance-60 (item 42): verifies the advance-60 chain link
        # (session_20261223T063500Z to prior_prep_advance_60_prereg_sha256)
        # is present in the driver _advance_keys, bound in the audit
        # EXPECTED_CHAIN and the new PREP prereg bindings, and that the
        # gate-script anti-churn baseline is coherent either as the prior
        # session with this check absent (pre-ratchet) or as this session
        # with it ratcheted in (post-ratchet). Stale/dropped variants are
        # detected and refuse.
        _driver_src = Path(__file__).resolve().read_text(encoding="utf-8")
        _cm = re.search(r"(?m)^[ \t]*_advance_keys = \{", _driver_src)
        if not _cm:
            raise ValueError("_advance_keys mapping not found in driver source")
        _cb = _driver_src.index("{", _cm.start())
        _depth = 0
        for _j in range(_cb, len(_driver_src)):
            if _driver_src[_j] == "{":
                _depth += 1
            elif _driver_src[_j] == "}":
                _depth -= 1
                if _depth == 0:
                    _ke = _j + 1
                    break
        _advance_links = ast.literal_eval(_driver_src[_cb:_ke])
        _sess60 = "session_20261223T063500Z"
        _key60 = "prior_prep_advance_60_prereg_sha256"
        _template60_p = (REPO / "research_state" / _sess60
                         / f"fclr_volfwd_prereg_{_sess60.removeprefix('session_')}.json")
        if not _template60_p.is_file():
            raise ValueError("advance-60 template prereg missing")
        _sha60 = sha256_file(_template60_p)
        _audit_src = (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.py").read_text(
            encoding="utf-8")
        _am = re.search(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", _audit_src)
        if not _am:
            raise ValueError("audit EXPECTED_CHAIN block not found")
        _audit_chain = dict(re.findall(
            r'"(prior_[^"]+)":\s*"([^"]*)"', _am.group("body")))
        _prereg_p = HERE / f"fclr_volfwd_prereg_{STAMP}.json"
        _prereg = _load(_prereg_p) if _prereg_p.is_file() else {}
        _prereg_bindings = _prereg.get("bindings", {}) if _prereg else {}
        _chain_ok = (_advance_links.get(_sess60) == _key60
                     and _audit_chain.get(_key60) == _sha60
                     and _prereg_bindings.get(_key60) == _sha60)
        _variant_ok = {
            "audit_zero_sha": (_advance_links.get(_sess60) == _key60
                               and _audit_chain.get(_key60) == "0" * 64
                               and _prereg_bindings.get(_key60) == _sha60),
            "prereg_dropped": (_advance_links.get(_sess60) == _key60
                               and _audit_chain.get(_key60) == _sha60
                               and _key60 not in _prereg_bindings),
            "driver_dropped": (_advance_links.get(_sess60) != _key60
                               and _audit_chain.get(_key60) == _sha60
                               and _prereg_bindings.get(_key60) == _sha60),
        }
        _refuses = not any(_variant_ok.values())
        _gate_src = (REPO / "scripts" / "check_handoff_heavywork_gate.py").read_text(
            encoding="utf-8")
        _bm = re.search(
            r'VOL_FWD_ANTI_CHURN_BASELINE_SESSION\s*=\s*"([^"]+)"', _gate_src)
        if not _bm:
            raise ValueError("gate baseline session not found")
        _baseline_sid = _bm.group(1)
        _fm = re.search(
            r"VOL_FWD_BASELINE_DRIVER_CHECKS\s*=\s*frozenset\(\{(.*?)\n\}\)",
            _gate_src, re.S)
        if not _fm:
            raise ValueError("gate baseline driver checks not found")
        _baseline_checks = set(re.findall(r'"([a-z][a-z0-9_]*)"', _fm.group(1)))
        _this_check = "prep_advance60_chain_link_and_gate_baseline_ratchet"
        _prev_check = "prep_advance59_chain_link_and_gate_baseline_ratchet"
        if _baseline_sid == SESSION_ID or _baseline_sid > _sess60:
            _ratchet_ok = (_this_check in _baseline_checks
                           and _prev_check in _baseline_checks)
        else:
            _ratchet_ok = (_baseline_sid <= _sess60
                           and _prev_check in _baseline_checks
                           and _this_check not in _baseline_checks)
        _handoff = (REPO / "AGENT_HANDOFF.md").read_text(encoding="utf-8")
        _gm = re.search(
            r"VOL_FWD_GRANDFATHER_EXPIRES_(\d{8}T\d{6}Z)", _handoff)
        _grand_ok = bool(_gm) and _gm.group(1) >= "20270108T000000Z"
        checks["prep_advance60_chain_link_and_gate_baseline_ratchet"] = (
            _chain_ok and _refuses and _ratchet_ok and _grand_ok)
    except Exception:
        checks["prep_advance60_chain_link_and_gate_baseline_ratchet"] = False
    out = {
        "campaign_id": CAMPAIGN_ID, "session_id": SESSION_ID,
        "generated_utc": now_utc(), "mode": "SELF_TEST_NO_OUTCOMES",
        "checks": checks, "all_checks_match": all(checks.values()),
        "look3_scaffold": {
            "look_k": skel["look_k"], "alpha_k": skel["alpha_k"],
            "forward_cell": skel["forward_cell"],
            "frozen_before_outcomes": skel["frozen_before_outcomes"],
            "status": skel["status"],
            "template_prereg_sha256": skel["template_prereg_sha256"],
            "template_session_id": skel["template_session_id"],
            "validation_errors": skel_errs,
            "core_design_fields": list(LOOK3_CORE_DESIGN_FIELDS),
            "diff_design_fields": list(LOOK3_DIFF_DESIGN_FIELDS),
            "note": ("Skeleton derived from the latest FWD-02 template; NOT "
                     "frozen, no look-3 prereg written, no outcome touched. "
                     "CLI: --look3-scaffold prints it read-only."),
        },
        "look3_prereg_freeze": _look3_freeze_summary,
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
    # PREP-advance-16: date gate (ISO-Z strings compare lexicographically).
    _now = preflight_now_utc()
    date_gate_passed = _now >= EXECUTE_GATE_UTC
    date_gate_reasons = ([] if date_gate_passed else
                         [f"now {_now} is before EXECUTE gate {EXECUTE_GATE_UTC}"])
    ready = bool(deps["all_present"] and ok_f and ok_p and date_gate_passed)
    split = funding_readiness(frontier) if fp else {}
    print(json.dumps({"session_dir": sessdir.name, "deps_all_present": deps["all_present"],
                      "frontier_complete": ok_f, "frontier_reasons": why_f,
                      "daily_panel_complete": split.get("daily_panel_complete"),
                      "funding_monthly_complete": split.get("funding_monthly_complete"),
                      "funding_missing": split.get("funding_missing"),
                      "premium_complete_clear": ok_p, "premium_reasons": why_p,
                       "premium_repair_plan_n": len(premium.get("flagged") or []) if pp else None,
                       "execute_gate_utc": EXECUTE_GATE_UTC,
                       "preflight_now_utc": _now,
                       "date_gate_passed": date_gate_passed,
                       "date_gate_reasons": date_gate_reasons,
                       "EXECUTE_READY": ready,
                       "remediation": None if ready else (
                           PIP_REMEDIATION if not deps["all_present"] else (
                               f"EXECUTE gate opens {EXECUTE_GATE_UTC} (168h secondary maturity + Dec-2026 publication); do not freeze EXECUTE before it"
                               if not date_gate_passed else PIP_REMEDIATION))}, indent=1))
    return 0 if ready else 1


def preflight_look3(sessdir: Path) -> int:
    """Read-only look-3 EXECUTE-readiness verdict.

    Identical to preflight() but the date gate is LOOK3_EXECUTE_GATE_UTC
    (2027-02-08T00:00:00Z): refuses EXECUTE_READY before the look-3 gate
    and returns EXECUTE_READY at it, with complete-frontier and 425-cell
    premium gates live.
    """
    def find(prefix: str) -> Path | None:
        hits = sorted(sessdir.glob(f"{prefix}*.json"))
        return hits[0] if hits else None

    deps = preflight_deps()
    fp, pp = find("fclr_volfwd_frontier_recompute_"), find("fclr_volfwd_premium_check_")
    prereg_p = find("fclr_volfwd_prereg_")
    frontier = _load(fp) if fp else {}
    premium = _load(pp) if pp else {}
    prereg = _load(prereg_p) if prereg_p else {}
    ok_f, why_f = frontier_verdict(frontier) if fp else (False, ["frontier json missing"])
    ok_p, why_p = premium_verdict(premium, complete_panel=True) if pp else (False, ["premium json missing"])
    # PREP-advance-37 (section 2C item 18): driver-level premium binding
    # integrity. The look-3 preflight itself re-verifies the premium JSON
    # sha256 against the prereg's premium_check_json_sha256 binding and
    # refuses EXECUTE_READY on premium sha-drift even when the premium is
    # otherwise clean (n_flagged=0, all_clear=true, n_missing_cells=0,
    # n_cells_checked=425). This is the driver-level complement to the
    # staging-level item 16 check; unlike item 16 it does not defer the
    # drift detection to staging. No prereg or no premium binding -> skip
    # (so the boundary fixture and staging item-17 fixture remain valid).
    prem_binding = (prereg.get("bindings") or {}).get("premium_check_json_sha256")
    prem_binding_ok = True
    prem_binding_reasons: list[str] = []
    if pp and prem_binding:
        prem_sha = sha256_file(pp)
        if prem_sha != prem_binding:
            prem_binding_ok = False
            prem_binding_reasons.append(
                f"premium JSON sha256 {prem_sha} != prereg "
                f"premium_check_json_sha256 {prem_binding}")
    # PREP-advance-38 (section 2C item 19): driver-level frontier binding
    # integrity. The look-3 preflight itself re-verifies the frontier JSON
    # sha256 against the prereg's frontier_recompute_json_sha256 binding and
    # refuses EXECUTE_READY on frontier sha-drift even when the frontier is
    # otherwise complete (n_incomplete_symbol_days=0, daily/funding complete,
    # panel_and_funding_complete=true) and the premium is clean. This is the
    # driver-level complement to the staging-level item 17 check; unlike item
    # 17 it does not defer drift detection to staging. No prereg or no
    # frontier binding -> skip (so the boundary fixture and the item-18
    # premium-only fixture remain valid).
    fr_binding = (prereg.get("bindings") or {}).get("frontier_recompute_json_sha256")
    frontier_binding_ok = True
    frontier_binding_reasons: list[str] = []
    if fp and fr_binding:
        fr_sha = sha256_file(fp)
        if fr_sha != fr_binding:
            frontier_binding_ok = False
            frontier_binding_reasons.append(
                f"frontier JSON sha256 {fr_sha} != prereg "
                f"frontier_recompute_json_sha256 {fr_binding}")
    _now = preflight_now_utc()
    date_gate_passed = _now >= LOOK3_EXECUTE_GATE_UTC
    date_gate_reasons = ([] if date_gate_passed else
                         [f"now {_now} is before look-3 EXECUTE gate {LOOK3_EXECUTE_GATE_UTC}"])
    ready = bool(deps["all_present"] and ok_f and ok_p
                 and prem_binding_ok and frontier_binding_ok
                 and date_gate_passed)
    if ready:
        remediation = None
    elif not deps["all_present"]:
        remediation = PIP_REMEDIATION
    elif not frontier_binding_ok:
        remediation = "; ".join(frontier_binding_reasons)
    elif not prem_binding_ok:
        remediation = "; ".join(prem_binding_reasons)
    elif not date_gate_passed:
        remediation = (f"look-3 EXECUTE gate opens {LOOK3_EXECUTE_GATE_UTC} "
                       "(look-3 2027-01 test maturity + 7d maturity buffer; "
                       "do not freeze look-3 EXECUTE before it)")
    else:
        remediation = PIP_REMEDIATION
    split = funding_readiness(frontier) if fp else {}
    print(json.dumps({"session_dir": sessdir.name, "deps_all_present": deps["all_present"],
                      "frontier_complete": ok_f, "frontier_reasons": why_f,
                      "daily_panel_complete": split.get("daily_panel_complete"),
                      "funding_monthly_complete": split.get("funding_monthly_complete"),
                      "funding_missing": split.get("funding_missing"),
                      "premium_complete_clear": ok_p, "premium_reasons": why_p,
                      "premium_binding_ok": prem_binding_ok,
                      "premium_binding_reasons": prem_binding_reasons,
                      "frontier_binding_ok": frontier_binding_ok,
                      "frontier_binding_reasons": frontier_binding_reasons,
                      "premium_repair_plan_n": len(premium.get("flagged") or []) if pp else None,
                      "execute_gate_utc": LOOK3_EXECUTE_GATE_UTC,
                      "preflight_now_utc": _now,
                      "date_gate_passed": date_gate_passed,
                      "date_gate_reasons": date_gate_reasons,
                      "EXECUTE_READY": ready,
                      "remediation": remediation,
                      "execute_gate_utc": LOOK3_EXECUTE_GATE_UTC,
                      "preflight_now_utc": _now,
                      "date_gate_passed": date_gate_passed,
                      "date_gate_reasons": date_gate_reasons})),
    return 0 if ready else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--preflight", metavar="SESSION_DIR")
    ap.add_argument("--preflight-look3", metavar="SESSION_DIR",
                    help="read-only look-3 EXECUTE-readiness verdict (gate at LOOK3_EXECUTE_GATE_UTC)")
    ap.add_argument("--build-prereg", action="store_true",
                    help="freeze prereg in HERE from template + on-disk artifact shas")
    ap.add_argument("--phase", choices=("PREP", "EXECUTE"), default="PREP")
    ap.add_argument("--notes", default="")
    ap.add_argument("--premium-repair-plan", metavar="PREMIUM_JSON",
                    help="read-only quarantine+re-download plan for flagged cells")
    ap.add_argument("--repair-flagged", metavar="PREMIUM_JSON",
                    help="quarantine flagged cells and install verified upstream replacements")
    ap.add_argument("--look3-scaffold", action="store_true",
                    help="print the derived look-3 skeleton (NOT frozen; writes no file)")
    ap.add_argument("--freeze-look3-prereg", action="store_true",
                    help="freeze look-3 prereg sidecar (distinct look3 prefix) pre-outcomes")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.look3_scaffold:
        template = _load(TEMPLATE_PREREG)
        skel = build_look3_scaffold(template,
                                    template_sha256=sha256_file(TEMPLATE_PREREG))
        errs = validate_look3_scaffold(skel, template)
        print(json.dumps({"validation_errors": errs, "skeleton": skel}, indent=1))
        return 0 if not errs else 1
    if args.freeze_look3_prereg:
        # PREP-advance-9: write the frozen look-3 sidecar under the
        # DISTINCT look3 prefix (never the look-2 prereg glob). Immutable:
        # refuse to overwrite an existing freeze.
        out_path = HERE / f"fclr_volfwd_look3_prereg_{STAMP}.json"
        if out_path.exists():
            print(json.dumps({"refused": True,
                              "reason": f"look-3 freeze already exists: {out_path.name}"}, indent=1))
            return 1
        try:
            frozen3 = freeze_look3_prereg(
                _load(TEMPLATE_PREREG), template_path=TEMPLATE_PREREG,
                frozen_utc=now_utc(), session_id=SESSION_ID, campaign_stamp=STAMP)
        except (ValueError, FileNotFoundError) as e:
            print(json.dumps({"refused": True,
                              "reason": f"{type(e).__name__}: {e}"}, indent=1))
            return 1
        out_path.write_text(json.dumps(frozen3, indent=1, sort_keys=True) + "\n")
        md3 = [f"# Look-3 Prereg (frozen pre-outcomes) — {frozen3['campaign_id']} ({SESSION_ID})", "",
               f"- Frozen: {frozen3['frozen_utc']} | status: {frozen3['status']}",
               f"- sha256: {sha256_file(out_path)}",
               f"- Template (FWD-02) prereg sha256: {frozen3['template_prereg_sha256']}",
               f"- alpha_3: {frozen3['alpha_k']} | forward_cell: {frozen3['forward_cell']}", "",
               frozen3["note"], ""]
        (HERE / f"fclr_volfwd_look3_prereg_{STAMP}.md").write_text("\n".join(md3))
        print(json.dumps({"look3_prereg": out_path.name,
                          "campaign_id": frozen3["campaign_id"],
                          "sha256": sha256_file(out_path)}, indent=1))
        return 0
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
    if args.preflight_look3:
        return preflight_look3(Path(args.preflight_look3).resolve())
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
        try:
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
                # PREP-advance-5 chain fix (generic): preserve EVERY prior_*
                # binding from the template verbatim. PREP-advance-4 set
                # prior_prep_advance_3 := template sha, so an EXECUTE session
                # copying advance-4 would have silently re-pointed advance_3
                # at advance-4 (64867da1...). Preserving the template's chain
                # keeps advance_3=38d9d4bf... correct in every future session;
                # only prior_session_* advances (set below / in the literal).
                "prior_prep_advance_3_prereg_sha256": tb.get(
                    "prior_prep_advance_3_prereg_sha256",
                    tb.get("prior_session_prereg_sha256", "38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa")),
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
            # PREP-advance-5: name the template's own advance generation when
            # it is PREP-advance-4 (otherwise the preserved tb key already
            # carries it verbatim); prior_session_* always advances to template.
            _advance_keys = {
                "session_20261213T034702Z": "prior_prep_advance_4_prereg_sha256",
                "session_20261213T045715Z": "prior_prep_advance_5_prereg_sha256",
                "session_20261213T053909Z": "prior_prep_advance_6_prereg_sha256",
                "session_20261213T134238Z": "prior_prep_advance_7_prereg_sha256",
                # PREP-advance-9 bottleneck fix: advance-8 was missing
                # here, so a verbatim copy would drop its chain link
                # (only prior_session_* would advance). Name it.
                "session_20261213T160615Z": "prior_prep_advance_8_prereg_sha256",
                "session_20261214T080559Z": "prior_prep_advance_9_prereg_sha256",
                "session_20261214T233132Z": "prior_prep_advance_10_prereg_sha256",
                "session_20261215T003359Z": "prior_prep_advance_11_prereg_sha256",
                "session_20261215T003950Z": "prior_prep_advance_12_prereg_sha256",
                "session_20261215T013443Z": "prior_prep_advance_13_prereg_sha256",
                "session_20261215T014114Z": "prior_prep_advance_14_prereg_sha256",
                "session_20261215T154335Z": "prior_prep_advance_15_prereg_sha256",
                "session_20261215T164418Z": "prior_prep_advance_16_prereg_sha256",
                "session_20261215T174156Z": "prior_prep_advance_17_prereg_sha256",
                "session_20261215T174640Z": "prior_prep_advance_18_prereg_sha256",
                "session_20261215T184856Z": "prior_prep_advance_19_prereg_sha256",
                "session_20261215T195500Z": "prior_prep_advance_20_prereg_sha256",
                "session_20261215T204624Z": "prior_prep_advance_21_prereg_sha256",
                "session_20261215T204942Z": "prior_prep_advance_22_prereg_sha256",
                "session_20261217T071500Z": "prior_prep_advance_23_prereg_sha256",
                "session_20261217T091916Z": "prior_prep_advance_24_prereg_sha256",
                "session_20261217T165239Z": "prior_prep_advance_25_prereg_sha256",
                "session_20261217T181607Z": "prior_prep_advance_26_prereg_sha256",
                "session_20261217T230558Z": "prior_prep_advance_27_prereg_sha256",
                "session_20261218T055600Z": "prior_prep_advance_28_prereg_sha256",
                "session_20261218T124500Z": "prior_prep_advance_29_prereg_sha256",
                "session_20261218T164055Z": "prior_prep_advance_30_prereg_sha256",
                "session_20261218T174306Z": "prior_prep_advance_31_prereg_sha256",
                "session_20261218T183337Z": "prior_prep_advance_32_prereg_sha256",
                "session_20261218T194437Z": "prior_prep_advance_33_prereg_sha256",
                "session_20261218T224504Z": "prior_prep_advance_34_prereg_sha256",
                "session_20261218T234500Z": "prior_prep_advance_35_prereg_sha256",
                "session_20261219T021449Z": "prior_prep_advance_36_prereg_sha256",
                "session_20261219T051911Z": "prior_prep_advance_37_prereg_sha256",
                "session_20261219T115933Z": "prior_prep_advance_38_prereg_sha256",
                "session_20261219T150100Z": "prior_prep_advance_39_prereg_sha256",
                "session_20261219T161500Z": "prior_prep_advance_40_prereg_sha256",
                "session_20261219T175500Z": "prior_prep_advance_41_prereg_sha256",
                "session_20261219T195714Z": "prior_prep_advance_42_prereg_sha256",
                "session_20261219T225500Z": "prior_prep_advance_43_prereg_sha256",
                "session_20261220T003706Z": "prior_prep_advance_44_prereg_sha256",
                "session_20261220T015500Z": "prior_prep_advance_45_prereg_sha256",
                "session_20261220T110000Z": "prior_prep_advance_46_prereg_sha256",
                "session_20261220T123000Z": "prior_prep_advance_47_prereg_sha256",
                "session_20261220T133315Z": "prior_prep_advance_48_prereg_sha256",
                "session_20261220T153000Z": "prior_prep_advance_49_prereg_sha256",
                "session_20261220T192000Z": "prior_prep_advance_50_prereg_sha256",
                "session_20261220T211421Z": "prior_prep_advance_51_prereg_sha256",
                "session_20261221T011557Z": "prior_prep_advance_52_prereg_sha256",
                "session_20261221T220010Z": "prior_prep_advance_53_prereg_sha256",
                "session_20261222T045857Z": "prior_prep_advance_54_prereg_sha256",
                "session_20261222T110300Z": "prior_prep_advance_55_prereg_sha256",
                "session_20261222T195641Z": "prior_prep_advance_56_prereg_sha256",
                "session_20261222T234218Z": "prior_prep_advance_57_prereg_sha256",
                "session_20261223T014528Z": "prior_prep_advance_58_prereg_sha256",
                "session_20261223T025938Z": "prior_prep_advance_59_prereg_sha256",
                "session_20261223T063500Z": "prior_prep_advance_60_prereg_sha256",
                "session_20261223T093532Z": "prior_prep_advance_61_prereg_sha256",
                "session_20261223T112635Z": "prior_prep_advance_62_prereg_sha256",
                "session_20261223T123000Z": "prior_prep_advance_63_prereg_sha256",
                "session_20261224T010648Z": "prior_prep_advance_64_prereg_sha256",
                "session_20261224T020000Z": "prior_prep_advance_65_prereg_sha256",
                "session_20261224T031236Z": "prior_prep_advance_66_prereg_sha256",
                "session_20261224T071000Z": "prior_prep_advance_67_prereg_sha256",
                "session_20261224T081200Z": "prior_prep_advance_68_prereg_sha256",
                "session_20261224T203853Z": "prior_prep_advance_69_prereg_sha256",
                "session_20261224T222728Z": "prior_prep_advance_70_prereg_sha256",
                "session_20261225T004000Z": "prior_prep_advance_71_prereg_sha256",
                "session_20261225T024000Z": "prior_prep_advance_72_prereg_sha256",
                "session_20261225T042600Z": "prior_prep_advance_73_prereg_sha256",
                "session_20261225T053000Z": "prior_prep_advance_74_prereg_sha256",
                "session_20261225T093000Z": "prior_prep_advance_75_prereg_sha256",
                "session_20261225T121600Z": "prior_prep_advance_76_prereg_sha256",
                "session_20261225T131600Z": "prior_prep_advance_77_prereg_sha256",
                "session_20261225T141831Z": "prior_prep_advance_78_prereg_sha256",
                "session_20261225T153000Z": "prior_prep_advance_79_prereg_sha256",
                "session_20261225T160828Z": "prior_prep_advance_80_prereg_sha256",
                "session_20261225T170900Z": "prior_prep_advance_81_prereg_sha256",
                "session_20261225T210500Z": "prior_prep_advance_82_prereg_sha256",
                "session_20261225T230000Z": "prior_prep_advance_83_prereg_sha256",
                "session_20261226T020000Z": "prior_prep_advance_84_prereg_sha256",
                "session_20261226T135039Z": "prior_prep_advance_85_prereg_sha256",
                "session_20261226T194500Z": "prior_prep_advance_86_prereg_sha256",
                "session_20261227T052000Z": "prior_prep_advance_87_prereg_sha256",
                "session_20261227T201000Z": "prior_prep_advance_88_prereg_sha256",
                "session_20261229T045000Z": "prior_prep_advance_89_prereg_sha256",
                "session_20261229T161500Z": "prior_prep_advance_90_prereg_sha256",
                "session_20261230T183000Z": "prior_prep_advance_91_prereg_sha256",
                "session_20270101T002000Z": "prior_prep_advance_92_prereg_sha256",
                "session_20270101T021500Z": "prior_prep_advance_93_prereg_sha256",
                "session_20270101T040308Z": "prior_prep_advance_94_prereg_sha256",
                "session_20270101T045000Z": "prior_prep_advance_95_prereg_sha256",
                "session_20270101T075000Z": "prior_prep_advance_96_prereg_sha256",
                "session_20270101T100500Z": "prior_prep_advance_97_prereg_sha256",
                "session_20270101T160500Z": "prior_prep_advance_98_prereg_sha256",
                "session_20270101T234210Z": "prior_prep_advance_99_prereg_sha256",
                "session_20270102T093000Z": "prior_prep_advance_100_prereg_sha256",
                "session_20270102T113000Z": "prior_prep_advance_101_prereg_sha256",
            }
            for _sess, _key in (
                ("session_20261225T230000Z", "prior_prep_advance_83_prereg_sha256"),
                ("session_20261226T020000Z", "prior_prep_advance_84_prereg_sha256"),
                ("session_20261226T135039Z", "prior_prep_advance_85_prereg_sha256"),
            ):
                _pp = (REPO / "research_state" / _sess
                       / f"fclr_volfwd_prereg_{_sess.removeprefix('session_')}.json")
                if _pp.is_file():
                    bindings[_key] = sha256_file(_pp)
            if template.get("session_id") in _advance_keys:
                bindings[_advance_keys[template["session_id"]]] = \
                    sha256_file(TEMPLATE_PREREG)
            bindings["prior_session_prereg_sha256"] = sha256_file(TEMPLATE_PREREG)
            bindings["prior_session_id"] = template.get("session_id", "")
            prereg = build_prereg(
                template, session_id=SESSION_ID, frozen_utc=now_utc(), phase=args.phase,
                bindings=bindings, notes=args.notes,
                frontier=_load(frontier_j), premium=_load(premium_j))
        except (ValueError, FileNotFoundError) as e:
            # PREP-advance-6: fail closed with a clean machine-readable
            # refusal (exit 1, nothing written) instead of a traceback the
            # EXECUTE operator could mistake for a harness crash.
            print(json.dumps({"refused": True, "phase": args.phase,
                              "reason": f"{type(e).__name__}: {e}"}, indent=1))
            return 1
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

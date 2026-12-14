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
  * Complete-panel staged-recompute execution (--self-test,
    PREP-advance-11, section 2C item 2): advance-8 pinned the recompute
    but never RAN it, and ran the staged eval only on an empty fake panel
    (INCONCLUSIVE). The self-test now extends the same temp fake repo
    with a synthetic COMPLETE determinate panel under its data_cache
    (5 symbols x 85 days x 3 kline kinds + 8h funding 2026-06..2027-01,
    seeded stdlib RNG), re-runs the ALREADY staged eval to a determinate
    verdict (NOT_SUPPORTED/SUPPORTED..., never INCONCLUSIVE), restores a
    pristine recompute template copy (staging is one-shot fail-closed on
    already-staged pins), re-stages recompute with the new eval pins, and
    actually RUNS the staged recompute requiring all_checks_match=true.
    Synthetic temp data only; no real December outcome is touched.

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
import math
import random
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
    _cp_summary: dict = {}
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
            _pf = subprocess.run([sys.executable, str(fake_drv), "--preflight", str(fake_sess)],
                                 capture_output=True, text=True, timeout=180)
            checks["cli_preflight_complete_exit0"] = (
                _pf.returncode == 0 and '"EXECUTE_READY": true' in _pf.stdout)
            _pb = subprocess.run([sys.executable, str(fake_drv), "--build-prereg",
                                  "--phase", "EXECUTE", "--notes", "self-test cli pass-path"],
                                 capture_output=True, text=True, timeout=180)
            _built_path = fake_sess / "fclr_volfwd_prereg_20990101T000000Z.json"
            _built = json.loads(_built_path.read_text()) if _built_path.exists() else {}
            _bb = _built.get("bindings", {})
            _tb = template.get("bindings", {})
            checks["cli_build_prereg_execute_chain"] = (
                _pb.returncode == 0
                and _built.get("phase") == "EXECUTE"
                and _built.get("frozen_before_outcomes") is True
                and _bb.get("prior_session_prereg_sha256") == sha256_file(TEMPLATE_PREREG)
                and _bb.get("prior_session_id") == template.get("session_id", "")
                and all(_bb.get(k) == v for k, v in _tb.items()
                        if k.startswith("prior_")
                        and not k.startswith("prior_session_"))
                and _built.get("design") == template.get("design"))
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
            # PREP-advance-11 (section 2C item 2): complete-panel staged
            # recompute EXECUTION. Advance-8 staged (pinned) the recompute
            # but never ran it, and its staged eval saw only the empty fake
            # panel (INCONCLUSIVE above). Populate this SAME temp fake
            # repo's data_cache with a synthetic COMPLETE determinate
            # panel, re-run the already-staged eval (its prereg/manifest/
            # frontier sha constants are unchanged -- data_cache is not a
            # pinned sibling), restore a pristine recompute template
            # (the staging helper refuses already-staged pins fail-closed),
            # re-stage recompute from the new eval pins, and RUN it.
            _cp_cache = fake_rs / "data_cache"
            _cp_syms = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
            _cp_days = [date(2026, 10, 15) + timedelta(days=_di)
                        for _di in range(85)]
            for _si, _sym in enumerate(_cp_syms):
                _rng = random.Random(20261214 + 7919 * _si)
                _price = 100.0 * (_si + 1)
                for _fy, _fm in ((2026, 6), (2026, 7), (2026, 8), (2026, 9),
                                 (2026, 10), (2026, 11), (2026, 12), (2027, 1)):
                    _mdir = _cp_cache / f"{_sym}_{_fy}_{_fm:02d}"
                    _mdir.mkdir(parents=True, exist_ok=True)
                    _frows = []
                    _fcur = datetime(_fy, _fm, 1, tzinfo=timezone.utc)
                    _fend = (datetime(_fy + 1, 1, 1, tzinfo=timezone.utc)
                             if _fm == 12 else
                             datetime(_fy, _fm + 1, 1, tzinfo=timezone.utc))
                    while _fcur < _fend:
                        _frows.append(
                            f"{int(_fcur.timestamp() * 1000)},"
                            f"{_rng.gauss(0, 0.0002):.10f}\n")
                        _fcur += timedelta(hours=8)
                    (_mdir / f"{_sym}-fundingRate-{_fy}-{_fm:02d}.csv").write_text(
                        "calc_time,last_funding_rate\n" + "".join(_frows))
                for _di, _day in enumerate(_cp_days):
                    _ds = _day.isoformat()
                    _bdir = _cp_cache / f"{_sym}_{_day.year}_{_day.month:02d}"
                    _bdir.mkdir(parents=True, exist_ok=True)
                    _mk, _pr, _ix = [], [], []
                    for _h in range(24):
                        _vol = 0.0012 + 0.001 * abs(
                            math.sin(_di * 0.7 + _h * 0.11 + _si))
                        _price *= math.exp(_rng.gauss(0, _vol))
                        _ms = int(datetime(_day.year, _day.month, _day.day,
                                           _h, tzinfo=timezone.utc).timestamp() * 1000)
                        _prem = _rng.gauss(0, 0.0002)
                        _idx = _price * (1.0 - _prem)
                        _mk.append(f"{_ms},{_price:.10f},{_price:.10f},"
                                   f"{_price:.10f},{_price:.10f},1\n")
                        _pr.append(f"{_ms},{_prem:.10f},{_prem:.10f},"
                                   f"{_prem:.10f},{_prem:.10f},1\n")
                        _ix.append(f"{_ms},{_idx:.10f},{_idx:.10f},"
                                   f"{_idx:.10f},{_idx:.10f},1\n")
                    for _pre, _rows in (("markPriceKlines", _mk),
                                        ("premiumIndexKlines", _pr),
                                        ("indexPriceKlines", _ix)):
                        _fdir = _bdir / f"{_pre}-{_ds}"
                        _fdir.mkdir(parents=True, exist_ok=True)
                        (_fdir / f"{_sym}-1h-{_ds}.csv").write_text(
                            "open_time,open,high,low,close,volume\n"
                            + "".join(_rows))
            _er2 = subprocess.run([sys.executable, str(_fake_eval_py)],
                                  capture_output=True, text=True, timeout=600,
                                  cwd=str(fake_sess))
            _eout2 = _er2.stdout + _er2.stderr
            _edoc2 = (json.loads(_fake_eval_json.read_text())
                      if _fake_eval_json.is_file() else {})
            _cells2 = _edoc2.get("cells", {})
            _lin2 = (next(iter(_cells2.values()), {}).get("lineage", {})
                     if isinstance(_cells2, dict) else {})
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
            _rc2 = _consts(_fake_rec_py)
            _fake_rec_json = fake_sess / "fclr_volfwd_recompute_20990101T000000Z.json"
            _rr2 = subprocess.run([sys.executable, str(_fake_rec_py)],
                                  capture_output=True, text=True, timeout=600,
                                  cwd=str(fake_sess))
            _recdoc2 = (json.loads(_fake_rec_json.read_text())
                        if _fake_rec_json.is_file() else {})
            checks["cli_staged_recompute_runs_all_checks_match_complete_panel"] = (
                _er2.returncode == 0
                and "prereg sha mismatch" not in _eout2
                and "AssertionError" not in _eout2
                and _edoc2.get("verdict") in (
                    "NOT_SUPPORTED", "SUPPORTED_FORWARD_PILOT")
                and _edoc2.get("prereg_sha256") == _prereg_sha
                and _lin2.get("panel_rows") == 10200
                and _lin2.get("train_rows_raw") == 3600
                and _lin2.get("test_rows_raw") == 3720
                and _lin2.get("duplicate_keys") == 0
                and _sr2.returncode == 0
                and _rc2.get("INVALID_EVAL_SHA") == _pins2["INVALID_EVAL_SHA256"]
                and _rc2.get("EVAL_PY_SHA") == _pins2["EVAL_PY_SHA256"]
                and _rc2.get("PREREG_JSON_SHA") == _prereg_sha
                and _rr2.returncode == 0
                and _recdoc2.get("all_checks_match") is True
                and _recdoc2.get("verdict") == _edoc2.get("verdict")
                and _recdoc2.get("reproduces_eval") is True)
            _cp_summary = {
                "synthetic_complete_panel_rows": _lin2.get("panel_rows"),
                "train_rows_raw": _lin2.get("train_rows_raw"),
                "test_rows_raw": _lin2.get("test_rows_raw"),
                "eval_verdict": _edoc2.get("verdict"),
                "recompute_n_checks": _recdoc2.get("n_checks"),
                "recompute_all_checks_match": _recdoc2.get("all_checks_match"),
                "note": ("Temp fake-repo synthetic panel only (seeded stdlib "
                         "RNG, 5 syms x 85 days); no real outcome touched."),
            }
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
        checks.setdefault("cli_build_prereg_execute_chain", False)
        checks.setdefault("cli_build_prereg_execute_refuses_incomplete_clean", False)
        checks.setdefault("cli_stage_eval_wrong_prereg_sha_refuses_unchanged", False)
        checks.setdefault("cli_stage_eval_pins_match_prereg_bindings", False)
        checks.setdefault("cli_staged_eval_passes_prereg_and_binding_asserts", False)
        checks.setdefault("cli_stage_recompute_pins_match_recompute_pins", False)
        checks.setdefault(
            "cli_staged_recompute_runs_all_checks_match_complete_panel", False)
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
        "complete_panel_rehearsal": _cp_summary,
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
            }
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

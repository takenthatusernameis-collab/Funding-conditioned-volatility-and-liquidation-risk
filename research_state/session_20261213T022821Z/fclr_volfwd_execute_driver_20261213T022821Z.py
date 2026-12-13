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

Modes:
  --self-test            Temp-dir fixtures proving every refusal + the happy
                         path (design identity vs the real PREP prereg,
                         pin correctness vs hashlib). Writes
                         fclr_volfwd_execute_driver_check_<UTC>.json/.md.
  --preflight <sessdir>  Read-only EXECUTE-readiness verdict for a session
                         dir (deps + frontier + premium); exit 0 iff ready.
  --build-prereg <...>   Freeze a prereg (PREP or EXECUTE phase) from the
                         template PREP prereg, binding the supplied shas.

Stdlib only in this driver itself. No outcome, target, or December price
data is read in any mode (frontier/premium JSONs are coverage/QC inputs).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STAMP = HERE.name.removeprefix("session_")
CAMPAIGN_ID = "FCLR-VOL-FWD-02-20261212T091813Z"
SESSION_ID = HERE.name
EXPECTED_PREMIUM_CELLS = 425  # 5 symbols x 85 panel days (2026-10-15..2027-01-07)


def _latest_prior_prereg() -> Path | None:
    """Latest prior session's prereg (dynamic, PREP-advance-3).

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


def frontier_verdict(frontier: dict) -> tuple[bool, list[str]]:
    reasons = []
    if frontier.get("campaign_id") != CAMPAIGN_ID:
        reasons.append(f"campaign_id mismatch: {frontier.get('campaign_id')!r}")
    if frontier.get("panel_and_funding_complete") is not True:
        reasons.append(
            "panel_and_funding_complete is not true "
            f"(n_incomplete_symbol_days={frontier.get('n_incomplete_symbol_days')}, "
            f"funding_missing={frontier.get('funding_missing')})")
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
    out = {
        "campaign_id": CAMPAIGN_ID, "session_id": SESSION_ID,
        "generated_utc": now_utc(), "mode": "SELF_TEST_NO_OUTCOMES",
        "checks": checks, "all_checks_match": all(checks.values()),
        "deps_preflight_now": deps,
        "execute_order": ("pip install -r requirements.txt -> backfill remainder -> "
                          "frontier complete=true -> premium 0-flagged/425 -> driver "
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
    print(json.dumps({"session_dir": sessdir.name, "deps_all_present": deps["all_present"],
                      "frontier_complete": ok_f, "frontier_reasons": why_f,
                      "premium_complete_clear": ok_p, "premium_reasons": why_p,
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
    args = ap.parse_args()
    if args.self_test:
        return self_test()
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
            "prior_prep_advance_2_prereg_sha256": sha256_file(TEMPLATE_PREREG),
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
    ap.error("one of --self-test/--preflight/--build-prereg required")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

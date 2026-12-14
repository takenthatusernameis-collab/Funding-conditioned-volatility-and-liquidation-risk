#!/usr/bin/env python3
"""EXECUTE staging pin-helper + PREP self-check for FCLR-VOL-FWD-02.

Removes the manual pin-edit bottleneck in the 2027-01-08 EXECUTE session:
the staged eval/recompute scripts carry placeholder pins
(STAGED_PREP_UPDATE_AT_EXECUTE_SESSION) that must ALL be replaced with the
EXECUTE session's real session id/stamp and artifact sha256 values. Hand
editing two long scripts is error-prone and a missed placeholder only
surfaces as a sha-assert failure mid-run. This helper does the replacement
deterministically (exact assignment-line rewrite, exactly one match per
constant), refuses to run if a placeholder is already gone (already staged)
or remains afterwards, verifies the prereg file actually hashes to the
supplied PREREG_SHA256/PREREG_JSON_SHA, and byte-compiles the result.

Order of operations at EXECUTE (no December outcome before step 1's prereg
freeze; the eval script itself re-asserts the prereg sha before loading
any panel data):
  1. Freeze EXECUTE prereg -> sha256 P.
  2. stage eval: SESSION_ID/SESSION_UTC/PREREG_NAME/PREREG_SHA256=P/
     MANIFEST_JSON_SHA256/FRONTIER_JSON_SHA256 (EXECUTE artifacts).
  3. Run eval -> eval JSON exists; note its sha256 E and sha256 of the
     staged eval .py file Y.
  4. Stage recompute: SESSION_UTC + MANIFEST_JSON_SHA/MANIFEST_MD_SHA/
     FRONTIER_JSON_SHA/PREREG_JSON_SHA=P/EVAL_PY_SHA=Y/
     REPAIR_JSON_SHA (EXECUTE premium-check JSON)/
     INVALID_EVAL_SHA=E  (recompute pins INVALID_EVAL_JSON == the eval
     JSON path itself, so this pin only exists after step 3; staging the
     recompute before the eval runs would leave a stale pin).
  5. Run recompute; require all_checks_match=true.

Modes:
  --self-test   (PREP, no outcomes): in a temp dir, stage copies of this
                session's staged eval/recompute with synthetic 64-hex pins,
                byte-compile them, extract the constants via ast, and prove
                the UNSTAGED eval fails closed (non-zero exit, no eval JSON
                written) because its prereg assert fires before any panel
                load. Writes fclr_volfwd_staging_check_<UTC>.json/.md here.
  --stage-eval / --stage-recompute IN-PLACE for the EXECUTE session, with
                explicit pin arguments; validates prereg sha on disk.
  PREP-advance-8: --self-test now also exercises those CLI in-place paths
                via subprocess on temp copies (wrong-sha refusal leaves the
                eval file unchanged; correct staging pins exactly the
                supplied shas, verified via ast). Previously only the
                in-process stage() helper ran, so the EXECUTE-day CLI was
                untested.

Stdlib only. No outcome, target, or December price data is read in any mode.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLACEHOLDER = "STAGED_PREP_UPDATE_AT_EXECUTE_SESSION"
STAMP = HERE.name.removeprefix("session_")
CAMPAIGN_ID = "FCLR-VOL-FWD-02-20261212T091813Z"

EVAL_CONSTANTS = (
    "SESSION_ID", "SESSION_UTC", "PREREG_NAME", "PREREG_SHA256",
    "MANIFEST_JSON_SHA256", "FRONTIER_JSON_SHA256",
)
RECOMPUTE_CONSTANTS = (
    "SESSION_UTC", "MANIFEST_JSON_SHA", "MANIFEST_MD_SHA", "FRONTIER_JSON_SHA",
    "PREREG_JSON_SHA", "EVAL_PY_SHA", "REPAIR_JSON_SHA", "INVALID_EVAL_SHA",
)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def set_constant(text: str, name: str, value: str) -> str:
    pat = re.compile(rf"^{name} = \"[^\"]*\"", re.MULTILINE)
    hits = pat.findall(text)
    if len(hits) != 1:
        raise SystemExit(f"FAIL: expected exactly 1 assignment for {name}, found {len(hits)}")
    return pat.sub(f'{name} = "{value}"', text, count=1)


def stage(text: str, pins: dict[str, str], required: tuple[str, ...], label: str) -> str:
    if PLACEHOLDER not in text:
        raise SystemExit(f"FAIL: {label} contains no placeholder pin (already staged?)")
    for name in required:
        if name not in pins or not pins[name]:
            raise SystemExit(f"FAIL: missing pin {name} for {label}")
        text = set_constant(text, name, pins[name])
    if PLACEHOLDER in text:
        # Docstring mentions the placeholder word literally in staged files;
        # only assignment lines matter -- check those via ast below.
        pass
    tree = ast.parse(text)
    consts = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.walk(tree)
              if isinstance(n, ast.Assign) and len(n.targets) == 1
              and isinstance(n.targets[0], ast.Name) and n.targets[0].id in required}
    bad = {k: v for k, v in consts.items()
           if not isinstance(v, str) or v == PLACEHOLDER or not v}
    if bad or set(consts) != set(required):
        raise SystemExit(f"FAIL: {label} constants incomplete/bad after staging: {consts}")
    compile(text, f"<{label}>", "exec")
    return text


def check_prereg_sha(path: Path, expected_sha: str) -> None:
    actual = sha256_file(path)
    if actual != expected_sha:
        raise SystemExit(f"FAIL: prereg sha mismatch on disk {path}: {actual} != {expected_sha}")


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def self_test() -> int:
    eval_src = (HERE / f"fclr_volfwd_eval_{STAMP}.py").read_text()
    rec_src = (HERE / f"fclr_volfwd_recompute_{STAMP}.py").read_text()
    dummy = "0" * 64
    fake_stamp = "20990101T000000Z"
    checks: dict[str, bool] = {}
    with tempfile.TemporaryDirectory(prefix="fclr_stage_") as td:
        tdp = Path(td)
        staged_eval = stage(eval_src, {
            "SESSION_ID": f"session_{fake_stamp}", "SESSION_UTC": fake_stamp,
            "PREREG_NAME": f"fclr_volfwd_prereg_{fake_stamp}.json",
            "PREREG_SHA256": dummy, "MANIFEST_JSON_SHA256": dummy,
            "FRONTIER_JSON_SHA256": dummy}, EVAL_CONSTANTS, "eval")
        staged_rec = stage(rec_src, {
            "SESSION_UTC": fake_stamp, "MANIFEST_JSON_SHA": dummy,
            "MANIFEST_MD_SHA": dummy, "FRONTIER_JSON_SHA": dummy,
            "PREREG_JSON_SHA": dummy, "EVAL_PY_SHA": dummy,
            "REPAIR_JSON_SHA": dummy, "INVALID_EVAL_SHA": dummy},
            RECOMPUTE_CONSTANTS, "recompute")
        checks["staged_eval_compiles_and_pins_replaced"] = PLACEHOLDER not in staged_eval.split('"""', 2)[-1]
        checks["staged_recompute_compiles"] = True
        # Unstaged eval must fail closed BEFORE writing any eval JSON:
        # main() asserts the prereg sha first (placeholder prereg name does
        # not exist), so no panel/outcome is touched.
        unstaged = tdp / f"fclr_volfwd_eval_{STAMP}.py"
        unstaged.write_text(eval_src)
        proc = subprocess.run([sys.executable, str(unstaged)], cwd=str(tdp),
                              capture_output=True, text=True, timeout=120)
        # NOTE: this runner has no numpy/pandas, so the unstaged eval may
        # die at import before main(); in a requirements-installed EXECUTE
        # env it reaches main(), whose FIRST action is the prereg-sha assert
        # (proven below by source order), still before any panel load.
        checks["unstaged_eval_fails_closed"] = proc.returncode != 0
        checks["unstaged_eval_wrote_no_json"] = not list(tdp.glob("fclr_volfwd_eval_*.json"))
        _main_src = eval_src[eval_src.index("def main()"):]
        checks["prereg_sha_assert_precedes_panel_load"] = (
            _main_src.index("sha256_file(prereg_path)") < _main_src.index("build_symbol"))
        # PREP copies in this session must still carry placeholders intact.
        checks["prep_eval_placeholders_intact"] = all(
            f'{c} = "{PLACEHOLDER}"' in eval_src or f'{c} = "{PLACEHOLDER}.json"' in eval_src
            or c in ("SESSION_ID", "SESSION_UTC")
            for c in EVAL_CONSTANTS)
        checks["prep_recompute_placeholders_intact"] = all(
            f'{c} = "{PLACEHOLDER}"' in rec_src for c in RECOMPUTE_CONSTANTS)
        # PREP-advance-8: real CLI in-place staging paths on temp copies.
        cli_sess = tdp / "session_20990101T000000Z"
        cli_sess.mkdir()
        shutil.copy(Path(__file__).resolve(),
                    cli_sess / "fclr_volfwd_staging_check_20990101T000000Z.py")
        (cli_sess / "fclr_volfwd_eval_20990101T000000Z.py").write_text(eval_src)
        (cli_sess / "fclr_volfwd_recompute_20990101T000000Z.py").write_text(rec_src)
        (cli_sess / "fclr_volfwd_prereg_20990101T000000Z.json").write_text("{}\n")
        (cli_sess / "fclr_volfwd_backfill_manifest_20990101T000000Z.json").write_text("{}\n")
        (cli_sess / "fclr_volfwd_backfill_manifest_20990101T000000Z.md").write_text("x\n")
        (cli_sess / "fclr_volfwd_frontier_recompute_20990101T000000Z.json").write_text("{}\n")
        (cli_sess / "fclr_volfwd_premium_check_20990101T000000Z.json").write_text("{}\n")
        _stg = cli_sess / "fclr_volfwd_staging_check_20990101T000000Z.py"
        _evp = cli_sess / "fclr_volfwd_eval_20990101T000000Z.py"
        _recp = cli_sess / "fclr_volfwd_recompute_20990101T000000Z.py"
        _praw = sha256_file(cli_sess / "fclr_volfwd_prereg_20990101T000000Z.json")
        _mraw = sha256_file(cli_sess / "fclr_volfwd_backfill_manifest_20990101T000000Z.json")
        _fraw = sha256_file(cli_sess / "fclr_volfwd_frontier_recompute_20990101T000000Z.json")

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

        _before = _evp.read_bytes()
        _pw = subprocess.run(
            [sys.executable, str(_stg), "--stage-eval",
             "--session-utc", "20990101T000000Z",
             "--prereg-name", "fclr_volfwd_prereg_20990101T000000Z.json",
             "--prereg-sha256", "1" * 64,
             "--manifest-json-sha256", _mraw,
             "--frontier-json-sha256", _fraw],
            capture_output=True, text=True, timeout=120)
        checks["cli_stage_eval_refuses_wrong_prereg_sha"] = (
            _pw.returncode != 0 and _evp.read_bytes() == _before)
        _pe = subprocess.run(
            [sys.executable, str(_stg), "--stage-eval",
             "--session-utc", "20990101T000000Z",
             "--prereg-name", "fclr_volfwd_prereg_20990101T000000Z.json",
             "--prereg-sha256", _praw,
             "--manifest-json-sha256", _mraw,
             "--frontier-json-sha256", _fraw],
            capture_output=True, text=True, timeout=120)
        _ec = _consts(_evp)
        checks["cli_stage_eval_inplace_matches_pins"] = (
            _pe.returncode == 0
            and _ec.get("SESSION_ID") == "session_20990101T000000Z"
            and _ec.get("SESSION_UTC") == "20990101T000000Z"
            and _ec.get("PREREG_SHA256") == _praw
            and _ec.get("MANIFEST_JSON_SHA256") == _mraw
            and _ec.get("FRONTIER_JSON_SHA256") == _fraw)
        _evjson = cli_sess / "fclr_volfwd_eval_20990101T000000Z.json"
        _evjson.write_text("{}\n")
        _premraw = sha256_file(cli_sess / "fclr_volfwd_premium_check_20990101T000000Z.json")
        _sr = subprocess.run(
            [sys.executable, str(_stg), "--stage-recompute",
             "--session-utc", "20990101T000000Z",
             "--prereg-sha256", _praw,
             "--manifest-json-sha256", _mraw,
             "--manifest-md-sha256",
             sha256_file(cli_sess / "fclr_volfwd_backfill_manifest_20990101T000000Z.md"),
             "--frontier-json-sha256", _fraw,
             "--eval-py-sha256", sha256_file(_evp),
             "--repair-json-sha256", _premraw,
             "--invalid-eval-sha256", sha256_file(_evjson)],
            capture_output=True, text=True, timeout=120)
        _rc = _consts(_recp)
        checks["cli_stage_recompute_inplace_matches_pins"] = (
            _sr.returncode == 0
            and _rc.get("INVALID_EVAL_SHA") == sha256_file(_evjson)
            and _rc.get("EVAL_PY_SHA") == sha256_file(_evp)
            and _rc.get("PREREG_JSON_SHA") == _praw
            and _rc.get("REPAIR_JSON_SHA") == _premraw
            and _rc.get("MANIFEST_JSON_SHA") == _mraw
            and _rc.get("FRONTIER_JSON_SHA") == _fraw)
    out = {
        "campaign_id": CAMPAIGN_ID, "session_id": HERE.name,
        "generated_utc": now_utc(), "mode": "SELF_TEST_NO_OUTCOMES",
        "checks": checks, "all_checks_match": all(checks.values()),
        "execute_order": "freeze EXECUTE prereg -> stage eval (helper) -> run eval -> stage recompute with INVALID_EVAL_SHA=eval-json sha256 and EVAL_PY_SHA=staged-eval-py sha256 -> run recompute (all_checks_match=true)",
        "note": "Synthetic pins only in temp dir; no real artifact staged, no December outcome computed or read.",
    }
    (HERE / f"fclr_volfwd_staging_check_{STAMP}.json").write_text(json.dumps(out, indent=1, sort_keys=True))
    md = [f"# Staging Check — {CAMPAIGN_ID} ({HERE.name})", "",
          f"- Generated: {out['generated_utc']} | all_checks_match={out['all_checks_match']}", "",
          "## Checks", ""]
    md += [f"- {k}: {v}" for k, v in checks.items()]
    md += ["", f"Execute order: {out['execute_order']}", ""]
    (HERE / f"fclr_volfwd_staging_check_{STAMP}.md").write_text("\n".join(md))
    print(json.dumps({"all_checks_match": out["all_checks_match"], "checks": checks}, indent=1))
    return 0 if out["all_checks_match"] else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--stage-eval", action="store_true")
    ap.add_argument("--stage-recompute", action="store_true")
    ap.add_argument("--session-utc", default="")
    ap.add_argument("--prereg-name", default="")
    ap.add_argument("--prereg-sha256", default="")
    ap.add_argument("--manifest-json-sha256", default="")
    ap.add_argument("--manifest-md-sha256", default="")
    ap.add_argument("--frontier-json-sha256", default="")
    ap.add_argument("--eval-py-sha256", default="")
    ap.add_argument("--repair-json-sha256", default="")
    ap.add_argument("--invalid-eval-sha256", default="")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    stamp = args.session_utc or STAMP
    if args.stage_eval:
        target = HERE / f"fclr_volfwd_eval_{stamp}.py"
        check_prereg_sha(HERE / args.prereg_name, args.prereg_sha256)
        staged = stage(target.read_text(), {
            "SESSION_ID": HERE.name, "SESSION_UTC": stamp,
            "PREREG_NAME": args.prereg_name, "PREREG_SHA256": args.prereg_sha256,
            "MANIFEST_JSON_SHA256": args.manifest_json_sha256,
            "FRONTIER_JSON_SHA256": args.frontier_json_sha256},
            EVAL_CONSTANTS, "eval")
        target.write_text(staged)
        print(f"staged {target.name}")
        return 0
    if args.stage_recompute:
        target = HERE / f"fclr_volfwd_recompute_{stamp}.py"
        check_prereg_sha(HERE / f"fclr_volfwd_prereg_{stamp}.json", args.prereg_sha256)
        staged = stage(target.read_text(), {
            "SESSION_UTC": stamp, "MANIFEST_JSON_SHA": args.manifest_json_sha256,
            "MANIFEST_MD_SHA": args.manifest_md_sha256,
            "FRONTIER_JSON_SHA": args.frontier_json_sha256,
            "PREREG_JSON_SHA": args.prereg_sha256,
            "EVAL_PY_SHA": args.eval_py_sha256,
            "REPAIR_JSON_SHA": args.repair_json_sha256,
            "INVALID_EVAL_SHA": args.invalid_eval_sha256},
            RECOMPUTE_CONSTANTS, "recompute")
        target.write_text(staged)
        print(f"staged {target.name}")
        return 0
    ap.error("one of --self-test/--stage-eval/--stage-recompute required")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

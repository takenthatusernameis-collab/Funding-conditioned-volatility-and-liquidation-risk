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
import csv
import hashlib
import json
import os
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
# PREP-advance-18 (section 2C item 8): look-3 staging date gate. Staging the
# frozen look-3 sidecar before its 2027-02-08 EXECUTE gate is refused
# outright (mirrors the driver --preflight EXECUTE_GATE_UTC gate of
# advance-16); look-2 staging is unaffected. FAKE_NOW_ENV is fixture-clock
# injection for the self-test only -- never set it for a real EXECUTE.
LOOK3_PREREG_NAME = "fclr_volfwd_look3_prereg_20261214T080559Z.json"
LOOK3_GATE_UTC = "2027-02-08T00:00:00Z"
FAKE_NOW_ENV = "FCLR_VOLFWD_FAKE_NOW_UTC"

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


def staging_now_utc() -> str:
    return os.environ.get(FAKE_NOW_ENV) or now_utc()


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
        # PREP-advance-14 (section 2C item 5): look-3 staging dress rehearsal
        # on temp copies only. Derive look-3 eval/recompute from this
        # session's look-2 staged scripts with shifted cells (k=3,
        # alpha_3=0.05/(3*4), 2027-01 test block from the frozen look-3
        # sidecar), prove the UNSTAGED look-3 eval fails closed before any
        # panel load, and prove the staging CLI pins the eval in-place
        # against the REAL frozen look-3 sidecar (wrong sha refuses
        # unchanged; correct sha pins exactly). The CLI --stage-recompute
        # path hardcodes fclr_volfwd_prereg_<stamp>.json, so the look-3
        # recompute is pinned here via the same in-process stage() helper
        # the CLI wraps (adapting that hardcoded name is look-3 EXECUTE
        # session work, see handoff section 2B step 12). No outcome read.
        _l3_sidecar = (HERE.parent / "session_20261214T080559Z"
                       / "fclr_volfwd_look3_prereg_20261214T080559Z.json")
        _l3_sha = "e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345"
        _l3_doc = json.loads(_l3_sidecar.read_text())
        _l3_cell = {"panel_start": "2026-11-15",
                    "train": ("2026-11-25", "2026-12-24"),
                    "embargo": ("2026-12-25", "2026-12-31"),
                    "test": ("2027-01-01", "2027-01-31"),
                    "panel_end": "2027-02-07"}
        _old_cells = ('    "2026-12-FWD2": {"panel_start": "2026-10-15", "train": ("2026-10-25", "2026-11-23"),\n'
                      '                "embargo": ("2026-11-24", "2026-11-30"), "test": ("2026-12-01", "2026-12-31"),\n'
                      '                "panel_end": "2027-01-07"},')
        _new_cells = ('    "2027-01-FWD3": {"panel_start": "2026-11-15", "train": ("2026-11-25", "2026-12-24"),\n'
                      '                "embargo": ("2026-12-25", "2026-12-31"), "test": ("2027-01-01", "2027-01-31"),\n'
                      '                "panel_end": "2027-02-07"},')

        def _adapt(src, pairs, label):
            for old, new in pairs:
                assert src.count(old) == 1, f"look3 adapt {label}: anchor not unique: {old[:60]!r}"
                src = src.replace(old, new)
            return src

        _l3_eval_src = _adapt(eval_src, [
            ('EXPERIMENT_ID = "FCLR-VOL-FWD-02-20261212T091813Z"',
             'EXPERIMENT_ID = "FCLR-VOL-FWD-03-20261214T080559Z"'),
            ("SEQUENTIAL_LOOK_K = 2", "SEQUENTIAL_LOOK_K = 3"),
            (_old_cells, _new_cells),
            ("Sequential forward look k=2 (alpha_2=0.05/(2*3)=0.008333; look 1 alpha_1=0.025 consumed by 2026-11 NOT_SUPPORTED): status ceiling FORWARD_LOOK_2_PILOT_COMPLETE",
             "Sequential forward look k=3 (alpha_3=0.05/(3*4)=0.004167; looks 1-2 consumed by 2026-11/2026-12): status ceiling FORWARD_LOOK_3_PILOT_COMPLETE"),
            ("look k=2 alpha=0.008333", "look k=3 alpha=0.004167"),
        ], "eval")
        _l3_rec_src = _adapt(rec_src, [
            ("STAGED FCLR-VOL-FWD-02 independent recompute (forward look 2)",
             "STAGED FCLR-VOL-FWD-03 independent recompute (forward look 3)"),
            ("ALPHA = 0.05 / 6.0  # sequential look k=2: 0.05/(2*3)",
             "ALPHA = 0.05 / 12.0  # sequential look k=3: 0.05/(3*4)"),
            (_old_cells, _new_cells),
        ], "recompute")
        _l3_fake_stamp = "20270208T000000Z"
        _l3_sess = tdp / f"session_{_l3_fake_stamp}"
        _l3_sess.mkdir()
        shutil.copy(Path(__file__).resolve(),
                    _l3_sess / f"fclr_volfwd_staging_check_{_l3_fake_stamp}.py")
        _l3_sidecar_copy = _l3_sess / "fclr_volfwd_look3_prereg_20261214T080559Z.json"
        _l3_sidecar_copy.write_bytes(_l3_sidecar.read_bytes())
        _l3_evp = _l3_sess / f"fclr_volfwd_eval_{_l3_fake_stamp}.py"
        _l3_evp.write_text(_l3_eval_src)
        (_l3_sess / f"fclr_volfwd_recompute_{_l3_fake_stamp}.py").write_text(_l3_rec_src)
        (_l3_sess / f"fclr_volfwd_backfill_manifest_{_l3_fake_stamp}.json").write_text("{}\n")
        (_l3_sess / f"fclr_volfwd_frontier_recompute_{_l3_fake_stamp}.json").write_text("{}\n")
        _l3_mraw = sha256_file(_l3_sess / f"fclr_volfwd_backfill_manifest_{_l3_fake_stamp}.json")
        _l3_fraw = sha256_file(_l3_sess / f"fclr_volfwd_frontier_recompute_{_l3_fake_stamp}.json")
        _l3_stg = _l3_sess / f"fclr_volfwd_staging_check_{_l3_fake_stamp}.py"
        _l3_evc = _consts(_l3_evp)
        _l3_cells = _l3_evc.get("CELLS") or {}
        _l3_unstaged = subprocess.run(
            [sys.executable, str(_l3_evp)], cwd=str(_l3_sess),
            capture_output=True, text=True, timeout=120)
        _l3_main = _l3_eval_src[_l3_eval_src.index("def main()"):]
        _l3_before = _l3_evp.read_bytes()
        _l3_pw = subprocess.run(
            [sys.executable, str(_l3_stg), "--stage-eval",
             "--session-utc", _l3_fake_stamp,
             "--prereg-name", "fclr_volfwd_look3_prereg_20261214T080559Z.json",
             "--prereg-sha256", "1" * 64,
             "--manifest-json-sha256", _l3_mraw,
             "--frontier-json-sha256", _l3_fraw],
            capture_output=True, text=True, timeout=120,
            env={**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC})
        _l3_wrong_refused = _l3_pw.returncode != 0 and _l3_evp.read_bytes() == _l3_before
        _l3_pe = subprocess.run(
            [sys.executable, str(_l3_stg), "--stage-eval",
             "--session-utc", _l3_fake_stamp,
             "--prereg-name", "fclr_volfwd_look3_prereg_20261214T080559Z.json",
             "--prereg-sha256", _l3_sha,
             "--manifest-json-sha256", _l3_mraw,
             "--frontier-json-sha256", _l3_fraw],
            capture_output=True, text=True, timeout=120,
            env={**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC})
        _l3_ec = _consts(_l3_evp)
        _l3_rec_staged = stage(_l3_rec_src, {
            "SESSION_UTC": _l3_fake_stamp, "MANIFEST_JSON_SHA": _l3_mraw,
            "MANIFEST_MD_SHA": dummy, "FRONTIER_JSON_SHA": _l3_fraw,
            "PREREG_JSON_SHA": _l3_sha, "EVAL_PY_SHA": dummy,
            "REPAIR_JSON_SHA": dummy, "INVALID_EVAL_SHA": dummy},
            RECOMPUTE_CONSTANTS, "look3-recompute")
        _l3_rc = _consts(_l3_sess / f"fclr_volfwd_recompute_{_l3_fake_stamp}.py")
        checks["look3_staging_placeholders_fail_closed"] = (
            sha256_file(_l3_sidecar_copy) == _l3_sha
            and _l3_doc.get("campaign_id") == "FCLR-VOL-FWD-03-20261214T080559Z"
            and _l3_doc.get("look_k") == 3
            and abs(float(_l3_doc.get("alpha_k", -1)) - 0.05 / 12.0) < 1e-15
            and _l3_doc.get("forward_cell", {}).get("test") == ["2027-01-01", "2027-01-31"]
            and _l3_doc.get("forward_cell", {}).get("execute_on_or_after") == "2027-02-08"
            and all(f'{c} = "{PLACEHOLDER}"' in _l3_eval_src
                    or f'{c} = "{PLACEHOLDER}.json"' in _l3_eval_src
                    or c in ("SESSION_ID", "SESSION_UTC") for c in EVAL_CONSTANTS)
            and all(f'{c} = "{PLACEHOLDER}"' in _l3_rec_src for c in RECOMPUTE_CONSTANTS)
            and _l3_evc.get("SEQUENTIAL_LOOK_K") == 3
            and _l3_evc.get("EXPERIMENT_ID") == "FCLR-VOL-FWD-03-20261214T080559Z"
            and _l3_cells.get("2027-01-FWD3") is not None
            and {k: (tuple(v) if isinstance(v, list) else v)
                 for k, v in _l3_cells["2027-01-FWD3"].items()} == _l3_cell
            and _l3_unstaged.returncode != 0
            and not list(_l3_sess.glob("fclr_volfwd_eval_*.json"))
            and _l3_main.index("sha256_file(prereg_path)") < _l3_main.index("build_symbol")
            and _l3_wrong_refused
            and _l3_pe.returncode == 0
            and _l3_ec.get("PREREG_SHA256") == _l3_sha
            and _l3_ec.get("PREREG_NAME") == "fclr_volfwd_look3_prereg_20261214T080559Z.json"
            and _l3_ec.get("SESSION_UTC") == _l3_fake_stamp
            and _l3_ec.get("SESSION_ID") == f"session_{_l3_fake_stamp}"
            and _l3_ec.get("MANIFEST_JSON_SHA256") == _l3_mraw
            and _l3_ec.get("FRONTIER_JSON_SHA256") == _l3_fraw
            and PLACEHOLDER not in _l3_evp.read_text().split('"""', 2)[-1]
            and "ALPHA = 0.05 / 12.0" in _l3_rec_src
            and {k: (tuple(v) if isinstance(v, list) else v)
                 for k, v in (_l3_rc.get("CELLS", {}).get("2027-01-FWD3") or {}).items()} == _l3_cell
            and {n.targets[0].id: ast.literal_eval(n.value)
                 for n in ast.walk(ast.parse(_l3_rec_staged))
                 if isinstance(n, ast.Assign) and len(n.targets) == 1
                 and isinstance(n.targets[0], ast.Name)
                 and n.targets[0].id in ("PREREG_JSON_SHA", "SESSION_UTC", "MANIFEST_JSON_SHA")
                  }.get("PREREG_JSON_SHA") == _l3_sha)
        # PREP-advance-18 (section 2C item 8): look-3 date/sidecar boundary
        # rehearsal on the item-5 fake repo. Restore the unstaged look-3
        # eval, then: correct sidecar sha one second BEFORE the
        # 2027-02-08 gate refuses and leaves the eval byte-identical; a
        # WRONG sidecar sha also refuses at/after the gate; the correct
        # sha AT exactly 2027-02-08T00:00:00Z pins exactly. Clock injected
        # per-subprocess via FAKE_NOW_ENV; no real outcome.
        def _l3_stage_eval(sha, now_env):
            return subprocess.run(
                [sys.executable, str(_l3_stg), "--stage-eval",
                 "--session-utc", _l3_fake_stamp,
                 "--prereg-name", LOOK3_PREREG_NAME,
                 "--prereg-sha256", sha,
                 "--manifest-json-sha256", _l3_mraw,
                 "--frontier-json-sha256", _l3_fraw],
                capture_output=True, text=True, timeout=120,
                env={**os.environ, FAKE_NOW_ENV: now_env})
        _l3_evp.write_text(_l3_eval_src)
        _b8_before = _l3_evp.read_bytes()
        _b8_before_gate = _l3_stage_eval(_l3_sha, "2027-02-07T23:59:59Z")
        _b8_refused_before = (
            _b8_before_gate.returncode != 0 and _l3_evp.read_bytes() == _b8_before
            and LOOK3_GATE_UTC in (_b8_before_gate.stdout + _b8_before_gate.stderr))
        _b8_wrong_at = _l3_stage_eval("1" * 64, LOOK3_GATE_UTC)
        _b8_refused_wrong = (
            _b8_wrong_at.returncode != 0 and _l3_evp.read_bytes() == _b8_before)
        _b8_at = _l3_stage_eval(_l3_sha, LOOK3_GATE_UTC)
        _b8_ec = _consts(_l3_evp)
        checks["look3_staging_refuses_before_20270208_boundary"] = (
            _b8_refused_before
            and _b8_refused_wrong
            and _b8_at.returncode == 0
            and _b8_ec.get("PREREG_SHA256") == _l3_sha
            and _b8_ec.get("PREREG_NAME") == LOOK3_PREREG_NAME
            and _b8_ec.get("SESSION_UTC") == _l3_fake_stamp
            and _b8_ec.get("SESSION_ID") == f"session_{_l3_fake_stamp}"
            and sha256_file(_l3_sidecar_copy) == _l3_sha)
        # PREP-advance-28 (section 2C item 9): staging-level look-3 EXECUTE
        # boundary with the complete-frontier and 425-cell-premium gates
        # live. Run the REAL driver --preflight-look3 on a temp fixture that
        # carries a complete frontier (0 incomplete, funding complete) and a
        # clean 425-cell premium check, proving it refuses EXECUTE_READY one
        # second before 2027-02-08T00:00:00Z and returns it exactly at the
        # gate. No outcome read; synthetic fixture only.
        _l3_fix = tdp / "fclr_l3_boundary"
        _l3_fix.mkdir()
        _l3_fix_stamp = "20990101T000000Z"
        _l3_fix_sess = _l3_fix / f"session_{_l3_fix_stamp}"
        _l3_fix_sess.mkdir()
        _l3_fix_drv = _l3_fix_sess / (
            f"fclr_volfwd_execute_driver_{_l3_fix_stamp}.py")
        shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py",
                        _l3_fix_drv)
        _l3_fix_frontier = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": True,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [],
            "daily_panel_complete": True,
            "funding_monthly_complete": True,
            "funding_month_complete": {"2026-12": True},
        }
        _l3_fix_premium = {
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 0,
            "n_cells_checked": 425,
            "all_clear": True,
            "flagged": [],
            "n_missing_cells": 0,
        }
        (_l3_fix_sess /
         f"fclr_volfwd_frontier_recompute_{_l3_fix_stamp}.json").write_text(
            json.dumps(_l3_fix_frontier))
        (_l3_fix_sess /
         f"fclr_volfwd_premium_check_{_l3_fix_stamp}.json").write_text(
            json.dumps(_l3_fix_premium))
        _l3_fix_env_before = {**os.environ, FAKE_NOW_ENV: "2027-02-07T23:59:59Z"}
        _l3_fix_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
        _l3_fix_pf_before = subprocess.run(
            [sys.executable, str(_l3_fix_drv), "--preflight-look3",
             str(_l3_fix_sess)], capture_output=True, text=True, timeout=180,
            env=_l3_fix_env_before)
        _l3_fix_pf_at = subprocess.run(
            [sys.executable, str(_l3_fix_drv), "--preflight-look3",
             str(_l3_fix_sess)], capture_output=True, text=True, timeout=180,
            env=_l3_fix_env_at)
        _l3_fix_doc_before = (json.loads(_l3_fix_pf_before.stdout)
                             if _l3_fix_pf_before.stdout else {})
        _l3_fix_doc_at = (json.loads(_l3_fix_pf_at.stdout)
                         if _l3_fix_pf_at.stdout else {})
        checks["look3_execute_staging_boundary_all_checks_match"] = (
            _l3_fix_pf_before.returncode != 0
            and '"EXECUTE_READY": false' in _l3_fix_pf_before.stdout
            and _l3_fix_doc_before.get("date_gate_passed") is False
            and _l3_fix_pf_at.returncode == 0
            and '"EXECUTE_READY": true' in _l3_fix_pf_at.stdout
            and _l3_fix_doc_at.get("date_gate_passed") is True
            and _l3_fix_doc_at.get("execute_gate_utc") == LOOK3_GATE_UTC
            and _l3_fix_doc_at.get("frontier_complete") is True
            and _l3_fix_doc_at.get("premium_complete_clear") is True
            and _l3_fix_doc_at.get("daily_panel_complete") is True
            and _l3_fix_doc_at.get("funding_monthly_complete") is True
            and _l3_fix_doc_at.get("premium_repair_plan_n") == 0)
        # PREP-advance-29 (section 2C item 10): look-3 EXECUTE full-pipeline
        # staging rehearsal end-to-end: derive look-3 eval/recompute (k=3,
        # alpha_3=0.05/12, 2027-01-FWD3 cell), build EXECUTE prereg from the
        # frozen look-3 sidecar, synthesize a complete look-3 panel, stage+run
        # the eval, re-stage+run the recompute with post-eval pins, require
        # all_checks_match=true with the verdict reproduced and bound to the
        # look-3 prereg and frozen sidecar; plus the --preflight-look3 date
        # gate refuses one second before 2027-02-08T00:00:00Z and passes at
        # exactly the gate. Synthetic fixture only; no real 2027-01 outcome.
        try:
            _l3_pipe_name = "look3_execute_staging_pipeline_e2e_all_checks_match"
            _l3_pipe_ok = False
            _l3_pipe_sess = tdp / "session_20990105T000000Z"
            _l3_pipe_sess.mkdir(parents=True)
            _L3_PIPE_STAMP = "20990105T000000Z"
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

            def _pipe_adapt(src, pairs, label):
                for old, new in pairs:
                    if src.count(old) != 1:
                        raise AssertionError(
                            f"look3 pipeline adapt {label}: anchor not unique: {old[:60]!r}")
                    src = src.replace(old, new)
                return src

            _l3_eval_src = _pipe_adapt(eval_src, [
                ('EXPERIMENT_ID = "FCLR-VOL-FWD-02-20261212T091813Z"',
                 'EXPERIMENT_ID = "FCLR-VOL-FWD-03-20261214T080559Z"'),
                ("SEQUENTIAL_LOOK_K = 2", "SEQUENTIAL_LOOK_K = 3"),
                (_old_cells, _new_cells),
                ("Sequential forward look k=2 (alpha_2=0.05/(2*3)=0.008333; look 1 alpha_1=0.025 consumed by 2026-11 NOT_SUPPORTED): status ceiling FORWARD_LOOK_2_PILOT_COMPLETE",
                 "Sequential forward look k=3 (alpha_3=0.05/(3*4)=0.004167; looks 1-2 consumed by 2026-11/2026-12): status ceiling FORWARD_LOOK_3_PILOT_COMPLETE"),
                ("look k=2 alpha=0.008333", "look k=3 alpha=0.004167"),
            ], "look3 eval")
            _l3_rec_src = _pipe_adapt(rec_src, [
                ("STAGED FCLR-VOL-FWD-02 independent recompute (forward look 2)",
                 "STAGED FCLR-VOL-FWD-03 independent recompute (forward look 3)"),
                ("ALPHA = 0.05 / 6.0  # sequential look k=2: 0.05/(2*3)",
                 "ALPHA = 0.05 / 12.0  # sequential look k=3: 0.05/(3*4)"),
                (_old_cells, _new_cells),
            ], "look3 recompute")
            _l3_evp = _l3_pipe_sess / f"fclr_volfwd_eval_{_L3_PIPE_STAMP}.py"
            _l3_recp = _l3_pipe_sess / f"fclr_volfwd_recompute_{_L3_PIPE_STAMP}.py"
            _l3_evp.write_text(_l3_eval_src)
            _l3_recp.write_text(_l3_rec_src)
            import math as _math
            import random as _random
            _cache_pipe = tdp / "research_state" / "data_cache"
            _cache_pipe.mkdir(parents=True)
            _syms_pipe = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]
            _l3_start = date(2026, 11, 15)
            _l3_days = [_l3_start + timedelta(days=_i) for _i in range(85)]
            for _si, _sym in enumerate(_syms_pipe):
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
                        _dir = (_cache_pipe / f"{_sym}_{_ds[:4]}_{_ds[5:7]}"
                                / f"{_prefix}-{_ds}")
                        _dir.mkdir(parents=True, exist_ok=True)
                        _ts0 = datetime(_d.year, _d.month, _d.day,
                                        tzinfo=timezone.utc)
                        with (_dir / f"{_sym}-1h-{_ds}.csv").open("w", newline="") as _fh:
                            _w = csv.writer(_fh)
                            _w.writerow(["open_time", "close"])
                            for (_h, _v) in _rows:
                                _ot = int((_ts0 + timedelta(hours=_h)).timestamp() * 1000)
                                _w.writerow([_ot, f"{_v:.10f}"])
            _fm = date(2026, 6, 1)
            while _fm <= date(2027, 1, 1):
                _ym = f"{_fm.year:04d}-{_fm.month:02d}"
                _next = date(_fm.year + (_fm.month == 12),
                             1 if _fm.month == 12 else _fm.month + 1, 1)
                _ndays = (_next - _fm).days
                for _si, _sym in enumerate(_syms_pipe):
                    _dir = _cache_pipe / f"{_sym}_{_ym[:4]}_{_ym[5:7]}"
                    _dir.mkdir(parents=True, exist_ok=True)
                    with (_dir / f"{_sym}-fundingRate-{_ym}.csv").open("w", newline="") as _fh:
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
                _fm = date(_fm.year + (_fm.month == 12),
                           1 if _fm.month == 12 else _fm.month + 1, 1)
            _l3_man_j = _l3_pipe_sess / f"fclr_volfwd_backfill_manifest_{_L3_PIPE_STAMP}.json"
            _l3_man_m = _l3_pipe_sess / f"fclr_volfwd_backfill_manifest_{_L3_PIPE_STAMP}.md"
            _l3_fro_j = _l3_pipe_sess / f"fclr_volfwd_frontier_recompute_{_L3_PIPE_STAMP}.json"
            _l3_prem_j = _l3_pipe_sess / f"fclr_volfwd_premium_check_{_L3_PIPE_STAMP}.json"
            _l3_man_j.write_text(json.dumps({
                "session_id": "session_20990105T000000Z",
                "campaign_id": CAMPAIGN_ID,
                "mode": "synthetic complete look-3 rehearsal fixture",
                "expected_files": 1310, "downloaded_verified": 0,
                "skipped_present_verified": 1310, "failed_or_unverified": 0,
                "all_verified": True}) + "\n")
            _l3_man_m.write_text("synthetic rehearsal manifest\n")
            _l3_fro_j.write_text(json.dumps({
                "campaign_id": CAMPAIGN_ID, "session_id": "session_20990105T000000Z",
                "panel_and_funding_complete": True, "n_incomplete_symbol_days": 0,
                "funding_missing": [], "daily_panel_complete": True,
                "funding_monthly_complete": True,
                "funding_month_complete": {"2026-12": True}}) + "\n")
            _l3_prem_j.write_text(json.dumps({
                "campaign_id": CAMPAIGN_ID, "session_id": "session_20990105T000000Z",
                "n_flagged": 0, "n_cells_checked": 425, "all_clear": True,
                "flagged": [], "n_missing_cells": 0,
                "max_median_abs_close": 0.0006}) + "\n")
            _l3_prereg = json.loads(json.dumps(_l3_sidecar))
            _l3_prereg["phase"] = "EXECUTE"
            _l3_prereg["session_id"] = "session_20990105T000000Z"
            _l3_prereg["frozen_utc"] = now_utc()
            _l3_prereg["status"] = "FROZEN_PRE_OUTCOMES"
            _l3_prereg["frozen_before_outcomes"] = True
            _l3_prereg["outcome_data_inspected_before_freeze"] = False
            _l3_prereg["campaign_id"] = "FCLR-VOL-FWD-03-20261214T080559Z"
            _l3_prereg["experiment_id"] = "FCLR-VOL-FWD-03-20261214T080559Z"
            _l3_prereg["look_k"] = 3
            _l3_prereg["alpha_k"] = 0.05 / 12
            _l3_prereg["forward_cell"] = {
                "panel_start": "2026-11-15", "panel_end": "2027-02-07",
                "train": ["2026-11-25", "2026-12-24"],
                "embargo": ["2026-12-25", "2026-12-31"],
                "test": ["2027-01-01", "2027-01-31"],
                "maturity_end": "2027-02-07",
                "execute_on_or_after": "2027-02-08",
            }
            _l3_prereg["bindings"] = {
                "backfill_manifest_json_sha256": sha256_file(_l3_man_j),
                "frontier_recompute_json_sha256": sha256_file(_l3_fro_j),
                "premium_check_json_sha256": sha256_file(_l3_prem_j),
                "template_prereg_sha256": sha256_file(_l3_sidecar_path),
                "template_session_id": "session_20261214T080559Z",
                "template_campaign_id": "FCLR-VOL-FWD-03-20261214T080559Z",
            }
            _l3_prereg_path = _l3_pipe_sess / f"fclr_volfwd_prereg_{_L3_PIPE_STAMP}.json"
            _l3_prereg_path.write_text(json.dumps(_l3_prereg, indent=1, sort_keys=True) + "\n")
            _l3_prereg_sha = sha256_file(_l3_prereg_path)
            _l3_man_j_sha = sha256_file(_l3_man_j)
            _l3_fro_j_sha = sha256_file(_l3_fro_j)
            _l3_stg = _l3_pipe_sess / f"fclr_volfwd_staging_check_{_L3_PIPE_STAMP}.py"
            shutil.copy(Path(__file__).resolve(), _l3_stg)
            _l3_se = subprocess.run(
                [sys.executable, str(_l3_stg), "--stage-eval",
                 "--session-utc", _L3_PIPE_STAMP,
                 "--prereg-name", _l3_prereg_path.name,
                 "--prereg-sha256", _l3_prereg_sha,
                 "--manifest-json-sha256", _l3_man_j_sha,
                 "--frontier-json-sha256", _l3_fro_j_sha],
                capture_output=True, text=True, timeout=120)
            _l3_eval_json = _l3_pipe_sess / f"fclr_volfwd_eval_{_L3_PIPE_STAMP}.json"
            _l3_er = subprocess.run([sys.executable, str(_l3_evp)],
                                    capture_output=True, text=True,
                                    timeout=600, cwd=str(_l3_pipe_sess))
            _l3_edoc = (json.loads(_l3_eval_json.read_text())
                        if _l3_eval_json.is_file() else {})
            _l3_inv_sha = sha256_file(_l3_eval_json)
            _l3_eval_py_sha = sha256_file(_l3_evp)
            _l3_sr = subprocess.run(
                [sys.executable, str(_l3_stg), "--stage-recompute",
                 "--session-utc", _L3_PIPE_STAMP,
                 "--prereg-sha256", _l3_prereg_sha,
                 "--manifest-json-sha256", _l3_man_j_sha,
                 "--manifest-md-sha256", sha256_file(_l3_man_m),
                 "--frontier-json-sha256", _l3_fro_j_sha,
                 "--eval-py-sha256", _l3_eval_py_sha,
                 "--repair-json-sha256", sha256_file(_l3_prem_j),
                 "--invalid-eval-sha256", _l3_inv_sha],
                capture_output=True, text=True, timeout=120)
            _l3_rec_json = _l3_pipe_sess / f"fclr_volfwd_recompute_{_L3_PIPE_STAMP}.json"
            _l3_rr = subprocess.run([sys.executable, str(_l3_recp)],
                                    capture_output=True, text=True,
                                    timeout=600, cwd=str(_l3_pipe_sess))
            _l3_rdoc = (json.loads(_l3_rec_json.read_text())
                        if _l3_rec_json.is_file() else {})
            _l3_pipe_ok = (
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
                and _l3_prereg.get("forward_cell")["test"] == ["2027-01-01", "2027-01-31"]
                and _l3_prereg.get("forward_cell")["execute_on_or_after"] == "2027-02-08"
                and _l3_prereg.get("frozen_before_outcomes") is True
                and _l3_prereg.get("outcome_data_inspected_before_freeze") is False)
            # date gate boundary on the same pipeline fixture
            _l3_fix_drv = _l3_pipe_sess / (
                f"fclr_volfwd_execute_driver_{_L3_PIPE_STAMP}.py")
            shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py",
                            _l3_fix_drv)
            _l3_pf_env_before = {**os.environ, FAKE_NOW_ENV: "2027-02-07T23:59:59Z"}
            _l3_pf_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
            _l3_pf_before = subprocess.run(
                [sys.executable, str(_l3_fix_drv), "--preflight-look3",
                 str(_l3_pipe_sess)], capture_output=True, text=True, timeout=180,
                env=_l3_pf_env_before)
            _l3_pf_at = subprocess.run(
                [sys.executable, str(_l3_fix_drv), "--preflight-look3",
                 str(_l3_pipe_sess)], capture_output=True, text=True, timeout=180,
                env=_l3_pf_env_at)
            _l3_pf_doc_before = (json.loads(_l3_pf_before.stdout)
                                 if _l3_pf_before.stdout else {})
            _l3_pf_doc_at = (json.loads(_l3_pf_at.stdout)
                             if _l3_pf_at.stdout else {})
            _l3_pipe_ok = _l3_pipe_ok and (
                _l3_pf_before.returncode != 0
                and '"EXECUTE_READY": false' in _l3_pf_before.stdout
                and _l3_pf_doc_before.get("date_gate_passed") is False
                and _l3_pf_at.returncode == 0
                and '"EXECUTE_READY": true' in _l3_pf_at.stdout
                and _l3_pf_doc_at.get("date_gate_passed") is True
                and _l3_pf_doc_at.get("execute_gate_utc") == LOOK3_GATE_UTC
                and _l3_pf_doc_at.get("frontier_complete") is True
                and _l3_pf_doc_at.get("premium_complete_clear") is True)
        except Exception:
            _l3_pipe_ok = False
        checks[_l3_pipe_name] = _l3_pipe_ok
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
        if args.prereg_name == LOOK3_PREREG_NAME:
            _now = staging_now_utc()
            if _now < LOOK3_GATE_UTC:
                raise SystemExit(
                    f"FAIL: look-3 staging refuses before EXECUTE gate {LOOK3_GATE_UTC} "
                    f"(now {_now}); frozen look-3 sidecar may only be staged at/after the gate")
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

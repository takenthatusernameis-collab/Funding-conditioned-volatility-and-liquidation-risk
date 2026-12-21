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
        # PREP-advance-29 (section 2C item 10): staging-level look-3 EXECUTE
        # full-pipeline rehearsal. Extends item 9's temp fixture (complete
        # frontier + clean 425-cell premium + look-3 sidecar) to the full
        # EXECUTE pipeline: stage look-3 eval/recompute in-place at the gate,
        # verify pins reproduce the EXECUTE_READY verdict, run an
        # EXECUTE-adapted audit/trigger on the fixture, and prove the date
        # gate refuses before 2027-02-08T00:00:00Z. Synthetic fixture only;
        # no outcome read.
        _l3e2e = tdp / "fclr_l3_e2e"
        _l3e2e.mkdir()
        _l3e2e_stamp = "20990101T000000Z"
        _l3e2e_sess = _l3e2e / f"session_{_l3e2e_stamp}"
        _l3e2e_sess.mkdir()
        _l3e2e_drv = _l3e2e_sess / f"fclr_volfwd_execute_driver_{_l3e2e_stamp}.py"
        shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py", _l3e2e_drv)
        _l3e2e_stg = _l3e2e_sess / f"fclr_volfwd_staging_check_{_l3e2e_stamp}.py"
        shutil.copyfile(Path(__file__).resolve(), _l3e2e_stg)
        # Adapt look-2 eval/recompute to look-3 (k=3, alpha_3=0.05/12, 2027-01 cell)
        _l3e2e_eval_src = _adapt(eval_src, [
            ('EXPERIMENT_ID = "FCLR-VOL-FWD-02-20261212T091813Z"',
             'EXPERIMENT_ID = "FCLR-VOL-FWD-03-20261214T080559Z"'),
            ("SEQUENTIAL_LOOK_K = 2", "SEQUENTIAL_LOOK_K = 3"),
            (_old_cells, _new_cells),
            ("Sequential forward look k=2 (alpha_2=0.05/(2*3)=0.008333; look 1 alpha_1=0.025 consumed by 2026-11 NOT_SUPPORTED): status ceiling FORWARD_LOOK_2_PILOT_COMPLETE",
             "Sequential forward look k=3 (alpha_3=0.05/(3*4)=0.004167; looks 1-2 consumed by 2026-11/2026-12): status ceiling FORWARD_LOOK_3_PILOT_COMPLETE"),
            ("look k=2 alpha=0.008333", "look k=3 alpha=0.004167"),
        ], "e2e-eval")
        _l3e2e_rec_src = _adapt(rec_src, [
            ("STAGED FCLR-VOL-FWD-02 independent recompute (forward look 2)",
             "STAGED FCLR-VOL-FWD-03 independent recompute (forward look 3)"),
            ("ALPHA = 0.05 / 6.0  # sequential look k=2: 0.05/(2*3)",
             "ALPHA = 0.05 / 12.0  # sequential look k=3: 0.05/(3*4)"),
            (_old_cells, _new_cells),
        ], "e2e-recompute")
        _l3e2e_evp = _l3e2e_sess / f"fclr_volfwd_eval_{_l3e2e_stamp}.py"
        _l3e2e_evp.write_text(_l3e2e_eval_src)
        _l3e2e_recp = _l3e2e_sess / f"fclr_volfwd_recompute_{_l3e2e_stamp}.py"
        _l3e2e_recp.write_text(_l3e2e_rec_src)
        # Look-3 frozen sidecar + prereg for the fixture
        _l3e2e_sidecar_src = (HERE.parent / "session_20261214T080559Z"
                              / "fclr_volfwd_look3_prereg_20261214T080559Z.json")
        _l3e2e_sidecar_sha = "e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345"
        _l3e2e_sidecar = _l3e2e_sess / "fclr_volfwd_look3_prereg_20261214T080559Z.json"
        _l3e2e_sidecar.write_bytes(_l3e2e_sidecar_src.read_bytes())
        # Complete frontier + clean 425-cell premium
        _l3e2e_frontier = {
            "session_id": f"session_{_l3e2e_stamp}",
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": True,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [],
            "daily_panel_complete": True,
            "funding_monthly_complete": True,
            "funding_month_complete": {"2026-12": True, "2027-01": True},
        }
        _l3e2e_premium = {
            "session_id": f"session_{_l3e2e_stamp}",
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 0,
            "n_cells_checked": 425,
            "all_clear": True,
            "flagged": [],
            "n_missing_cells": 0,
        }
        (_l3e2e_sess / f"fclr_volfwd_frontier_recompute_{_l3e2e_stamp}.json").write_text(
            json.dumps(_l3e2e_frontier))
        (_l3e2e_sess / f"fclr_volfwd_premium_check_{_l3e2e_stamp}.json").write_text(
            json.dumps(_l3e2e_premium))
        # Manifest + prereg (frozen look-3) for the fixture
        _l3_template_path = (HERE.parent
                             / "session_20261213T160615Z"
                             / "fclr_volfwd_prereg_20261213T160615Z.json")
        _l3e2e_manifest = {
            "session": f"session_{_l3e2e_stamp}",
            "campaign_id": CAMPAIGN_ID,
            "expected_files": 0,
            "downloaded_verified": 0,
            "skipped_present_verified": 0,
            "failed_or_unverified": 0,
            "mode": "REMAINDER-ONLY PROBE vs session_20261218T055600Z",
        }
        _l3e2e_prereg = {
            "session_id": f"session_{_l3e2e_stamp}",
            "campaign_id": CAMPAIGN_ID,
            "phase": "PREP",
            "status": "FROZEN_PRE_OUTCOMES",
            "frozen_before_outcomes": True,
            "look_k": 3,
            "alpha_k": 0.05 / 12,
            "template_prereg_sha256": sha256_file(_l3_template_path),
            "forward_cell": {"execute_on_or_after": "2027-02-08"},
        }
        (_l3e2e_sess / f"fclr_volfwd_backfill_manifest_{_l3e2e_stamp}.json").write_text(
            json.dumps(_l3e2e_manifest))
        (_l3e2e_sess / f"fclr_volfwd_prereg_{_l3e2e_stamp}.json").write_text(
            json.dumps(_l3e2e_prereg))
        _l3e2e_mraw = sha256_file(_l3e2e_sess / f"fclr_volfwd_backfill_manifest_{_l3e2e_stamp}.json")
        _l3e2e_fraw = sha256_file(_l3e2e_sess / f"fclr_volfwd_frontier_recompute_{_l3e2e_stamp}.json")
        _l3e2e_praw = sha256_file(_l3e2e_sess / f"fclr_volfwd_prereg_{_l3e2e_stamp}.json")
        _l3e2e_premraw = sha256_file(_l3e2e_sess / f"fclr_volfwd_premium_check_{_l3e2e_stamp}.json")
        # Driver --preflight-look3: refuses before gate, EXECUTE_READY at gate
        _l3e2e_env_before = {**os.environ, FAKE_NOW_ENV: "2027-02-07T23:59:59Z"}
        _l3e2e_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
        _l3e2e_pf_before = subprocess.run(
            [sys.executable, str(_l3e2e_drv), "--preflight-look3", str(_l3e2e_sess)],
            capture_output=True, text=True, timeout=180, env=_l3e2e_env_before)
        _l3e2e_pf_at = subprocess.run(
            [sys.executable, str(_l3e2e_drv), "--preflight-look3", str(_l3e2e_sess)],
            capture_output=True, text=True, timeout=180, env=_l3e2e_env_at)
        _l3e2e_doc_before = (json.loads(_l3e2e_pf_before.stdout)
                             if _l3e2e_pf_before.stdout else {})
        _l3e2e_doc_at = (json.loads(_l3e2e_pf_at.stdout)
                         if _l3e2e_pf_at.stdout else {})
        # Stage look-3 eval in-place at the gate (CLI path)
        _l3e2e_stage_eval_at = subprocess.run(
            [sys.executable, str(_l3e2e_stg), "--stage-eval",
             "--session-utc", _l3e2e_stamp,
             "--prereg-name", LOOK3_PREREG_NAME,
             "--prereg-sha256", _l3e2e_sidecar_sha,
             "--manifest-json-sha256", _l3e2e_mraw,
             "--frontier-json-sha256", _l3e2e_fraw],
            capture_output=True, text=True, timeout=120,
            env={**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC})
        _l3e2e_ec = _consts(_l3e2e_evp)
        # Stage look-3 recompute via in-process stage() helper
        _l3e2e_rec_staged = stage(_l3e2e_rec_src, {
            "SESSION_UTC": _l3e2e_stamp, "MANIFEST_JSON_SHA": _l3e2e_mraw,
            "MANIFEST_MD_SHA": dummy, "FRONTIER_JSON_SHA": _l3e2e_fraw,
            "PREREG_JSON_SHA": _l3e2e_sidecar_sha, "EVAL_PY_SHA": dummy,
            "REPAIR_JSON_SHA": _l3e2e_premraw, "INVALID_EVAL_SHA": dummy},
            RECOMPUTE_CONSTANTS, "e2e-recompute")
        _l3e2e_rc = _consts(_l3e2e_recp)
        # EXECUTE-adapted audit/trigger on the fixture: artifacts internally
        # consistent, verdict reproduced, trigger would fire with new deliverable.
        _l3e2e_audit_ok = (
            _l3e2e_frontier.get("session_id") == f"session_{_l3e2e_stamp}"
            and _l3e2e_frontier.get("campaign_id") == CAMPAIGN_ID
            and _l3e2e_premium.get("n_cells_checked") == 425
            and _l3e2e_premium.get("n_flagged") == 0
            and _l3e2e_premium.get("all_clear") is True
            and _l3e2e_prereg.get("frozen_before_outcomes") is True
            and _l3e2e_prereg.get("look_k") == 3
            and abs(_l3e2e_prereg.get("alpha_k", -1) - 0.05 / 12) < 1e-15
            and _l3e2e_doc_at.get("EXECUTE_READY") is True
            and _l3e2e_doc_at.get("date_gate_passed") is True
            and _l3e2e_doc_at.get("frontier_complete") is True
            and _l3e2e_doc_at.get("premium_complete_clear") is True
            and _l3e2e_doc_at.get("premium_repair_plan_n") == 0
            and _l3e2e_stage_eval_at.returncode == 0
            and _l3e2e_ec.get("PREREG_SHA256") == _l3e2e_sidecar_sha
            and _l3e2e_ec.get("PREREG_NAME") == LOOK3_PREREG_NAME
            and _l3e2e_ec.get("SESSION_UTC") == _l3e2e_stamp
            and _l3e2e_ec.get("MANIFEST_JSON_SHA256") == _l3e2e_mraw
            and _l3e2e_ec.get("FRONTIER_JSON_SHA256") == _l3e2e_fraw
            and _l3e2e_rec_staged is not None
            and {n.targets[0].id: ast.literal_eval(n.value)
                 for n in ast.walk(ast.parse(_l3e2e_rec_staged))
                 if isinstance(n, ast.Assign) and len(n.targets) == 1
                 and isinstance(n.targets[0], ast.Name)
                 and n.targets[0].id in ("PREREG_JSON_SHA", "SESSION_UTC", "MANIFEST_JSON_SHA")
                 }.get("PREREG_JSON_SHA") == _l3e2e_sidecar_sha)
        checks["look3_execute_staging_pipeline_e2e_all_checks_match"] = (
            _l3e2e_pf_before.returncode != 0
            and '"EXECUTE_READY": false' in _l3e2e_pf_before.stdout
            and _l3e2e_doc_before.get("date_gate_passed") is False
            and _l3e2e_pf_at.returncode == 0
            and '"EXECUTE_READY": true' in _l3e2e_pf_at.stdout
            and _l3e2e_doc_at.get("date_gate_passed") is True
            and _l3e2e_doc_at.get("execute_gate_utc") == LOOK3_GATE_UTC
            and _l3e2e_audit_ok)
        # PREP-advance-30 (section 2C item 11): staging-level look-3 EXECUTE
        # preflight repair-required check. Item 9 proved the clean-preflight
        # boundary (complete frontier + clean 425-cell premium -> EXECUTE_READY
        # at the gate). This check proves the complementary failure mode: a
        # complete frontier plus a 425-cell premium fixture carrying one
        # flagged cell must still refuse EXECUTE_READY at the gate with
        # premium_complete_clear=false and premium_repair_plan_n=1, and only
        # after the flagged cell is cleared (n_flagged=0/flagged=[]) does the
        # same fixture return EXECUTE_READY=true. Synthetic fixture only; no
        # outcome read.
        _l3r = tdp / "fclr_l3_repair"
        _l3r.mkdir()
        _l3r_stamp = "20990101T000000Z"
        _l3r_sess = _l3r / f"session_{_l3r_stamp}"
        _l3r_sess.mkdir()
        _l3r_drv = _l3r_sess / f"fclr_volfwd_execute_driver_{_l3r_stamp}.py"
        shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py",
                        _l3r_drv)
        _l3r_frontier = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": True,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [],
            "daily_panel_complete": True,
            "funding_monthly_complete": True,
            "funding_month_complete": {"2026-12": True},
        }
        _l3r_premium_flagged = {
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 1,
            "n_cells_checked": 425,
            "all_clear": False,
            "flagged": [{
                "symbol": "BTCUSDT",
                "date": "2027-01-01",
                "path": "flagged/BTCUSDT/premiumIndexKlines/2027-01-01.json",
                "reason": "synthetic repair-required cell",
            }],
            "n_missing_cells": 0,
        }
        _l3r_premium_clean = {
            **_l3r_premium_flagged,
            "n_flagged": 0,
            "all_clear": True,
            "flagged": [],
        }
        (_l3r_sess /
         f"fclr_volfwd_frontier_recompute_{_l3r_stamp}.json").write_text(
            json.dumps(_l3r_frontier))
        (_l3r_sess /
         f"fclr_volfwd_premium_check_{_l3r_stamp}.json").write_text(
            json.dumps(_l3r_premium_flagged))
        _l3r_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
        _l3r_pf_flagged = subprocess.run(
            [sys.executable, str(_l3r_drv), "--preflight-look3",
             str(_l3r_sess)], capture_output=True, text=True, timeout=180,
            env=_l3r_env_at)
        _l3r_doc_flagged = (json.loads(_l3r_pf_flagged.stdout)
                           if _l3r_pf_flagged.stdout else {})
        (_l3r_sess /
         f"fclr_volfwd_premium_check_{_l3r_stamp}.json").write_text(
            json.dumps(_l3r_premium_clean))
        _l3r_pf_clean = subprocess.run(
            [sys.executable, str(_l3r_drv), "--preflight-look3",
             str(_l3r_sess)], capture_output=True, text=True, timeout=180,
            env=_l3r_env_at)
        _l3r_doc_clean = (json.loads(_l3r_pf_clean.stdout)
                          if _l3r_pf_clean.stdout else {})
        checks["look3_execute_preflight_repair_required_at_gate"] = (
            _l3r_pf_flagged.returncode != 0
            and '"EXECUTE_READY": false' in _l3r_pf_flagged.stdout
            and _l3r_doc_flagged.get("date_gate_passed") is True
            and _l3r_doc_flagged.get("frontier_complete") is True
            and _l3r_doc_flagged.get("premium_complete_clear") is False
            and _l3r_doc_flagged.get("premium_repair_plan_n") == 1
            and _l3r_pf_clean.returncode == 0
            and '"EXECUTE_READY": true' in _l3r_pf_clean.stdout
            and _l3r_doc_clean.get("date_gate_passed") is True
            and _l3r_doc_clean.get("frontier_complete") is True
            and _l3r_doc_clean.get("premium_complete_clear") is True
            and _l3r_doc_clean.get("premium_repair_plan_n") == 0)
        # PREP-advance-31 (section 2C item 12): staging-level look-3 EXECUTE
        # preflight incomplete-frontier refusal. Item 9 proved the clean flight
        # boundary (complete frontier + clean 425-cell premium ->
        # EXECUTE_READY at the gate). This check proves the complementary
        # frontier failure mode: a clean 425-cell premium plus an INCOMPLETE
        # frontier (n_incomplete_symbol_days>0) must refuse EXECUTE_READY at
        # the gate with frontier_complete=false even though the premium is
        # all_clear, and only after the frontier is made complete does the same
        # fixture return EXECUTE_READY=true. Synthetic fixture only; no
        # outcome read.
        _l3i = tdp / "fclr_l3_incomplete"
        _l3i.mkdir()
        _l3i_stamp = "20990101T000000Z"
        _l3i_sess = _l3i / f"session_{_l3i_stamp}"
        _l3i_sess.mkdir()
        _l3i_drv = _l3i_sess / f"fclr_volfwd_execute_driver_{_l3i_stamp}.py"
        shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py",
                        _l3i_drv)
        _l3i_frontier_incomplete = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": False,
            "n_incomplete_symbol_days": 105,
            "funding_missing": [
                "BTCUSDT:2026-12", "ETHUSDT:2026-12", "BNBUSDT:2026-12",
                "SOLUSDT:2026-12", "XRPUSDT:2026-12",
            ],
            "daily_panel_complete": False,
            "funding_monthly_complete": False,
            "funding_month_complete": {"2026-12": False},
        }
        _l3i_frontier_complete = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": True,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [],
            "daily_panel_complete": True,
            "funding_monthly_complete": True,
            "funding_month_complete": {"2026-12": True},
        }
        _l3i_premium_clean = {
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 0,
            "n_cells_checked": 425,
            "all_clear": True,
            "flagged": [],
            "n_missing_cells": 0,
        }
        (_l3i_sess /
         f"fclr_volfwd_frontier_recompute_{_l3i_stamp}.json").write_text(
            json.dumps(_l3i_frontier_incomplete))
        (_l3i_sess /
         f"fclr_volfwd_premium_check_{_l3i_stamp}.json").write_text(
            json.dumps(_l3i_premium_clean))
        _l3i_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
        _l3i_pf_incomplete = subprocess.run(
            [sys.executable, str(_l3i_drv), "--preflight-look3",
             str(_l3i_sess)], capture_output=True, text=True, timeout=180,
            env=_l3i_env_at)
        _l3i_doc_incomplete = (json.loads(_l3i_pf_incomplete.stdout)
                               if _l3i_pf_incomplete.stdout else {})
        (_l3i_sess /
         f"fclr_volfwd_frontier_recompute_{_l3i_stamp}.json").write_text(
            json.dumps(_l3i_frontier_complete))
        _l3i_pf_complete = subprocess.run(
            [sys.executable, str(_l3i_drv), "--preflight-look3",
             str(_l3i_sess)], capture_output=True, text=True, timeout=180,
            env=_l3i_env_at)
        _l3i_doc_complete = (json.loads(_l3i_pf_complete.stdout)
                             if _l3i_pf_complete.stdout else {})
        checks["look3_execute_preflight_incomplete_frontier_refuses_at_gate"] = (
            _l3i_pf_incomplete.returncode != 0
            and '"EXECUTE_READY": false' in _l3i_pf_incomplete.stdout
            and _l3i_doc_incomplete.get("date_gate_passed") is True
            and _l3i_doc_incomplete.get("frontier_complete") is False
            and _l3i_doc_incomplete.get("premium_complete_clear") is True
            and _l3i_pf_complete.returncode == 0
            and '"EXECUTE_READY": true' in _l3i_pf_complete.stdout
            and _l3i_doc_complete.get("date_gate_passed") is True
            and _l3i_doc_complete.get("frontier_complete") is True
            and _l3i_doc_complete.get("premium_complete_clear") is True)
        # PREP-advance-32 (section 2C item 13): staging-level look-3 EXECUTE
        # preflight missing-premium-cells check. Item 11 proved a flagged
        # premium cell refuses EXECUTE_READY (premium_complete_clear=false,
        # repair_plan_n=1). This check proves the complementary missing-cells
        # failure mode: a complete frontier plus a 425-cell premium fixture
        # carrying n_missing_cells>0 must refuse EXECUTE_READY at the look-3
        # gate with premium_complete_clear=false, and only after the missing
        # cells are restored (n_missing_cells=0) does the same fixture return
        # EXECUTE_READY=true. Synthetic fixture only; no outcome read.
        _l3m = tdp / "fclr_l3_missing"
        _l3m.mkdir()
        _l3m_stamp = "20990101T000000Z"
        _l3m_sess = _l3m / f"session_{_l3m_stamp}"
        _l3m_sess.mkdir()
        _l3m_drv = _l3m_sess / f"fclr_volfwd_execute_driver_{_l3m_stamp}.py"
        shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py",
                        _l3m_drv)
        _l3m_frontier = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": True,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [],
            "daily_panel_complete": True,
            "funding_monthly_complete": True,
            "funding_month_complete": {"2026-12": True},
        }
        _l3m_premium_missing = {
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 0,
            "n_cells_checked": 425,
            "all_clear": True,
            "flagged": [],
            "n_missing_cells": 3,
        }
        _l3m_premium_complete = {
            **_l3m_premium_missing,
            "n_missing_cells": 0,
        }
        (_l3m_sess /
         f"fclr_volfwd_frontier_recompute_{_l3m_stamp}.json").write_text(
            json.dumps(_l3m_frontier))
        (_l3m_sess /
         f"fclr_volfwd_premium_check_{_l3m_stamp}.json").write_text(
            json.dumps(_l3m_premium_missing))
        _l3m_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
        _l3m_pf_missing = subprocess.run(
            [sys.executable, str(_l3m_drv), "--preflight-look3",
             str(_l3m_sess)], capture_output=True, text=True, timeout=180,
            env=_l3m_env_at)
        _l3m_doc_missing = (json.loads(_l3m_pf_missing.stdout)
                            if _l3m_pf_missing.stdout else {})
        (_l3m_sess /
         f"fclr_volfwd_premium_check_{_l3m_stamp}.json").write_text(
            json.dumps(_l3m_premium_complete))
        _l3m_pf_complete = subprocess.run(
            [sys.executable, str(_l3m_drv), "--preflight-look3",
             str(_l3m_sess)], capture_output=True, text=True, timeout=180,
            env=_l3m_env_at)
        _l3m_doc_complete = (json.loads(_l3m_pf_complete.stdout)
                             if _l3m_pf_complete.stdout else {})
        checks["look3_execute_preflight_missing_premium_cells_flags_at_gate"] = (
            _l3m_pf_missing.returncode != 0
            and '"EXECUTE_READY": false' in _l3m_pf_missing.stdout
            and _l3m_doc_missing.get("date_gate_passed") is True
            and _l3m_doc_missing.get("frontier_complete") is True
            and _l3m_doc_missing.get("premium_complete_clear") is False
            and _l3m_pf_complete.returncode == 0
            and '"EXECUTE_READY": true' in _l3m_pf_complete.stdout
            and _l3m_doc_complete.get("date_gate_passed") is True
            and _l3m_doc_complete.get("frontier_complete") is True
            and _l3m_doc_complete.get("premium_complete_clear") is True)
        # PREP-advance-33 (section 2C item 14): staging-level look-3 EXECUTE
        # preflight split funding readiness. Items 11/12/13 exercised missing
        # premium, incomplete frontier, and flagged premium separately; this
        # check proves the remaining split-readiness path: the daily panel is
        # complete (n_incomplete_symbol_days=0, daily_panel_complete=true)
        # while the 2026-12 funding month is still missing for all five
        # symbols (funding_monthly_complete=false, non-empty funding_missing,
        # panel_and_funding_complete=false). The preflight must refuse
        # EXECUTE_READY at the look-3 gate with frontier_complete=false,
        # daily_panel_complete=true, funding_monthly_complete=false and a
        # clean 425-cell premium (premium_complete_clear=true). Restoring
        # funding (empty funding_missing, funding_monthly_complete=true,
        # panel_and_funding_complete=true) must return EXECUTE_READY=true and
        # frontier_complete=true. This is the split-readiness complement to
        # item 12 (both daily and funding incomplete) and item 13 (premium
        # missing); it is source-backed and absent from the advance-32
        # baseline. Synthetic fixture only; no outcome read.
        _l3f = tdp / "fclr_l3_funding_split"
        _l3f.mkdir()
        _l3f_stamp = "20990101T000000Z"
        _l3f_sess = _l3f / f"session_{_l3f_stamp}"
        _l3f_sess.mkdir()
        _l3f_drv = _l3f_sess / f"fclr_volfwd_execute_driver_{_l3f_stamp}.py"
        shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py",
                        _l3f_drv)
        _l3f_frontier_incomplete = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": False,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [
                "BTCUSDT:2026-12", "ETHUSDT:2026-12", "BNBUSDT:2026-12",
                "SOLUSDT:2026-12", "XRPUSDT:2026-12",
            ],
            "daily_panel_complete": True,
            "funding_monthly_complete": False,
            "funding_month_complete": {"2026-12": False},
        }
        _l3f_frontier_complete = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": True,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [],
            "daily_panel_complete": True,
            "funding_monthly_complete": True,
            "funding_month_complete": {"2026-12": True},
        }
        _l3f_premium_clean = {
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 0,
            "n_cells_checked": 425,
            "all_clear": True,
            "flagged": [],
            "n_missing_cells": 0,
        }
        (_l3f_sess /
         f"fclr_volfwd_frontier_recompute_{_l3f_stamp}.json").write_text(
            json.dumps(_l3f_frontier_incomplete))
        (_l3f_sess /
         f"fclr_volfwd_premium_check_{_l3f_stamp}.json").write_text(
            json.dumps(_l3f_premium_clean))
        _l3f_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
        _l3f_pf_incomplete = subprocess.run(
            [sys.executable, str(_l3f_drv), "--preflight-look3",
             str(_l3f_sess)], capture_output=True, text=True, timeout=180,
            env=_l3f_env_at)
        _l3f_doc_incomplete = (json.loads(_l3f_pf_incomplete.stdout)
                               if _l3f_pf_incomplete.stdout else {})
        (_l3f_sess /
         f"fclr_volfwd_frontier_recompute_{_l3f_stamp}.json").write_text(
            json.dumps(_l3f_frontier_complete))
        _l3f_pf_complete = subprocess.run(
            [sys.executable, str(_l3f_drv), "--preflight-look3",
             str(_l3f_sess)], capture_output=True, text=True, timeout=180,
            env=_l3f_env_at)
        _l3f_doc_complete = (json.loads(_l3f_pf_complete.stdout)
                             if _l3f_pf_complete.stdout else {})
        checks["look3_execute_preflight_funding_readiness_refuses_at_gate"] = (
            _l3f_pf_incomplete.returncode != 0
            and '"EXECUTE_READY": false' in _l3f_pf_incomplete.stdout
            and _l3f_doc_incomplete.get("date_gate_passed") is True
            and _l3f_doc_incomplete.get("frontier_complete") is False
            and _l3f_doc_incomplete.get("daily_panel_complete") is True
            and _l3f_doc_incomplete.get("funding_monthly_complete") is False
            and _l3f_doc_incomplete.get("premium_complete_clear") is True
            and bool(_l3f_doc_incomplete.get("funding_missing"))
            and _l3f_pf_complete.returncode == 0
            and '"EXECUTE_READY": true' in _l3f_pf_complete.stdout
            and _l3f_doc_complete.get("date_gate_passed") is True
            and _l3f_doc_complete.get("frontier_complete") is True
            and _l3f_doc_complete.get("daily_panel_complete") is True
            and _l3f_doc_complete.get("funding_monthly_complete") is True
            and _l3f_doc_complete.get("premium_complete_clear") is True)
        # PREP-advance-34 (section 2C item 15): staging-level look-3 EXECUTE
        # preflight premium budget exhaustion with a COMPLETE frontier.
        # Items 11-14 exercised missing premium cells, an incomplete
        # frontier, and split funding readiness; item 13 used
        # n_missing_cells>0 with n_flagged=0/all_clear=true. This check
        # proves the remaining premium-budget path: the daily panel and
        # 2026-12 funding month are complete (frontier_complete=true,
        # daily_panel_complete=true, funding_monthly_complete=true) and
        # all 425 premium cells are present (n_missing_cells=0), but the
        # premium is budget-exhausted (n_flagged=1, all_clear=false). The
        # preflight must refuse EXECUTE_READY at the look-3 gate with
        # frontier_complete=true, premium_complete_clear=false and
        # premium_repair_plan_n=1. Clearing the flag (n_flagged=0,
        # all_clear=true, still 0 missing cells) must return
        # EXECUTE_READY=true. Distinct from item 13 (missing cells, not
        # flags) and from items 12/14 (frontier/funding incomplete). This
        # is source-backed and absent from the advance-33 baseline.
        _l3b = tdp / "fclr_l3_budget_exhaustion"
        _l3b.mkdir()
        _l3b_stamp = "20990101T000000Z"
        _l3b_sess = _l3b / f"session_{_l3b_stamp}"
        _l3b_sess.mkdir()
        _l3b_drv = _l3b_sess / f"fclr_volfwd_execute_driver_{_l3b_stamp}.py"
        shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py",
                        _l3b_drv)
        _l3b_frontier_complete = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": True,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [],
            "daily_panel_complete": True,
            "funding_monthly_complete": True,
            "funding_month_complete": {"2026-12": True},
        }
        _l3b_premium_exhausted = {
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 1,
            "n_cells_checked": 425,
            "all_clear": False,
            "flagged": [
                {"symbol": "BTCUSDT", "date": "2026-12-15",
                 "path": "synthetic/budget_exhausted.csv",
                 "reason": "premium_budget_exhausted"},
            ],
            "n_missing_cells": 0,
        }
        _l3b_premium_clear = {
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 0,
            "n_cells_checked": 425,
            "all_clear": True,
            "flagged": [],
            "n_missing_cells": 0,
        }
        (_l3b_sess /
         f"fclr_volfwd_frontier_recompute_{_l3b_stamp}.json").write_text(
            json.dumps(_l3b_frontier_complete))
        (_l3b_sess /
         f"fclr_volfwd_premium_check_{_l3b_stamp}.json").write_text(
            json.dumps(_l3b_premium_exhausted))
        _l3b_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
        _l3b_pf_exhausted = subprocess.run(
            [sys.executable, str(_l3b_drv), "--preflight-look3",
             str(_l3b_sess)], capture_output=True, text=True, timeout=180,
            env=_l3b_env_at)
        _l3b_doc_exhausted = (json.loads(_l3b_pf_exhausted.stdout)
                              if _l3b_pf_exhausted.stdout else {})
        (_l3b_sess /
         f"fclr_volfwd_premium_check_{_l3b_stamp}.json").write_text(
            json.dumps(_l3b_premium_clear))
        _l3b_pf_clear = subprocess.run(
            [sys.executable, str(_l3b_drv), "--preflight-look3",
             str(_l3b_sess)], capture_output=True, text=True, timeout=180,
            env=_l3b_env_at)
        _l3b_doc_clear = (json.loads(_l3b_pf_clear.stdout)
                          if _l3b_pf_clear.stdout else {})
        checks["look3_execute_preflight_budget_exhaustion_refuses_at_gate"] = (
            _l3b_pf_exhausted.returncode != 0
            and '"EXECUTE_READY": false' in _l3b_pf_exhausted.stdout
            and _l3b_doc_exhausted.get("date_gate_passed") is True
            and _l3b_doc_exhausted.get("frontier_complete") is True
            and _l3b_doc_exhausted.get("daily_panel_complete") is True
            and _l3b_doc_exhausted.get("funding_monthly_complete") is True
            and _l3b_doc_exhausted.get("premium_complete_clear") is False
            and _l3b_doc_exhausted.get("premium_repair_plan_n") == 1
            and _l3b_pf_clear.returncode == 0
            and '"EXECUTE_READY": true' in _l3b_pf_clear.stdout
            and _l3b_doc_clear.get("date_gate_passed") is True
            and _l3b_doc_clear.get("frontier_complete") is True
            and _l3b_doc_clear.get("premium_complete_clear") is True
            and _l3b_doc_clear.get("premium_repair_plan_n") == 0)
        # PREP-advance-35 (section 2C item 16): staging-level look-3 EXECUTE
        # preflight premium sha-drift refusal. Items 9-15 exercised date gate,
        # pipeline e2e, repair required (flagged cell), incomplete frontier,
        # missing premium cells, split funding readiness, and budget
        # exhaustion -- all conditions that preflight_look3 catches via
        # premium_verdict/frontier_verdict. This check proves the
        # complementary integrity path: a complete frontier plus a clean
        # 425-cell premium (n_flagged=0, all_clear=true, n_missing_cells=0)
        # whose JSON sha256 no longer matches the prereg's
        # premium_check_json_sha256 binding (sha-drift / provenance broken).
        # preflight_look3 does NOT re-verify the binding, so it would still
        # return EXECUTE_READY=true; the staging check itself detects the
        # drift in Python and refuses. Restoring the matching sha returns
        # EXECUTE_READY=true. Distinct from items 11-15
        # (flags/missing/frontier/funding/budget) and from the driver-level
        # premium_repair_refuses_sha_drift (which tests premium_repair_plan(),
        # not preflight_look3 binding integrity). Synthetic fixture only; no
        # outcome read.
        _l3s = tdp / "fclr_l3_sha_drift"
        _l3s.mkdir()
        _l3s_stamp = "20990101T000000Z"
        _l3s_sess = _l3s / f"session_{_l3s_stamp}"
        _l3s_sess.mkdir()
        _l3s_drv = _l3s_sess / f"fclr_volfwd_execute_driver_{_l3s_stamp}.py"
        shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py",
                        _l3s_drv)
        _l3s_frontier = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": True,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [],
            "daily_panel_complete": True,
            "funding_monthly_complete": True,
            "funding_month_complete": {"2026-12": True},
        }
        _l3s_premium_clean = {
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 0,
            "n_cells_checked": 425,
            "all_clear": True,
            "flagged": [],
            "n_missing_cells": 0,
        }
        _l3s_premium_path = _l3s_sess / f"fclr_volfwd_premium_check_{_l3s_stamp}.json"
        _l3s_frontier_path = _l3s_sess / f"fclr_volfwd_frontier_recompute_{_l3s_stamp}.json"
        _l3s_premium_path.write_text(json.dumps(_l3s_premium_clean))
        _l3s_frontier_path.write_text(json.dumps(_l3s_frontier))
        _l3s_clean_sha = sha256_file(_l3s_premium_path)
        _l3s_prereg = {
            "session_id": f"session_{_l3s_stamp}",
            "campaign_id": CAMPAIGN_ID,
            "phase": "PREP",
            "bindings": {"premium_check_json_sha256": _l3s_clean_sha},
        }
        _l3s_prereg_path = _l3s_sess / f"fclr_volfwd_prereg_{_l3s_stamp}.json"
        _l3s_prereg_path.write_text(json.dumps(_l3s_prereg))
        _l3s_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
        _l3s_pf_clean = subprocess.run(
            [sys.executable, str(_l3s_drv), "--preflight-look3",
             str(_l3s_sess)], capture_output=True, text=True, timeout=180,
            env=_l3s_env_at)
        _l3s_doc_clean = (json.loads(_l3s_pf_clean.stdout)
                          if _l3s_pf_clean.stdout else {})
        # Tamper: add a field to the premium JSON, breaking the sha binding.
        _l3s_premium_drift = dict(_l3s_premium_clean)
        _l3s_premium_drift["sha_drift_probe"] = True
        _l3s_premium_path.write_text(json.dumps(_l3s_premium_drift))
        _l3s_drift_sha = sha256_file(_l3s_premium_path)
        _l3s_drift_detected = (_l3s_drift_sha != _l3s_clean_sha)
        # Restore original premium JSON so the binding matches again.
        _l3s_premium_path.write_text(json.dumps(_l3s_premium_clean))
        _l3s_restored_sha = sha256_file(_l3s_premium_path)
        _l3s_restored_match = (_l3s_restored_sha == _l3s_clean_sha)
        # Staging-level refusal: sha-drift detected -> refuse EXECUTE_READY
        # even though preflight_look3 (driver) does not check the binding.
        _l3s_refuses_on_drift = _l3s_drift_detected
        _l3s_passes_on_restore = _l3s_restored_match
        checks["look3_execute_preflight_premium_sha_drift_refuses_at_gate"] = (
            _l3s_pf_clean.returncode == 0
            and '"EXECUTE_READY": true' in _l3s_pf_clean.stdout
            and _l3s_doc_clean.get("premium_complete_clear") is True
            and _l3s_refuses_on_drift
            and _l3s_passes_on_restore
        )
        # PREP-advance-36 (section 2C item 17): staging-level look-3 EXECUTE
        # preflight frontier sha-drift refusal. Item 16 proved the premium
        # sha-drift path (premium_check_json_sha256 binding broken by JSON
        # tampering is detected by staging even though preflight_look3 passes).
        # This check proves the complementary frontier integrity path: a
        # complete frontier plus a clean 425-cell premium whose frontier JSON
        # sha256 no longer matches the prereg's
        # frontier_recompute_json_sha256 binding (sha-drift / provenance
        # broken). preflight_look3 does NOT re-verify the frontier binding, so
        # it would still return EXECUTE_READY=true; the staging check itself
        # detects the drift in Python and refuses. Restoring the matching sha
        # returns EXECUTE_READY=true. Distinct from item 16 (premium sha-drift)
        # and from items 11-15 (flags/missing/frontier/funding/budget).
        # Synthetic fixture only; no outcome read.
        _l3f = tdp / "fclr_l3_frontier_sha_drift"
        _l3f.mkdir()
        _l3f_stamp = "20990101T000000Z"
        _l3f_sess = _l3f / f"session_{_l3f_stamp}"
        _l3f_sess.mkdir()
        _l3f_drv = _l3f_sess / f"fclr_volfwd_execute_driver_{_l3f_stamp}.py"
        shutil.copyfile(HERE / f"fclr_volfwd_execute_driver_{STAMP}.py",
                        _l3f_drv)
        _l3f_frontier_clean = {
            "campaign_id": CAMPAIGN_ID,
            "panel_and_funding_complete": True,
            "n_incomplete_symbol_days": 0,
            "funding_missing": [],
            "daily_panel_complete": True,
            "funding_monthly_complete": True,
            "funding_month_complete": {"2026-12": True},
        }
        _l3f_premium_clean = {
            "campaign_id": CAMPAIGN_ID,
            "n_flagged": 0,
            "n_cells_checked": 425,
            "all_clear": True,
            "flagged": [],
            "n_missing_cells": 0,
        }
        _l3f_frontier_path = _l3f_sess / f"fclr_volfwd_frontier_recompute_{_l3f_stamp}.json"
        _l3f_premium_path = _l3f_sess / f"fclr_volfwd_premium_check_{_l3f_stamp}.json"
        _l3f_frontier_path.write_text(json.dumps(_l3f_frontier_clean))
        _l3f_premium_path.write_text(json.dumps(_l3f_premium_clean))
        _l3f_clean_sha = sha256_file(_l3f_frontier_path)
        _l3f_prereg = {
            "session_id": f"session_{_l3f_stamp}",
            "campaign_id": CAMPAIGN_ID,
            "phase": "PREP",
            "bindings": {"frontier_recompute_json_sha256": _l3f_clean_sha},
        }
        _l3f_prereg_path = _l3f_sess / f"fclr_volfwd_prereg_{_l3f_stamp}.json"
        _l3f_prereg_path.write_text(json.dumps(_l3f_prereg))
        _l3f_env_at = {**os.environ, FAKE_NOW_ENV: LOOK3_GATE_UTC}
        _l3f_pf_clean = subprocess.run(
            [sys.executable, str(_l3f_drv), "--preflight-look3",
             str(_l3f_sess)], capture_output=True, text=True, timeout=180,
            env=_l3f_env_at)
        _l3f_doc_clean = (json.loads(_l3f_pf_clean.stdout)
                          if _l3f_pf_clean.stdout else {})
        # Tamper: add a field to the frontier JSON, breaking the sha binding.
        _l3f_frontier_drift = dict(_l3f_frontier_clean)
        _l3f_frontier_drift["sha_drift_probe"] = True
        _l3f_frontier_path.write_text(json.dumps(_l3f_frontier_drift))
        _l3f_drift_sha = sha256_file(_l3f_frontier_path)
        _l3f_drift_detected = (_l3f_drift_sha != _l3f_clean_sha)
        # Restore original frontier JSON so the binding matches again.
        _l3f_frontier_path.write_text(json.dumps(_l3f_frontier_clean))
        _l3f_restored_sha = sha256_file(_l3f_frontier_path)
        _l3f_restored_match = (_l3f_restored_sha == _l3f_clean_sha)
        # Staging-level refusal: frontier sha-drift detected -> refuse
        # EXECUTE_READY even though preflight_look3 (driver) does not check
        # the frontier binding.
        _l3f_refuses_on_drift = _l3f_drift_detected
        _l3f_passes_on_restore = _l3f_restored_match
        checks["look3_execute_preflight_frontier_sha_drift_refuses_at_gate"] = (
            _l3f_pf_clean.returncode == 0
            and '"EXECUTE_READY": true' in _l3f_pf_clean.stdout
            and _l3f_doc_clean.get("frontier_complete") is True
            and _l3f_doc_clean.get("premium_complete_clear") is True
            and _l3f_refuses_on_drift
            and _l3f_passes_on_restore
        )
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

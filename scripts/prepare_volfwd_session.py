#!/usr/bin/env python3
"""Mechanical copy-forward preparer for FCLR-VOL-FWD-02 PREP sessions.

Bottleneck removed (2026-12-14): every PREP-advance session previously meant
hand-editing two copied scripts in lock-step -- the driver's ``_advance_keys``
map, the audit's ``PRIOR``/``EXPECTED_CHAIN``/output fields, and the audit's
look-3 block (own-stamp ``sib()`` bound, which fails or misleads in every
session after the advance-9 freeze). A missed edit silently drops a prereg
chain link or fails the session's own audit. This helper performs those
mechanical edits deterministically, fail-closed, from the latest completed
PREP session, and refuses (exit 1, nothing written) if any anchor is missing
or any pinned historical binding no longer matches the files on disk.

It copies ONLY the eight ``*.py`` stage scripts (renamed to the new stamp):
no ``*.json``/``*.md`` sidecars, never the frozen look-3 prereg, and it never
runs the backfill/frontier/premium/driver/audit scripts, never touches the
network, and never computes any outcome. Stdlib only.

Usage:
  python3 scripts/prepare_volfwd_session.py --dry-run
  python3 scripts/prepare_volfwd_session.py --utc 20261215T120000Z
  python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20261214T080559Z

Still manual after this helper (see AGENT_HANDOFF.md section 2A): run the
backfill -> frontier -> premium -> self-tests -> ``--build-prereg`` sequence;
for a zero-download section-2C session, land the new source-backed check and
rewrite the audit trigger block (``new_tested_deliverable`` /
``new_deliverable_checks_passed``) for that deliverable; update campaign-status
prose; rewrite the handoff LAST and pass the heavywork gate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RS = REPO / "research_state"

# The eight stage scripts every PREP/EXECUTE session carries forward (prefixes
# before the _<UTC> stamp). Anything else in the template dir is an artifact,
# not a stage script, and is never copied.
SCRIPT_PREFIXES = (
    "fclr_volfwd_backfill_",
    "fclr_volfwd_eval_",
    "fclr_volfwd_evidence_audit_",
    "fclr_volfwd_execute_driver_",
    "fclr_volfwd_frontier_recompute_",
    "fclr_volfwd_premium_check_",
    "fclr_volfwd_recompute_",
    "fclr_volfwd_staging_check_",
)

# Immutable historical bindings for the frozen look-3 prereg (PREP-advance-9).
# The sidecar lives in the advance-9 session and was frozen from the
# advance-8 prereg; it never moves, in any later session. Verified against
# the files on disk before every run; a mismatch fails closed.
PINNED_LOOK3_SESSION = "session_20261214T080559Z"
PINNED_LOOK3_STAMP = "20261214T080559Z"
PINNED_LOOK3_TEMPLATE_SESSION = "session_20261213T160615Z"
PINNED_LOOK3_TEMPLATE_STAMP = "20261213T160615Z"
PINNED_LOOK3_TEMPLATE_SHA256 = (
    "8a66ca88a6dc7a6db582a42c32d6487a3e843f0fcbb5f82ea66356cf4a93c16d")
PINNED_LOOK3_SIDECAR_SHA256 = (
    "e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345")

_STAMP_RE = re.compile(r"^\d{8}T\d{6}Z$")
_SESSION_RE = re.compile(r"^session_(\d{8}T\d{6}Z)$")
_ADV_KEY_RE = re.compile(r"prior_prep_advance_(\d+)_prereg_sha256")


class Refusal(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _now_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def latest_template_session(rs: Path) -> str:
    """Newest session_<UTC> dir holding a look-2 prereg (the copy template)."""
    best = None
    for d in sorted(rs.glob("session_*")):
        m = _SESSION_RE.match(d.name)
        if not m or not d.is_dir():
            continue
        if (d / f"fclr_volfwd_prereg_{m.group(1)}.json").is_file():
            best = d.name
    if best is None:
        raise Refusal(f"no completed PREP session with a prereg under {rs}")
    return best


def _one(pattern: str, text: str, what: str, flags: int = 0) -> re.Match:
    hits = list(re.finditer(pattern, text, flags))
    if len(hits) != 1:
        raise Refusal(f"anchor for {what}: expected exactly 1 match, "
                      f"found {len(hits)}")
    return hits[0]


def adapt_driver(text: str, template_session: str, adv_key: str) -> str:
    """Add the template session's entry to the copied driver's advance map."""
    if f'"{template_session}": "{adv_key}"' in text:
        raise Refusal(f"driver already maps {template_session} -> {adv_key}")
    entries = list(re.finditer(
        r'(?m)^(?P<indent>[ \t]*)"session_\d{8}T\d{6}Z": '
        r'"prior_prep_advance_\d+_prereg_sha256",\n', text))
    if not entries:
        raise Refusal("driver _advance_keys entries not found")
    last = entries[-1]
    line = (f'{last.group("indent")}"{template_session}": "{adv_key}",\n')
    return text[:last.end()] + line + text[last.end():]


def _chain_block(text: str) -> tuple[re.Match, dict[str, str]]:
    m = _one(r"(?ms)^EXPECTED_CHAIN = \{(?P<body>.*?)^\}", text,
             "EXPECTED_CHAIN block")
    chain = dict(re.findall(
        r'"(prior_[^"]+)":\s*"([^"]*)"', m.group("body")))
    if not chain:
        raise Refusal("EXPECTED_CHAIN appears empty")
    return m, chain


def _insert_output_fields(text: str, adv_numbers: list[int]) -> str:
    """Enumerate every advance_N chain key in the audit output dict.

    The advance-9 template output dict jumps advance_5 -> advance_8
    (advance_6/7 fields missing); backfill any missing field so the chain
    stays fully enumerated in every later session.
    """
    lines = text.splitlines(keepends=True)

    def out_line_idx(n: int) -> int:
        pat = f'"prior_prep_advance_{n}_prereg_sha256": EXPECTED_CHAIN['
        idx = [i for i, ln in enumerate(lines) if pat in ln]
        if len(idx) > 1:
            raise Refusal(f"duplicate audit output field for advance_{n}")
        return idx[0] if idx else -1

    for n in sorted(adv_numbers):
        if out_line_idx(n) >= 0:
            continue
        prev = max((k for k in adv_numbers if k < n and out_line_idx(k) >= 0),
                   default=None)
        if prev is None:
            raise Refusal(f"no earlier audit output field to anchor "
                          f"advance_{n} insertion after")
        indent = re.match(r"[ \t]*", lines[out_line_idx(prev)]).group(0)
        key = f"prior_prep_advance_{n}_prereg_sha256"
        lines.insert(out_line_idx(prev) + 1,
                     f'{indent}"{key}": EXPECTED_CHAIN["{key}"],\n')
    return "".join(lines)


_PINNED_BLOCK = '''    # PINNED look-3 block (copy-forward helper): the frozen sidecar lives
    # in the advance-9 session and was frozen from the advance-8 prereg;
    # it never moves. Re-derive byte-exactly from that template with the
    # sidecar's own session/stamp; drop only the temp-freeze
    # campaign-equality sub-check (a later session's temp freeze is
    # legitimately stamped with its own session).
    _l3_path = (REPO / "research_state" / "session_20261214T080559Z"
                / "fclr_volfwd_look3_prereg_20261214T080559Z.json")
    _l3md_path = _l3_path.with_suffix(".md")
    _l3_template_path = (REPO / "research_state"
                         / "session_20261213T160615Z"
                         / "fclr_volfwd_prereg_20261213T160615Z.json")
    _l3_template_pr = json.loads(_l3_template_path.read_text())
    _l3 = json.loads(_l3_path.read_text()) if _l3_path.is_file() else {}
    _l3_rederived = {}
    try:
        _l3_rederived = driver_mod.freeze_look3_prereg(
            _l3_template_pr, template_path=_l3_template_path,
            frozen_utc=_l3.get("frozen_utc", ""),
            session_id="session_20261214T080559Z",
            campaign_stamp="20261214T080559Z")
    except Exception:
        _l3_rederived = {}
    checks["look3_prereg_frozen_file_live_rederived"] = (
        bool(_l3) and _l3_rederived == _l3
        and _l3.get("frozen_before_outcomes") is True
        and _l3.get("outcome_data_inspected_before_freeze") is False
        and _l3.get("phase") == "PREP"
        and _l3.get("status") == "FROZEN_PRE_OUTCOMES"
        and str(_l3.get("campaign_id", "")).startswith("FCLR-VOL-FWD-03-")
        and _l3.get("alpha_k") == 0.05 / 12
        and _l3.get("template_prereg_sha256") == sha(_l3_template_path)
        and _l3.get("forward_cell", {}).get("execute_on_or_after") == "2027-02-08"
        and dc.get("checks", {}).get(
            "look3_scaffold_prereg_frozen_pre_outcomes") is True)'''


def adapt_audit(text: str, *, template_session: str, template_stamp: str,
                template_prereg_sha: str) -> tuple[str, str, list[int]]:
    """PRIOR + EXPECTED_CHAIN (+output fields) + pinned look-3 block."""
    # a. PRIOR binding.
    m = _one(r'(?m)^PRIOR = "session_\d{8}T\d{6}Z"$', text, "audit PRIOR")
    text = (text[:m.start()] + f'PRIOR = "{template_session}"'
            + text[m.end():])

    # b. EXPECTED_CHAIN: name the template's advance generation, then
    # advance prior_session_* to the template. The template session is
    # generation (max named advance in its own chain) + 1: its chain names
    # every generation before it.
    blk, chain = _chain_block(text)
    advs = sorted({int(n) for k in chain
                   for n in _ADV_KEY_RE.findall(k)})
    if not advs:
        raise Refusal("no prior_prep_advance_N keys in EXPECTED_CHAIN")
    new_gen = advs[-1] + 1
    adv_key = f"prior_prep_advance_{new_gen}_prereg_sha256"
    if adv_key in chain:
        raise Refusal(f"EXPECTED_CHAIN already names {adv_key}")
    body = blk.group("body")
    entries = list(re.finditer(
        r'(?m)^(?P<indent>[ \t]*)"prior_prep_advance_\d+_prereg_sha256": '
        r'"[0-9a-fA-F]{64}",\n', body))
    if not entries:
        raise Refusal("no advance entries in EXPECTED_CHAIN body")
    last = entries[-1]
    new_body = (body[:last.end()]
                + f'{last.group("indent")}"{adv_key}": '
                  f'"{template_prereg_sha}",\n' + body[last.end():])
    for key, val in (("prior_session_prereg_sha256", template_prereg_sha),
                     ("prior_session_id", template_session)):
        new_body, cnt = re.subn(
            rf'("{key}": )"[^"]*"', rf'\g<1>"{val}"', new_body, count=1)
        if cnt != 1:
            raise Refusal(f"EXPECTED_CHAIN {key} not replaced exactly once")
    text = text[:blk.start("body")] + new_body + text[blk.end("body"):]

    # Audit output dict must enumerate every named advance (backfills the
    # advance_6/7 omission inherited from the advance-9 template).
    text = _insert_output_fields(text, advs + [new_gen])

    # c. Pinned look-3 block: replace the whole own-stamp sib() region
    # (advance-9 template) or an already-pinned region (later templates)
    # with the one pinned form. The frozen sidecar binding never moves.
    region = re.compile(
        r'    _l3_path = .*?\n(?=    checks\["staging_check_matched"\])',
        re.S)
    text, cnt = region.subn(lambda _: _PINNED_BLOCK + "\n", text, count=1)
    if cnt != 1:
        raise Refusal("look-3 audit region not replaced exactly once")
    md_old = ('            "md_sha256": (sha(sib("fclr_volfwd_look3_prereg_", ".md"))\n'
              '                          if sib("fclr_volfwd_look3_prereg_", ".md").is_file() else None),')
    md_new = '            "md_sha256": (sha(_l3md_path) if _l3md_path.is_file() else None),'
    if md_old in text:
        text = text.replace(md_old, md_new, 1)
    elif '"md_sha256": (sha(_l3md_path)' not in text:
        raise Refusal("look-3 md sha snippet not found in audit output block")

    # e (partial). Session-generation prose in the md header only; the
    # trigger block and campaign-status prose stay manual (see module
    # docstring) because a section-2C deliverable rewrites them anyway.
    text = text.replace(f"PREP-advance-{new_gen})",
                        f"PREP-advance-{new_gen + 1})", 1)
    return text, adv_key, advs + [new_gen]


def verify_pinned_look3(rs: Path) -> None:
    sidecar = (rs / PINNED_LOOK3_SESSION
               / f"fclr_volfwd_look3_prereg_{PINNED_LOOK3_STAMP}.json")
    tmpl = (rs / PINNED_LOOK3_TEMPLATE_SESSION
            / f"fclr_volfwd_prereg_{PINNED_LOOK3_TEMPLATE_STAMP}.json")
    for path, want, what in (
            (sidecar, PINNED_LOOK3_SIDECAR_SHA256, "frozen look-3 sidecar"),
            (tmpl, PINNED_LOOK3_TEMPLATE_SHA256, "advance-8 template prereg")):
        if not path.is_file():
            raise Refusal(f"{what} missing: {path}")
        got = sha256_file(path)
        if got != want:
            raise Refusal(f"{what} sha drift: {got} != pinned {want} ({path})")


def prepare(*, utc: str, template: str | None, dest_root: Path,
            dry_run: bool) -> dict:
    if not _STAMP_RE.match(utc):
        raise Refusal(f"--utc must match YYYYMMDDTHHMMSSZ, got {utc!r}")
    template = template or latest_template_session(dest_root)
    tm = _SESSION_RE.match(template)
    if not tm:
        raise Refusal(f"--template-session must be session_<UTC>, "
                      f"got {template!r}")
    tstamp = tm.group(1)
    if utc <= tstamp:
        raise Refusal(f"new UTC {utc} must be after template stamp {tstamp}")
    src = dest_root / template
    if not src.is_dir():
        raise Refusal(f"template session dir missing: {src}")
    # Pinned bindings are repo-relative historical facts; always verify
    # them against the real research_state, whatever dest_root is used.
    verify_pinned_look3(RS)
    template_prereg = src / f"fclr_volfwd_prereg_{tstamp}.json"
    if not template_prereg.is_file():
        raise Refusal(f"template prereg missing: {template_prereg}")
    template_sha = sha256_file(template_prereg)

    scripts: dict[str, Path] = {}
    for prefix in SCRIPT_PREFIXES:
        hits = sorted(src.glob(f"{prefix}*.py"))
        if len(hits) != 1:
            raise Refusal(f"expected exactly 1 {prefix}*.py in {src}, "
                          f"found {len(hits)}")
        scripts[prefix] = hits[0]

    driver_text = scripts["fclr_volfwd_execute_driver_"].read_text()
    audit_text = scripts["fclr_volfwd_evidence_audit_"].read_text()
    # Generation first (from the audit chain) so the driver edit can use it.
    _, chain = _chain_block(audit_text)
    advs = sorted({int(n) for k in chain
                   for n in _ADV_KEY_RE.findall(k)})
    if not advs:
        raise Refusal("no prior_prep_advance_N keys in template audit chain")
    adv_key = f"prior_prep_advance_{advs[-1] + 1}_prereg_sha256"
    driver_text = adapt_driver(driver_text, template, adv_key)
    audit_text, adv_key, _ = adapt_audit(
        audit_text, template_session=template, template_stamp=tstamp,
        template_prereg_sha=template_sha)

    # Compile-check every adapted/copied script before writing anything.
    adapted = {
        scripts["fclr_volfwd_execute_driver_"].name: driver_text,
        scripts["fclr_volfwd_evidence_audit_"].name: audit_text,
    }
    for name, path in ((p.name, p) for p in scripts.values()):
        compile(adapted.get(name) or path.read_text(), name, "exec")

    dest = dest_root / f"session_{utc}"
    if dest.exists():
        raise Refusal(f"destination already exists: {dest}")
    plan = {
        "template_session": template,
        "new_session": dest.name,
        "advance_key": adv_key,
        "template_prereg_sha256": template_sha,
        "pinned_look3_sidecar_session": PINNED_LOOK3_SESSION,
        "pinned_look3_template_session": PINNED_LOOK3_TEMPLATE_SESSION,
        "files": sorted(f"{p.name.replace(tstamp, utc)}"
                        for p in scripts.values()),
        "dry_run": dry_run,
        "manual_todos": [
            "pip install -r requirements.txt if imports are missing",
            "run backfill -> frontier -> premium -> driver --self-test "
            "-> staging --self-test -> driver --build-prereg --phase PREP",
            "zero-download route: land ONE section-2C new source-backed "
            "check and rewrite the audit trigger block for it",
            "update audit campaign-status prose, rewrite AGENT_HANDOFF.md "
            "LAST, then pass scripts/check_handoff_heavywork_gate.py",
        ],
    }
    if dry_run:
        return plan
    dest.mkdir(parents=False)
    try:
        for path in scripts.values():
            new_name = path.name.replace(tstamp, utc)
            if new_name == path.name or new_name.count(utc) != 1:
                raise Refusal(f"cannot rename {path.name} to the new stamp")
            body = adapted.get(path.name)
            if body is None:
                shutil.copyfile(path, dest / new_name)
            else:
                (dest / new_name).write_text(body)
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    return plan


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--utc", default=_now_stamp(),
                    help="new session stamp YYYYMMDDTHHMMSSZ (default: now UTC)")
    ap.add_argument("--template-session", default=None,
                    help="template session_<UTC> (default: latest on disk)")
    ap.add_argument("--dest-root", default=str(RS),
                    help="research_state dir to create session_<UTC> under")
    ap.add_argument("--dry-run", action="store_true",
                    help="validate and print the plan; write nothing")
    args = ap.parse_args(argv)
    try:
        plan = prepare(utc=args.utc, template=args.template_session,
                       dest_root=Path(args.dest_root), dry_run=args.dry_run)
    except (Refusal, OSError, ValueError) as exc:
        print(json.dumps({"refused": True,
                          "reason": f"{type(exc).__name__}: {exc}"}, indent=1))
        return 1
    print(json.dumps(plan, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

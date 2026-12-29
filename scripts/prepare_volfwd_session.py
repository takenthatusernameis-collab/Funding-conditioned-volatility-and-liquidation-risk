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

It also repairs the copied driver's
``prep_advance62_chain_link_and_gate_baseline_ratchet`` block to bind the
immutable advance-62 session/sha explicitly instead of ``TEMPLATE_PREREG``;
without that repair every new PREP session would resolve the advanced template
key and fail its self-test. The repair is fail-closed (refuses if the block
is absent, hybrid, or not the known stale form).

Usage:
  python3 scripts/prepare_volfwd_session.py --dry-run
  python3 scripts/prepare_volfwd_session.py --utc 20261215T120000Z
  python3 scripts/prepare_volfwd_session.py --utc <UTC> --template-session session_20261214T080559Z
  # zero-download route: declare the section-2C deliverable up front
  python3 scripts/prepare_volfwd_session.py --utc <UTC> \
      --deliverable-check cli_staged_recompute_runs_all_checks_match_complete_panel \
      --deliverable-description "complete-panel staged-recompute execution rehearsal (handoff section 2C item 2)"
  # downloads route: anti-churn via sha-verified remainder downloads; the
  # helper rewires the audit trigger/prose to the record-bound download
  # evidence (description optional; omit it for the generic record-bound text)
  python3 scripts/prepare_volfwd_session.py --utc <UTC> --downloads \
      --downloads-description "remainder cells published since the template probe (handoff section 2A downloads route)"

Still manual after this helper (see AGENT_HANDOFF.md section 2A): run the
backfill -> frontier -> premium -> self-tests -> ``--build-prereg`` sequence;
for a zero-download section-2C session, actually LAND the declared check's
implementation in the copied driver/staging ``.py`` before the self-tests
(the helper only rewires the audit's references to it -- it invents no
rehearsal code, and refuses a check name already present in the template,
i.e. a baseline redo). With ``--deliverable-check`` /
``--deliverable-staging-check`` + ``--deliverable-description`` the helper
also rewrites, fail-closed: the audit ``DRIVER_HARDENING_CHECKS`` entry
(driver kind) or the explicit staging-deliverable check (staging kind),
the trigger name/verdict, ``new_tested_deliverable`` /
``new_deliverable_checks_passed``, the reason narrative, and the
campaign-status / gate-binder prose. The description must truthfully
describe the check actually landed in that session. With ``--downloads``
the helper performs the same trigger/prose rewiring for the downloads
route instead (trigger/verdict, ``new_tested_deliverable`` bound live to
the backfill manifest counts, ``new_deliverable_checks_passed`` bound to
``downloaded_verified > 0`` plus the audit backfill checks, reason,
campaign-status anchor and gate-binder prose), fail-closed and
generation-general: it appends ``+ PREP-advance-<gen> complete incl.
sha-verified remainder downloads`` to the previous generation's
``complete`` anchor, so successive downloads hops (advance-11, -12, ...)
never need a hand-edited literal. ``--downloads`` and a deliverable flag
are mutually exclusive (route is declared up front, before the probe).
Rewrite the handoff
LAST and pass the heavywork gate.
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
_CHECK_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")

# Immutable advance-62 historical binding. The copied template's
# ``prep_advance62_chain_link_and_gate_baseline_ratchet`` block was written
# when the template was advance-62 and binds TEMPLATE_PREREG; in every later
# session the template advances, so the copied block silently resolves the
# new template advance and fails. Repair it to bind advance-62 explicitly
# (see _patch_advance62_block).
ADV62_SESSION = "session_20261223T112635Z"
ADV62_KEY = "prior_prep_advance_62_prereg_sha256"
ADV62_SHA256 = "c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc"


class Refusal(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _now_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _resolve_template_prereg(src: Path, tstamp: str) -> Path:
    """Resolve the template prereg, tolerating legacy filename suffixes.

    Genuine sessions have historically carried a filename suffix that is not
    the session stamp (e.g. session_20261227T201000Z holds
    fclr_volfwd_prereg_20261228T110000Z.json). Content/session_id wins, so
    prefer the session-stamped name, then fall back to the unique prereg in
    the template directory. Ambiguity fails closed.
    """
    exact = src / f"fclr_volfwd_prereg_{tstamp}.json"
    if exact.is_file():
        return exact
    hits = sorted(src.glob("fclr_volfwd_prereg_*.json"))
    if len(hits) == 1:
        return hits[0]
    if not hits:
        raise Refusal(f"template prereg missing: {exact} "
                      f"(and no unique fclr_volfwd_prereg_*.json in {src})")
    raise Refusal(f"template prereg ambiguous in {src}: "
                  f"{[p.name for p in hits]}")


def _has_template_prereg(src: Path, tstamp: str) -> bool:
    try:
        _resolve_template_prereg(src, tstamp)
        return True
    except Refusal:
        return False


def _new_script_name(name: str, utc: str) -> str:
    """Rename a stage script to the new stamp, replacing its trailing stamp.

    Handles both session-stamped and legacy-stamped filenames (e.g.
    fclr_volfwd_backfill_20261228T110000Z.py -> ..._<utc>.py).
    """
    if not name.endswith(".py"):
        return name
    stem = name[:-3]
    m = re.search(r"_\d{8}T\d{6}Z$", stem)
    if m:
        return stem[:m.start()] + "_" + utc + ".py"
    return stem + "_" + utc + ".py"


def latest_template_session(rs: Path) -> str:
    """Newest session_<UTC> dir holding a look-2 prereg (the copy template)."""
    best = None
    for d in sorted(rs.glob("session_*")):
        m = _SESSION_RE.match(d.name)
        if not m or not d.is_dir():
            continue
        if _has_template_prereg(d, m.group(1)):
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


def adapt_driver(text: str, new_session_id: str, adv_key: str) -> str:
    """Add the new session's entry to the copied driver's advance map."""
    if f'"{new_session_id}": "{adv_key}"' in text:
        raise Refusal(f"driver already maps {new_session_id} -> {adv_key}")
    entries = list(re.finditer(
        r'(?m)^(?P<indent>[ \t]*)"session_\d{8}T\d{6}Z": '
        r'"prior_prep_advance_\d+_prereg_sha256",\n', text))
    if not entries:
        raise Refusal("driver _advance_keys entries not found")
    last = entries[-1]
    line = (f'{last.group("indent")}"{new_session_id}": "{adv_key}",\n')
    return text[:last.end()] + line + text[last.end():]


def _patch_driver_chain_resolution(text: str) -> str:
    """Resolve template preregs whose filename suffix is a legacy stamp.

    The chain-link check resolves each prior session's prereg by a
    session-stamped filename, but genuine sessions (e.g. the 201000Z
    baseline) carry legacy suffixes. Fall back to the unique prereg in
    the template directory, fail-closed on ambiguity.
    """
    old = (
        "            _template_p = REPO / \"research_state\" / _sess / "
        "f\"fclr_volfwd_prereg_{_sess.removeprefix('session_')}.json\"\n"
        "            if not _template_p.is_file():\n"
        "                _all_ok = False\n"
        "                continue\n"
        "            _t_sha = sha256_file(_template_p)")
    new = (
        "            _template_p = REPO / \"research_state\" / _sess / "
        "f\"fclr_volfwd_prereg_{_sess.removeprefix('session_')}.json\"\n"
        "            if not _template_p.is_file():\n"
        "                _hits = sorted((REPO / \"research_state\" / _sess).glob(\n"
        "                    \"fclr_volfwd_prereg_*.json\"))\n"
        "                if len(_hits) != 1:\n"
        "                    _all_ok = False\n"
        "                    continue\n"
        "                _template_p = _hits[0]\n"
        "            _t_sha = sha256_file(_template_p)")
    if old not in text:
        return text
    return text.replace(old, new, 1)
def _patch_advance62_block(text: str) -> str:
    """Repair the copied advance-62 chain-link check to bind advance-62.

    The template's block was written when the template WAS advance-62 and
    resolves TEMPLATE_PREREG. In every later session the template advances,
    so the copied block resolves the new template key and fails. Replace the
    block with one that pins the immutable advance-62 session/sha. Templates
    that predate the block get the immutable block inserted; fail closed only
    when a stale block is present with an unrecognised marker or there is no
    insertion point.
    """
    start_marker = ("    # PREP-advance-63 (section 2C item 44): "
                    "advance-62 chain-link and")
    end_marker = ("    # PREP-advance-41 (section 2C item 22): "
                  "PREP prereg phase")
    check_name = "prep_advance62_chain_link_and_gate_baseline_ratchet"
    start = text.find(start_marker)
    if start < 0:
        if check_name in text:
            # Marker reflowed but the block is present; if it carries no
            # stale template binding, treat it as already repaired.
            if "TEMPLATE_PREREG.parent.name" not in text:
                return text
            raise Refusal("advance-62 block is stale but marker reflowed; "
                          "refusing to guess")
        # Template predates the advance-62 block: insert the immutable
        # block before the advance-41 marker or the main guard.
        end = text.find(end_marker)
        if end < 0:
            main_guard = text.find('\nif __name__ == "__main__":')
            if main_guard < 0:
                raise Refusal("advance-62 block insertion point not found")
            end = main_guard
        return text[:end] + _ADV62_BLOCK + text[end:]
    end = text.find(end_marker, start)
    if end < 0:
        # Marker pair broken; if no stale template binding exists anywhere,
        # the block is already repaired.
        if "TEMPLATE_PREREG.parent.name" not in text:
            return text
        raise Refusal("advance-62 block end marker not found")
    block = text[start:end]
    if "TEMPLATE_PREREG.parent.name" not in block:
        # Already repaired (helper-generated or manually patched) and no
        # stale template binding remains.
        if "session_20261223T112635Z" in block:
            return text
        raise Refusal("advance-62 block is neither stale nor repaired; "
                      "refusing to guess")
    if "_tpl_key = _advance_links.get(TEMPLATE_PREREG.parent.name)" not in block:
        raise Refusal("advance-62 block does not carry the known stale binding")
    return text[:start] + _ADV62_BLOCK + text[end:]


_ADV62_BLOCK = r"""    # PREP-advance-63 (section 2C item 44): advance-62 chain-link and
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
        _new_prereg = dict(_audit_chain)
        _new_prereg["prior_prep_advance_62_prereg_sha256"] = \
            "c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc"
        _new_prereg["prior_session_id"] = "session_20261223T112635Z"
        _new_prereg["prior_session_prereg_sha256"] = \
            "c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc"
        _audit_ok = all(
            _new_prereg.get(k) == v for k, v in _audit_chain.items())
        def _audit_refuses(_bindings) -> bool:
            return not all(
                _bindings.get(k) == v for k, v in _audit_chain.items())
        _stale_probe = dict(_new_prereg)
        _stale_probe["prior_prep_advance_62_prereg_sha256"] = "f" * 64
        _dropped_probe = {k: v for k, v in _new_prereg.items()
                          if k != "prior_prep_advance_62_prereg_sha256"}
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
        if "prep_advance61_chain_link_and_gate_baseline_ratchet" not in _baseline:
            raise ValueError("advance-61 ratchet not in heavywork gate baseline")
        checks["prep_advance62_chain_link_and_gate_baseline_ratchet"] = _chain_ok
    except Exception:
        checks["prep_advance62_chain_link_and_gate_baseline_ratchet"] = False
"""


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
    # Bottleneck removed (PREP-advance-10, 2026-12-14): the skeleton
    # builder stamps derived_in_session with the *deriving* session (the
    # copied driver's SESSION global), so a later session's re-derivation
    # legitimately differs from the frozen sidecar in exactly that one
    # provenance stamp (freeze_look3_prereg honours session_id for
    # session_id but not for the skeleton's derived_in_session). Normalise
    # only that stamp on the re-derived copy and assert the sidecar's own
    # value explicitly below; every other field must still match byte-exact.
    if _l3_rederived:
        _l3_rederived["derived_in_session"] = "session_20261214T080559Z"
    checks["look3_prereg_frozen_file_live_rederived"] = (
        bool(_l3) and _l3_rederived == _l3
        and _l3.get("derived_in_session") == "session_20261214T080559Z"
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


_PINNED_COMMENT = "\n".join((
    "    # PINNED look-3 block (copy-forward helper): the frozen sidecar lives",
    "    # in the advance-9 session and was frozen from the advance-8 prereg;",
    "    # it never moves. Re-derive byte-exactly from that template with the",
    "    # sidecar's own session/stamp; drop only the temp-freeze",
    "    # campaign-equality sub-check (a later session's temp freeze is",
    "    # legitimately stamped with its own session).",
)) + "\n"


def _dedupe_pinned_comment_blocks(text: str) -> str:
    """Collapse repeated pinned-look-3 comment blocks to one.

    Bottleneck removed 2026-12-20T1525Z: the helper's region replacement
    anchored after the single _l3_path that sits *after* the accumulated
    comment blocks, so older audits carried 39 identical copies that were
    copied forward untouched and grew every session. Collapse exact
    consecutive runs before the region replacement.
    """
    pattern = re.compile(r"(?:" + re.escape(_PINNED_COMMENT) + r"){2,}")
    return pattern.sub(lambda _m: _PINNED_COMMENT, text)


def _repair_campaign_status_generation(text: str, new_gen: int) -> str:
    """Normalize the template's campaign-status anchor to its own generation.

    The plain helper route updates the md header but not the campaign-status
    prose, so a template can lag by one generation (the current template says
    PREP-advance-23 complete while its md header says PREP-advance-24). The
    route adapter needs the last complete anchor to equal the template
    generation so the next generation can be appended. Insert the missing
    generations after the last anchor instead of refusing.
    """
    matches = list(re.finditer(r"PREP-advance-(\d+) complete", text))
    if not matches:
        raise Refusal("no PREP-advance-N complete anchor in audit")
    last = matches[-1]
    last_n = int(last.group(1))
    if last_n == new_gen:
        return text
    if last_n > new_gen:
        raise Refusal(
            f"audit campaign_status is ahead of template generation "
            f"({last_n} > {new_gen})")
    repl = f"PREP-advance-{last_n} complete"
    for n in range(last_n + 1, new_gen + 1):
        repl += f" + PREP-advance-{n} complete"
    return text[:last.start()] + repl + text[last.end():]


def adapt_audit_deliverable(text: str, *, kind: str, check_name: str,
                            description: str,
                            template_gen: int) -> str:
    """Rewire the copied audit to a declared section-2C deliverable.

    Bottleneck removed (2026-12-14T09:xx refresh): the audit trigger block
    (trigger name, prep_verdict, new_tested_deliverable,
    new_deliverable_checks_passed, reason) and the campaign-status /
    gate-binder prose were the last hand-edits every zero-download session
    had to redo in lock-step with its new check -- a missed field either
    claims a baseline check (anti-churn fail) or leaves stale advance-9
    prose naming the wrong deliverable. This rewires every reference to
    the ONE declared check, fail-closed (exactly one anchor each). It
    deliberately does NOT add the check's implementation to the copied
    driver/staging script: that rehearsal code is the session's heavy
    work and must be landed by the agent before the self-tests.
    """
    session_gen = template_gen + 1
    if not description or not description.strip():
        raise Refusal("deliverable description must be non-empty")
    # 1. Audit-side verification of the new check.
    if kind == "driver":
        blk_m = _one(r"(?ms)^DRIVER_HARDENING_CHECKS = \(\n(?P<body>.*?)^\)$",
                     text, "DRIVER_HARDENING_CHECKS block")
        body = blk_m.group("body")
        if f'"{check_name}"' in body:
            raise Refusal(f"audit already lists deliverable {check_name}")
        entries = list(re.finditer(
            r'(?m)^[ \t]*"[a-z][a-z0-9_]*",[ \t]*\n', body))
        if not entries:
            raise Refusal("no entries in DRIVER_HARDENING_CHECKS body")
        last = entries[-1]
        indent = re.match(r"[ \t]*", body[last.start():]).group(0)
        new_body = (body[:last.end()]
                    + f'{indent}"{check_name}",\n'
                    + body[last.end():])
        text = (text[:blk_m.start("body")] + new_body
                + text[blk_m.end("body"):])
    elif kind == "staging":
        anchor = '    checks["prereg_flags"] = ('
        if text.count(anchor) != 1:
            raise Refusal("audit prereg_flags anchor not unique")
        block = ("    checks[\"staging_deliverable_present_and_true\"] = (\n"
                 f"        sc.get(\"checks\", {{}}).get({check_name!r}) is True)\n")
        text = text.replace(anchor, block + anchor, 1)
    else:
        raise Refusal(f"deliverable kind must be driver or staging, "
                      f"got {kind!r}")

    # 2. Trigger name + verdict.
    m = _one(r'"trigger": "[^"]*",', text, "audit trigger name")
    text = (text[:m.start()]
            + f'"trigger": "FORWARD_LOOK2_PREP_ADVANCE{session_gen}'
              f'_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108",'
            + text[m.end():])
    m = _one(r'"prep_verdict": "[^"]*"', text, "audit prep_verdict")
    text = (text[:m.start()]
            + f'"prep_verdict": "PREP_ADVANCE{session_gen}'
              f'_COMPLETE_NO_OUTCOME_COMPUTED"'
            + text[m.end():])

    # 3. new_tested_deliverable text (honest, agent-supplied description).
    region = re.compile(
        r'(?ms)        "new_tested_deliverable": \(.*?'
        r'\n        "new_deliverable_checks_passed":')
    replacement = (
        '        "new_tested_deliverable": (\n'
        f'            f"New tested deliverable (section 2C): {check_name} -- "\n'
        f'            + {description!r}),\n'
        '        "new_deliverable_checks_passed":')
    text, cnt = region.subn(lambda _: replacement, text, count=1)
    if cnt != 1:
        raise Refusal("audit new_tested_deliverable block not unique")

    # 4. new_deliverable_checks_passed bound to the declared check only.
    src_var = "dc" if kind == "driver" else "sc"
    region = re.compile(
        r'(?ms)        "new_deliverable_checks_passed": \(.*?\),'
        r'\n        "executed_verdict":')
    replacement = (
        '        "new_deliverable_checks_passed": (\n'
        f'            {src_var}.get("checks", {{}}).get({check_name!r})'
        ' is True),\n'
        '        "executed_verdict":')
    text, cnt = region.subn(lambda _: replacement, text, count=1)
    if cnt != 1:
        raise Refusal("audit new_deliverable_checks_passed block not unique")

    # 5. Reason narrative: generic but record-bound (live bf/fr/pc values).
    region = re.compile(
        r'(?ms)        "reason": \(.*?\),'
        r'\n        "next_required_action": audit\[')
    parts = [
        '        "reason": (\n',
        f'            f"PREP-advance-{session_gen} executed (new tested '
        f'deliverable {check_name}: " + {description!r} + f"); remainder-only probe vs latest prior "\n',
        '            f"manifest {PRIOR} ({bf.get(\'skipped_present_verified\')} sha-verified, "\n',
        '            f"{bf.get(\'failed_or_unverified\')} HEAD-probed remainder, "\n',
        '            f"{bf.get(\'downloaded_verified\')} downloaded at probe), frontier "\n',
        '            f"incomplete only in the unpublished tail ({fr.get(\'n_incomplete_symbol_days\')} "\n',
        '            f"symbol-days) + funding_missing={fr.get(\'funding_missing\')} with split "\n',
        '            f"readiness (daily={fr.get(\'daily_panel_complete\')}, "\n',
        '            f"funding_monthly={fr.get(\'funding_monthly_complete\')}), premium "\n',
        '            f"{pc.get(\'n_cells_checked\')} cells checked, {pc.get(\'n_flagged\')} flagged, "\n',
        '            f"identical-design prereg frozen pre-outcomes. No December or January "\n',
        '            f"outcome computed or read."),\n',
        '        "next_required_action": audit[',
    ]
    text, cnt = region.subn(lambda _: "".join(parts), text, count=1)
    if cnt != 1:
        raise Refusal("audit reason block not unique")

    # 6. Campaign-status prose: append this session's generation honestly.
    old = f"PREP-advance-{template_gen} complete"
    if text.count(old) != 1:
        raise Refusal(f"audit campaign_status anchor {old!r} not unique")
    text = text.replace(
        old,
        f"PREP-advance-{template_gen} complete + PREP-advance-{session_gen} "
        f"complete incl. new tested deliverable {check_name}",
        1)

    # 7. Gate-binder prose.
    region = re.compile(
        r'(?ms)        "gate_binder": \(.*?\),'
        r'\n        "next_required_action":')
    replacement = (
        '        "gate_binder": ("FCLR-VOL-FWD two-phase binder; '
        f'PREP-advance-{session_gen} keeps "\n'
        '                        "driver+staging required/content-bound in both phases "\n'
        f'                        f"and satisfies anti-churn via the new deliverable {check_name} "\n'
        '                        "(source-backed in the copied driver/staging .py, named "\n'
        '                        "honestly in this trigger). Remaining section-2C backlog: "\n'
        '                        "the next item in AGENT_HANDOFF.md section 2C, in order, "\n'
        '                        "one per zero-download session."),\n'
        '        "next_required_action":')
    text, cnt = region.subn(lambda _: replacement, text, count=1)
    if cnt != 1:
        raise Refusal("audit gate_binder block not unique")
    return text


def adapt_audit_downloads(text: str, *, description: str | None,
                            template_gen: int) -> str:
    """Rewire the copied audit to the downloads route (section 2A).

    Bottleneck removed (2026-12-14T21:xxZ refresh): the downloads route
    was the last copy-forward route still requiring hand-edits of the
    copied audit -- trigger name, prep_verdict, new_tested_deliverable,
    new_deliverable_checks_passed, reason narrative, gate_binder prose,
    and the campaign-status literal ``PREP-advance-<gen> complete`` the
    next helper hop anchors on. The handoff mandated that literal only
    for advance-10, so the advance-11+ downloads sessions had no written
    instruction and a differently-worded prose would make every later
    zero-download hop refuse mid-session. This rewires every reference
    fail-closed (exactly one anchor each), generation-general, mirroring
    ``adapt_audit_deliverable`` structurally so mixed
    downloads<->deliverable chains keep matching the same anchors.

    Anti-churn semantics are unchanged and not weakened: the gate counts
    downloads only from record-level manifest evidence (action +
    64-hex zip_sha256 + data.binance.vision URL, count equality), and
    ``new_deliverable_checks_passed`` here is bound live to
    ``downloaded_verified > 0`` plus the audit's own backfill checks --
    it can never substitute for a source-backed new check, which the
    gate still requires for the deliverable path. The description is
    intensional (declared before the probe runs): it states what the
    backfill will evidence; the counts in the generated text are live
    ``bf`` values evaluated when the audit runs, so a zero-download
    downloads-route session fails its own trigger honestly instead of
    claiming cells that did not land.
    """
    session_gen = template_gen + 1
    if description is not None and not description.strip():
        raise Refusal("downloads description must be non-empty when given")
    if description is None:
        description = ("remainder cells published since the template "
                       "probe, each evidenced record-by-record in the "
                       "backfill manifest")
    # 1. Trigger name + verdict.
    m = _one(r'"trigger": "[^"]*",', text, "audit trigger name")
    text = (text[:m.start()]
            + f'"trigger": "FORWARD_LOOK2_PREP_ADVANCE{session_gen}'
              f'_COMPLETE_DOWNLOADS_VERIFIED_EXECUTE_GATED_20270108",'
            + text[m.end():])
    m = _one(r'"prep_verdict": "[^"]*"', text, "audit prep_verdict")
    text = (text[:m.start()]
            + f'"prep_verdict": "PREP_ADVANCE{session_gen}'
              f'_COMPLETE_NO_OUTCOME_COMPUTED"'
            + text[m.end():])

    # 2. new_tested_deliverable text (record-bound live counts).
    region = re.compile(
        r'(?ms)        "new_tested_deliverable": \(.*?'
        r'\n        "new_deliverable_checks_passed":')
    replacement = (
        '        "new_tested_deliverable": (\n'
        '            f"sha-verified remainder downloads this session "\n'
        '            f"(downloaded_verified={bf.get(\'downloaded_verified\')}, "\n'
        '            f"each record DOWNLOADED_VERIFIED with 64-hex "\n'
        '            f"zip_sha256 + data.binance.vision URL in the "\n'
        '            f"backfill manifest): " + ' + repr(description) + '),\n'
        '        "new_deliverable_checks_passed":')
    text, cnt = region.subn(lambda _: replacement, text, count=1)
    if cnt != 1:
        raise Refusal("audit new_tested_deliverable block not unique")

    # 3. new_deliverable_checks_passed bound to evidenced downloads only.
    region = re.compile(
        r'(?ms)        "new_deliverable_checks_passed": \(.*?\),'
        r'\n        "executed_verdict":')
    replacement = (
        '        "new_deliverable_checks_passed": (\n'
        '            int(bf.get("downloaded_verified") or 0) > 0\n'
        '            and checks.get("backfill_counts_sum") is True\n'
        '            and checks.get("backfill_verified_vs_latest_prior") '
        'is True),\n'
        '        "executed_verdict":')
    text, cnt = region.subn(lambda _: replacement, text, count=1)
    if cnt != 1:
        raise Refusal("audit new_deliverable_checks_passed block not unique")

    # 4. Reason narrative: generic but record-bound (live bf/fr/pc values).
    region = re.compile(
        r'(?ms)        "reason": \(.*?\),'
        r'\n        "next_required_action": audit\[')
    parts = [
        '        "reason": (\n',
        f'            f"PREP-advance-{session_gen} executed (downloads route: "\n',
        '            f"{bf.get(\'downloaded_verified\')} sha-verified downloads "\n',
        '            f"this session -- " + ' + repr(description) + ' + f"; "\n',
        '            f"remainder-only probe vs latest prior "\n',
        '            f"manifest {PRIOR} ({bf.get(\'skipped_present_verified\')} sha-verified, "\n',
        '            f"{bf.get(\'failed_or_unverified\')} HEAD-probed remainder, "\n',
        '            f"{bf.get(\'downloaded_verified\')} downloaded at probe), frontier "\n',
        '            f"incomplete only in the unpublished tail ({fr.get(\'n_incomplete_symbol_days\')} "\n',
        '            f"symbol-days) + funding_missing={fr.get(\'funding_missing\')} with split "\n',
        '            f"readiness (daily={fr.get(\'daily_panel_complete\')}, "\n',
        '            f"funding_monthly={fr.get(\'funding_monthly_complete\')}), premium "\n',
        '            f"{pc.get(\'n_cells_checked\')} cells checked, {pc.get(\'n_flagged\')} flagged, "\n',
        '            f"identical-design prereg frozen pre-outcomes. No December or January "\n',
        '            f"outcome computed or read."),\n',
        '        "next_required_action": audit[',
    ]
    text, cnt = region.subn(lambda _: "".join(parts), text, count=1)
    if cnt != 1:
        raise Refusal("audit reason block not unique")

    # 5. Campaign-status prose: append this session's generation, which
    # is exactly the anchor the next helper hop (either route) requires.
    old = f"PREP-advance-{template_gen} complete"
    if text.count(old) != 1:
        raise Refusal(f"audit campaign_status anchor {old!r} not unique")
    text = text.replace(
        old,
        f"PREP-advance-{template_gen} complete + PREP-advance-{session_gen} "
        f"complete incl. sha-verified remainder downloads",
        1)

    # 6. Gate-binder prose.
    region = re.compile(
        r'(?ms)        "gate_binder": \(.*?\),'
        r'\n        "next_required_action":')
    replacement = (
        '        "gate_binder": ("FCLR-VOL-FWD two-phase binder; '
        f'PREP-advance-{session_gen} keeps "\n'
        '                        "driver+staging required/content-bound in both phases "\n'
        '                        f"and satisfies anti-churn via sha-verified remainder "\n'
        '                        f"downloads (downloaded_verified entries, each "\n'
        '                        "DOWNLOADED_VERIFIED with zip sha + URL evidence). "\n'
        '                        "Remaining section-2C backlog: "\n'
        '                        "the next item in AGENT_HANDOFF.md section 2C, in order, "\n'
        '                        "one per zero-download session."),\n'
        '        "next_required_action":')
    text, cnt = region.subn(lambda _: replacement, text, count=1)
    if cnt != 1:
        raise Refusal("audit gate_binder block not unique")
    return text


def adapt_audit(text: str, *, template_session: str, template_stamp: str,
                template_prereg_sha: str,
                deliverable_kind: str | None = None,
                deliverable_check: str | None = None,
                deliverable_description: str | None = None,
                downloads: bool = False,
                downloads_description: str | None = None) -> tuple[str, str, list[int]]:
    """PRIOR + EXPECTED_CHAIN (+output fields) + pinned look-3 block."""
    # Bottleneck removed 2026-12-20T1525Z: collapse any accumulated
    # duplicate pinned-look-3 comment blocks before the region replacement
    # (older audits carried 39 copies; they must not be copied forward).
    text = _dedupe_pinned_comment_blocks(text)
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
    # The optional leading comment run consumes any accumulated duplicate
    # comment blocks so the result has exactly one pinned block.
    region = re.compile(
        r'(?:(?:' + re.escape(_PINNED_COMMENT) + r')[\s]*)*'
        r'    _l3_path = .*?\n(?=    checks\["staging_check_matched"\])',
        re.S)
    text, cnt = region.subn(lambda _: _PINNED_BLOCK + "\n", text, count=1)
    if cnt != 1:
        raise Refusal("look-3 audit region not replaced exactly once")
    text = _dedupe_pinned_comment_blocks(text)
    md_old = ('            "md_sha256": (sha(sib("fclr_volfwd_look3_prereg_", ".md"))\n'
              '                          if sib("fclr_volfwd_look3_prereg_", ".md").is_file() else None),')
    md_new = '            "md_sha256": (sha(_l3md_path) if _l3md_path.is_file() else None),'
    if md_old in text:
        text = text.replace(md_old, md_new, 1)
    elif '"md_sha256": (sha(_l3md_path)' not in text:
        raise Refusal("look-3 md sha snippet not found in audit output block")

    # e (partial). Session-generation prose in the md header only; the
    # trigger block and campaign-status prose are rewired below when a
    # route is declared (deliverable or downloads), and stay manual only
    # in the undeclared plain route.
    text = text.replace(f"PREP-advance-{new_gen})",
                        f"PREP-advance-{new_gen + 1})", 1)
    text = _repair_campaign_status_generation(text, new_gen)
    _any_deliverable = (deliverable_kind is not None
                        or deliverable_check is not None
                        or deliverable_description is not None)
    if downloads and _any_deliverable:
        raise Refusal("--downloads and a deliverable flag are mutually "
                      "exclusive: declare one route up front")
    if downloads_description is not None and not downloads:
        raise Refusal("--downloads-description requires --downloads")
    if _any_deliverable:
        if not (deliverable_kind and deliverable_check
                and deliverable_description):
            raise Refusal("deliverable kind, check and description must "
                          "be given together")
        text = adapt_audit_deliverable(
            text, kind=deliverable_kind, check_name=deliverable_check,
            description=deliverable_description, template_gen=new_gen)
    elif downloads:
        text = adapt_audit_downloads(
            text, description=downloads_description,
            template_gen=new_gen)
    # The audit's own self key must be the newly added advance key: the
    # new prereg binds through the prior advance and skips its own new
    # advance (the new prereg sha) -- the template's stale self key would
    # otherwise force the new prereg to bind its own advance and fail
    # prereg_chain.
    _m_self = re.search(
        r'(?m)^([ \t]*)_self_key = '
        r'"prior_prep_advance_\d+_prereg_sha256"', text)
    if _m_self:
        text = (text[:_m_self.start()]
                + f'{_m_self.group(1)}_self_key = "{adv_key}"'
                + text[_m_self.end():])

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
            dry_run: bool, deliverable_kind: str | None = None,
            deliverable_check: str | None = None,
            deliverable_description: str | None = None,
            downloads: bool = False,
            downloads_description: str | None = None,
            advance: int | None = None) -> dict:
    if not _STAMP_RE.match(utc):
        raise Refusal(f"--utc must match YYYYMMDDTHHMMSSZ, got {utc!r}")
    if (deliverable_kind is None) != (deliverable_check is None) \
            or (deliverable_kind is None) != (deliverable_description is None):
        raise Refusal("deliverable kind, check and description must be "
                      "given together (or not at all)")
    _any_deliverable = (deliverable_kind is not None
                        or deliverable_check is not None
                        or deliverable_description is not None)
    if downloads and _any_deliverable:
        raise Refusal("--downloads and a deliverable flag are mutually "
                      "exclusive: declare one route up front")
    if downloads_description is not None and not downloads:
        raise Refusal("--downloads-description requires --downloads")
    if downloads_description is not None \
            and not downloads_description.strip():
        raise Refusal("downloads description must be non-empty when given")
    if deliverable_kind is not None:
        if deliverable_kind not in ("driver", "staging"):
            raise Refusal(f"deliverable kind must be driver or staging, "
                          f"got {deliverable_kind!r}")
        if not _CHECK_NAME_RE.match(deliverable_check or ""):
            raise Refusal(f"deliverable check name must match "
                          f"[a-z][a-z0-9_]*, got {deliverable_check!r}")
        if not (deliverable_description or "").strip():
            raise Refusal("deliverable description must be non-empty")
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
    template_prereg = _resolve_template_prereg(src, tstamp)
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
    if deliverable_kind == "driver" \
            and deliverable_check in driver_text:
        raise Refusal(f"deliverable check {deliverable_check!r} already "
                      f"present in template driver (baseline/redo)")
    if deliverable_kind == "staging" \
            and deliverable_check in scripts["fclr_volfwd_staging_check_"] \
            .read_text():
        raise Refusal(f"deliverable check {deliverable_check!r} already "
                      f"present in template staging script (baseline/redo)")
    if deliverable_check is not None and deliverable_check in audit_text:
        raise Refusal(f"deliverable check {deliverable_check!r} already "
                      f"mentioned in template audit (baseline/redo)")
    # Generation first (from the audit chain) so the driver edit can use it.
    _, chain = _chain_block(audit_text)
    advs = sorted({int(n) for k in chain
                   for n in _ADV_KEY_RE.findall(k)})
    if not advs:
        raise Refusal("no prior_prep_advance_N keys in template audit chain")
    adv_key = f"prior_prep_advance_{advs[-1] + 1}_prereg_sha256"
    driver_text = adapt_driver(driver_text, f"session_{utc}", adv_key)
    driver_text = _patch_advance62_block(driver_text)
    driver_text = _patch_driver_chain_resolution(driver_text)
    audit_text, adv_key, _ = adapt_audit(
        audit_text, template_session=template, template_stamp=tstamp,
        template_prereg_sha=template_sha,
        deliverable_kind=deliverable_kind,
        deliverable_check=deliverable_check,
        deliverable_description=deliverable_description,
        downloads=downloads,
        downloads_description=downloads_description)

    template_gen = advs[-1] + 1
    next_gen = template_gen + 1
    if advance is not None and advance != next_gen:
        raise Refusal(f"--advance {advance} does not match the derived next "
                      f"PREP session generation {next_gen} from the template "
                      f"chain (template generation {template_gen})")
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
    manual_todos = [
        "pip install -r requirements.txt if imports are missing",
        "run backfill -> frontier -> premium -> driver --self-test (pass 1) "
        "-> staging --self-test -> driver --build-prereg --phase PREP "
        "(preliminary) -> driver --self-test (pass 2: prereg-dependent "
        "checks such as the phase/freeze-boundary and premium-binding "
        "items go true) -> driver --build-prereg --phase PREP (final: "
        "re-binds the pass-2 driver check JSON and staging check JSON) "
        "-> audit/trigger",
    ]
    if deliverable_kind is not None:
        manual_todos.append(
            f"land the {deliverable_check!r} implementation in the copied "
            f"{deliverable_kind} .py BEFORE its self-test (helper only "
            f"rewired the audit references; it invents no rehearsal code)")
    elif downloads:
        manual_todos.append(
            "downloads route: helper rewired the audit trigger/prose to "
            "the record-bound download evidence -- verify (do not "
            "hand-edit) that it names this session's downloads; if the "
            "probe lands zero cells this session fails anti-churn by "
            "construction, so declare the downloads route only when "
            "publication is expected")
    else:
        manual_todos.append(
            "declare a route: downloads (--downloads) or zero-download "
            "(--deliverable-check / --deliverable-staging-check + "
            "--deliverable-description, then land that ONE section-2C "
            "check in the copied script); the plain route leaves the "
            "audit trigger prose manual")
    manual_todos += [
        f"after the final PREP prereg, set EXPECTED_CHAIN[{adv_key!r}] to the "
        f"NEW prereg sha256 -- the helper's copied audit placeholder is the "
        f"template prereg sha {template_sha}; then rerun the audit/trigger",
        "rewrite AGENT_HANDOFF.md LAST, then pass "
        "scripts/check_handoff_heavywork_gate.py",
    ]
    plan = {
        "template_session": template,
        "new_session": dest.name,
        "advance": next_gen,
        "advance_key": adv_key,
        "template_prereg_sha256": template_sha,
        "pinned_look3_sidecar_session": PINNED_LOOK3_SESSION,
        "pinned_look3_template_session": PINNED_LOOK3_TEMPLATE_SESSION,
        "deliverable_kind": deliverable_kind,
        "deliverable_check": deliverable_check,
        "downloads_route": bool(downloads),
        "downloads_description": downloads_description,
        "files": sorted(_new_script_name(p.name, utc)
                        for p in scripts.values()),
        "dry_run": dry_run,
        "manual_todos": manual_todos,
    }
    if dry_run:
        return plan
    dest.mkdir(parents=False)
    try:
        for path in scripts.values():
            new_name = _new_script_name(path.name, utc)
            if new_name == path.name:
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
    ap.add_argument("--advance", type=int, default=None,
                    help="assert the derived PREP advance generation "
                         "(template max advance + 1); fail-closed on mismatch")
    ap.add_argument("--template-session", default=None,
                    help="template session_<UTC> (default: latest on disk)")
    ap.add_argument("--dest-root", default=str(RS),
                    help="research_state dir to create session_<UTC> under")
    grp = ap.add_mutually_exclusive_group()
    grp.add_argument("--deliverable-check", default=None,
                     help="NEW driver check name this session will land "
                          "(section-2C zero-download route); rewires the "
                          "copied audit trigger/hardening references")
    grp.add_argument("--deliverable-staging-check", default=None,
                     help="NEW staging check name this session will land "
                          "(section-2C zero-download route)")
    ap.add_argument("--deliverable-description", default=None,
                    help="honest one-line description of the deliverable "
                         "check above (required with either check flag)")
    ap.add_argument("--downloads", action="store_true",
                    help="downloads route (section 2A): anti-churn via "
                         "sha-verified remainder downloads; rewires the "
                         "copied audit trigger/prose to the record-bound "
                         "download evidence. Mutually exclusive with the "
                         "deliverable flags")
    ap.add_argument("--downloads-description", default=None,
                    help="honest one-line description of the cells this "
                         "session's probe is expected to land (optional; "
                         "requires --downloads; counts in the rewired "
                         "audit text are bound live to the manifest)")
    ap.add_argument("--dry-run", action="store_true",
                    help="validate and print the plan; write nothing")
    args = ap.parse_args(argv)
    kind = ("driver" if args.deliverable_check
            else "staging" if args.deliverable_staging_check else None)
    check = args.deliverable_check or args.deliverable_staging_check
    try:
        plan = prepare(utc=args.utc, template=args.template_session,
                       dest_root=Path(args.dest_root), dry_run=args.dry_run,
                       deliverable_kind=kind, deliverable_check=check,
                       deliverable_description=args.deliverable_description,
                       downloads=args.downloads,
                       downloads_description=args.downloads_description,
                       advance=args.advance)
    except (Refusal, OSError, ValueError) as exc:
        print(json.dumps({"refused": True,
                          "reason": f"{type(exc).__name__}: {exc}"}, indent=1))
        return 1
    print(json.dumps(plan, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

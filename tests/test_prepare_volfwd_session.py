#!/usr/bin/env python3
"""Tests for scripts/prepare_volfwd_session.py (copy-forward bottleneck).

The helper mechanises the exact edits every PREP-advance copy-forward needs:
driver ``_advance_keys`` entry, audit ``PRIOR``/``EXPECTED_CHAIN`` (+ output
enumeration), and the pinned look-3 audit block bound to the frozen
advance-9 sidecar. Fixtures are copies of the real advance-9 session scripts
(read-only on the repo) staged under a temp research_state root, so no real
session directory is ever created by these tests. No network, no outcomes.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
from prepare_volfwd_session import (  # noqa: E402
    Refusal,
    SCRIPT_PREFIXES,
    latest_template_session,
    prepare,
)

TEMPLATE = "session_20261214T080559Z"
TSTAMP = "20261214T080559Z"
NEW_UTC = "20261215T120000Z"
TEMPLATE_PREREG_SHA = (
    "3f7df800b444c496cebdcaffdc8fda79d355df95f566fe8f607a402dc3ac8a00")


def _stage_template(tmp_path: Path) -> Path:
    """Copy the real advance-9 scripts + prereg into a temp research_state."""
    rs = tmp_path / "research_state"
    src = REPO / "research_state" / TEMPLATE
    dst = rs / TEMPLATE
    dst.mkdir(parents=True)
    for prefix in SCRIPT_PREFIXES:
        hits = sorted(src.glob(f"{prefix}*.py"))
        assert len(hits) == 1, prefix
        shutil.copyfile(hits[0], dst / hits[0].name)
    shutil.copyfile(src / f"fclr_volfwd_prereg_{TSTAMP}.json",
                    dst / f"fclr_volfwd_prereg_{TSTAMP}.json")
    return rs


def _read(session_dir: Path, prefix: str) -> str:
    hits = sorted(session_dir.glob(f"{prefix}*.py"))
    assert len(hits) == 1
    return hits[0].read_text()


def test_latest_template_picks_newest_with_prereg(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    assert latest_template_session(rs) == TEMPLATE


def test_dry_run_writes_nothing(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    plan = prepare(utc=NEW_UTC, template=None, dest_root=rs, dry_run=True)
    assert plan["advance_key"] == "prior_prep_advance_9_prereg_sha256"
    assert plan["template_prereg_sha256"] == TEMPLATE_PREREG_SHA
    assert not (rs / f"session_{NEW_UTC}").exists()


def test_prepare_copies_only_renamed_scripts(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs, dry_run=False)
    dest = rs / f"session_{NEW_UTC}"
    names = sorted(p.name for p in dest.iterdir())
    assert len(names) == 8
    assert all(n.endswith(".py") and NEW_UTC in n for n in names)
    assert not list(dest.glob("*.json")) and not list(dest.glob("*.md"))
    for path in dest.glob("*.py"):
        compile(path.read_text(), path.name, "exec")
    # Untouched stage scripts are byte-identical to the template copies.
    src = REPO / "research_state" / TEMPLATE
    for prefix in SCRIPT_PREFIXES:
        if prefix in ("fclr_volfwd_execute_driver_",
                      "fclr_volfwd_evidence_audit_"):
            continue
        old = next(src.glob(f"{prefix}*.py"))
        assert (dest / old.name.replace(TSTAMP, NEW_UTC)).read_bytes() \
            == old.read_bytes(), prefix


def test_driver_and_audit_mechanical_edits(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs, dry_run=False)
    dest = rs / f"session_{NEW_UTC}"

    driver = _read(dest, "fclr_volfwd_execute_driver_")
    assert (f'"{TEMPLATE}": "prior_prep_advance_9_prereg_sha256",') in driver

    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    assert re.search(rf'(?m)^PRIOR = "{TEMPLATE}"$', audit)
    assert (f'"prior_prep_advance_9_prereg_sha256": '
            f'"{TEMPLATE_PREREG_SHA}"') in audit
    assert (f'"prior_session_prereg_sha256": '
            f'"{TEMPLATE_PREREG_SHA}"') in audit
    assert f'"prior_session_id": "{TEMPLATE}"' in audit
    # Output enumeration backfilled: advance_6/7 (missing in the template)
    # and the new advance_9 now all appear as EXPECTED_CHAIN-sourced fields.
    for n in (6, 7, 9):
        assert (f'"prior_prep_advance_{n}_prereg_sha256": '
                f'EXPECTED_CHAIN["prior_prep_advance_{n}_prereg_sha256"]') \
            in audit, n
    # Pinned look-3 block: advance-9 sidecar by absolute repo path,
    # re-derived from the advance-8 template with advance-9 session/stamp;
    # no own-stamp sib() resolution and no temp-freeze campaign equality.
    assert '"session_20261214T080559Z"' in audit
    assert "fclr_volfwd_look3_prereg_20261214T080559Z.json" in audit
    assert 'session_id="session_20261214T080559Z"' in audit
    assert 'campaign_stamp="20261214T080559Z"' in audit
    assert '_l3md_path' in audit
    assert 'sib("fclr_volfwd_look3_prereg_"' not in audit
    assert 'dc.get("look3_prereg_freeze", {}).get("campaign_id")' not in audit
    assert "PREP-advance-10)" in audit  # md header generation bumped


def test_refusals_write_nothing(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    dest = rs / f"session_{NEW_UTC}"
    with pytest.raises(Refusal):
        prepare(utc="20261214T080559Z", template=TEMPLATE,
                dest_root=rs, dry_run=False)  # not after template stamp
    with pytest.raises(Refusal):
        prepare(utc="./etc", template=TEMPLATE, dest_root=rs, dry_run=False)
    dest.mkdir()
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs, dry_run=False)
    assert list(dest.iterdir()) == []  # pre-existing dir untouched


def test_missing_driver_anchor_refuses(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    driver = next((rs / TEMPLATE).glob("fclr_volfwd_execute_driver_*.py"))
    text = driver.read_text()
    text = re.sub(r'(?m)^[ \t]*"session_\d{8}T\d{6}Z": '
                  r'"prior_prep_advance_\d+_prereg_sha256",\n', "", text)
    driver.write_text(text)
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs, dry_run=False)
    assert not (rs / f"session_{NEW_UTC}").exists()

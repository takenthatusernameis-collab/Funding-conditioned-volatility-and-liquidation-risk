#!/usr/bin/env python3
"""Tests for scripts/prepare_volfwd_session.py (copy-forward bottleneck).

The helper mechanises the exact edits every PREP-advance copy-forward needs:
driver ``_advance_keys`` entry, audit ``PRIOR``/``EXPECTED_CHAIN`` (+ output
enumeration), and the pinned look-3 audit block bound to the frozen
advance-9 sidecar. Fixtures are copies of the real advance-68 session scripts; look-3 remains pinned to the advance-9 sidecar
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

TEMPLATE = "session_20261224T081200Z"
TSTAMP = "20261224T081200Z"
NEW_UTC = "20261225T120000Z"
TEMPLATE_PREREG_SHA = (
    "fa19cbadccbe5a4b7396dff65132da64c35784d09ebddc5eeaf0747f2ff74bcc")


def _stage_template(tmp_path: Path) -> Path:
    """Copy the real advance-68 scripts + prereg (look-3 pinned to advance-9) into a temp research_state."""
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
    assert plan["advance_key"] == "prior_prep_advance_68_prereg_sha256"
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
    assert (f'"{TEMPLATE}": "prior_prep_advance_68_prereg_sha256",') in driver

    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    assert re.search(rf'(?m)^PRIOR = "{TEMPLATE}"$', audit)
    assert (f'"prior_prep_advance_68_prereg_sha256": '
            f'"{TEMPLATE_PREREG_SHA}"') in audit
    assert (f'"prior_session_prereg_sha256": '
            f'"{TEMPLATE_PREREG_SHA}"') in audit
    assert f'"prior_session_id": "{TEMPLATE}"' in audit
    # Output enumeration backfilled: advance_6/7 (missing in the template)
    # and the new advance_68 now all appear as EXPECTED_CHAIN-sourced fields.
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
    # PREP-advance-69 regression: skeleton stamps derived_in_session with
    # the deriving (copying) session, so the pinned re-derivation must
    # normalise exactly that stamp (and assert the sidecar's own value)
    # or every post-advance-9 audit fails look3..._live_rederived.
    assert '_l3_rederived["derived_in_session"] = ' \
           '"session_20261214T080559Z"' in audit
    assert '_l3.get("derived_in_session") == "session_20261214T080559Z"' \
        in audit
    assert '_l3md_path' in audit
    assert 'sib("fclr_volfwd_look3_prereg_"' not in audit
    assert 'dc.get("look3_prereg_freeze", {}).get("campaign_id")' not in audit
    assert "PREP-advance-69)" in audit  # md header generation bumped


def test_legacy_filename_suffix_template(tmp_path: Path) -> None:
    # Bottleneck lock (2026-12-28T16:34Z): the genuine 201000Z baseline
    # carries legacy 110000Z filename suffixes (preren and stage scripts are
    # not named with the session stamp). The helper must still resolve the
    # unique preren and rename the scripts to the new stamp, instead of
    # refusing with "template prereg missing" / "cannot rename".
    rs = tmp_path / "research_state"
    src = REPO / "research_state" / TEMPLATE
    dst = rs / TEMPLATE
    dst.mkdir(parents=True)
    legacy = "20261224T090000Z"
    for prefix in SCRIPT_PREFIXES:
        hits = sorted(src.glob(f"{prefix}*.py"))
        assert len(hits) == 1, prefix
        old = hits[0].name
        new = old.replace(TSTAMP, legacy)
        assert new != old
        shutil.copyfile(hits[0], dst / new)
    shutil.copyfile(src / f"fclr_volfwd_prereg_{TSTAMP}.json",
                    dst / f"fclr_volfwd_prereg_{legacy}.json")
    assert not (dst / f"fclr_volfwd_prereg_{TSTAMP}.json").exists()

    plan = prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                  dry_run=False, deliverable_kind="driver",
                  deliverable_check=DRIVER_CHECK,
                  deliverable_description=DESC)
    assert plan["template_session"] == TEMPLATE
    assert plan["template_prereg_sha256"] == TEMPLATE_PREREG_SHA
    assert plan["advance_key"] == "prior_prep_advance_68_prereg_sha256"
    dest = rs / f"session_{NEW_UTC}"
    names = sorted(p.name for p in dest.iterdir())
    assert len(names) == 8
    assert all(NEW_UTC in n for n in names)
    assert not list(dest.glob("*.json")) and not list(dest.glob("*.md"))
    for path in dest.glob("*.py"):
        compile(path.read_text(), path.name, "exec")
    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    assert DRIVER_CHECK in audit
    driver = _read(dest, "fclr_volfwd_execute_driver_")
    assert DRIVER_CHECK not in driver  # helper invents no implementation


def test_refusals_write_nothing(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    dest = rs / f"session_{NEW_UTC}"
    with pytest.raises(Refusal):
        prepare(utc="20261224T081200Z", template=TEMPLATE,
                dest_root=rs, dry_run=False)  # not after template stamp
    with pytest.raises(Refusal):
        prepare(utc="./etc", template=TEMPLATE, dest_root=rs, dry_run=False)
    dest.mkdir()
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs, dry_run=False)
    assert list(dest.iterdir()) == []  # pre-existing dir untouched


def test_advance_flag_asserts_derived_generation(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    plan = prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                   dry_run=True, advance=69)
    assert plan["advance"] == 69
    assert plan["advance_key"] == "prior_prep_advance_68_prereg_sha256"
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                dry_run=True, advance=70)
    assert not (rs / f"session_{NEW_UTC}").exists()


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


DRIVER_CHECK = "prep_advance68_chain_link_and_gate_baseline_ratchet"
STAGING_CHECK = "prep_advance68_staging_chain_link_and_gate_baseline_ratchet"
DESC = "complete-panel staged-recompute execution rehearsal (test)"


def test_deliverable_driver_rewires_audit_trigger(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    plan = prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                   dry_run=False, deliverable_kind="driver",
                   deliverable_check=DRIVER_CHECK,
                   deliverable_description=DESC)
    assert plan["deliverable_kind"] == "driver"
    assert plan["deliverable_check"] == DRIVER_CHECK
    dest = rs / f"session_{NEW_UTC}"
    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    compile(audit, "audit", "exec")
    # Hardening tuple gains exactly the declared check.
    blk = re.search(r"(?ms)^DRIVER_HARDENING_CHECKS = \(\n(.*?)^\)$",
                    audit).group(1)
    assert f'"{DRIVER_CHECK}"' in blk
    # Trigger block re-bound to the declared check, never the baseline one.
    assert ('"trigger": "FORWARD_LOOK2_PREP_ADVANCE69_COMPLETE_'
            'NEW_DELIVERABLE_EXECUTE_GATED_20270108"') in audit
    assert '"prep_verdict": "PREP_ADVANCE69_COMPLETE_NO_OUTCOME_COMPUTED"' \
        in audit
    assert DRIVER_CHECK in audit and DESC in audit
    assert (f'dc.get("checks", {{}}).get(\'{DRIVER_CHECK}\') is True') \
        in audit
    assert "look3_scaffold_prereg_frozen_pre_outcomes\") is True\n            and checks.get" not in audit
    assert "PREP-advance-69 executed (new tested deliverable" in audit
    assert (f"PREP-advance-69 complete incl. new tested deliverable "
            f"{DRIVER_CHECK}") in audit
    assert f"via the new deliverable {DRIVER_CHECK} " in audit
    # The helper invents no rehearsal code: the copied driver itself must
    # still lack the check until the agent lands it before --self-test.
    driver = _read(dest, "fclr_volfwd_execute_driver_")
    assert DRIVER_CHECK not in driver


def test_deliverable_staging_rewires_audit_trigger(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs, dry_run=False,
            deliverable_kind="staging", deliverable_check=STAGING_CHECK,
            deliverable_description=DESC)
    dest = rs / f"session_{NEW_UTC}"
    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    compile(audit, "audit", "exec")
    assert ('checks["staging_deliverable_present_and_true"] = (') in audit
    assert (f'sc.get("checks", {{}}).get(\'{STAGING_CHECK}\') is True') \
        in audit
    # A staging check must not pollute the driver hardening tuple.
    blk = re.search(r"(?ms)^DRIVER_HARDENING_CHECKS = \(\n(.*?)^\)$",
                    audit).group(1)
    assert STAGING_CHECK not in blk
    staging = _read(dest, "fclr_volfwd_staging_check_")
    assert STAGING_CHECK not in staging  # no invented implementation


def test_deliverable_two_hop_chain(tmp_path: Path) -> None:
    # Bottleneck lock (2026-12-14): the section-2C backlog needs successive
    # zero-download sessions (items 2,3,4 driver hops then item 5 staging),
    # so the helper must work when its template is itself a §2C-adapted
    # session -- previously only the single hop from advance-68 was tested,
    # and a hop-2 anchor break would only surface mid-session in December.
    import hashlib

    rs = _stage_template(tmp_path)
    prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
            dry_run=False, deliverable_kind="driver",
            deliverable_check=DRIVER_CHECK,
            deliverable_description=DESC)
    hop1 = rs / f"session_{NEW_UTC}"
    # In a real session the driver --build-prereg writes this prereg; the
    # helper only needs the file present (its sha binds the hop-2 chain).
    prereg_bytes = b'{"hop": 1}'
    (hop1 / f"fclr_volfwd_prereg_{NEW_UTC}.json").write_bytes(prereg_bytes)
    hop1_sha = hashlib.sha256(prereg_bytes).hexdigest()
    # The agent lands hop-1's check implementation in the copied driver
    # before its self-test; simulate that landing (name present in driver)
    # so hop 2 sees a realistic §2C-adapted, implementation-carrying template.
    driver1 = _read(hop1, "fclr_volfwd_execute_driver_")
    driver1_path = next(hop1.glob("fclr_volfwd_execute_driver_*.py"))
    driver1_path.write_text(
        driver1 + f"\n# landed rehearsal: {DRIVER_CHECK} = True\n")

    hop2_utc = "20261226T120000Z"
    plan = prepare(utc=hop2_utc, template=None, dest_root=rs,
                   dry_run=False, deliverable_kind="staging",
                   deliverable_check=STAGING_CHECK,
                   deliverable_description=DESC)
    assert plan["template_session"] == f"session_{NEW_UTC}"
    assert plan["advance_key"] == "prior_prep_advance_69_prereg_sha256"
    dest = rs / f"session_{hop2_utc}"
    for path in dest.glob("*.py"):
        compile(path.read_text(), path.name, "exec")
    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    # Chain advanced exactly one generation from the hop-1 prereg.
    assert (f'"prior_prep_advance_69_prereg_sha256": "{hop1_sha}"') in audit
    assert (f'"prior_prep_advance_69_prereg_sha256": '
            f'EXPECTED_CHAIN["prior_prep_advance_69_prereg_sha256"]') in audit
    assert f'PRIOR = "session_{NEW_UTC}"' in audit
    # Hop-1 driver deliverable retained in the hardening tuple; hop-2
    # staging deliverable bound separately, trigger now names advance-70.
    blk = re.search(r"(?ms)^DRIVER_HARDENING_CHECKS = \(\n(.*?)^\)$",
                    audit).group(1)
    assert f'"{DRIVER_CHECK}"' in blk
    assert STAGING_CHECK not in blk
    assert ('checks["staging_deliverable_present_and_true"] = (') in audit
    assert (f'sc.get("checks", {{}}).get(\'{STAGING_CHECK}\') is True') \
        in audit
    assert ('"trigger": "FORWARD_LOOK2_PREP_ADVANCE70_COMPLETE_'
            'NEW_DELIVERABLE_EXECUTE_GATED_20270108"') in audit
    assert (f"PREP-advance-70 complete incl. new tested deliverable "
            f"{STAGING_CHECK}") in audit


def test_deliverable_full_backlog_chain(tmp_path: Path) -> None:
    # Bottleneck lock (2026-12-14T10:08Z): the two-hop test above covers a
    # single driver->staging switch, but the section-2C backlog is seven
    # successive zero-download sessions (items 2,3,4 driver; 5 staging;
    # 6,7 driver; 8 staging) whose templates are themselves section-2C
    # adapted. Consecutive driver->driver hops (items 2->3->4 and 6->7)
    # were untested, so a hop-3+ anchor break would only surface
    # mid-session in December, burning a session on helper repair instead
    # of rehearsal work. Lock the exact named backlog sequence end-to-end:
    # every hop compile-clean, advance keys advancing 69..75, driver checks
    # accumulating in the hardening tuple, each hop's own check bound in
    # its copied audit.
    import hashlib

    backlog = [
        ("20261225T120000Z", "driver",
         DRIVER_CHECK),
        ("20261226T120000Z", "driver",
         "prep_advance69_execute_adapted_audit_rehearsal_all_checks_match"),
        ("20261227T120000Z", "driver",
         "prep_advance70_backfill_corrupt_zip_quarantines_and_resume_idempotent"),
        ("20261228T120000Z", "staging",
         "prep_advance71_look3_staging_placeholders_fail_closed"),
        ("20261229T120000Z", "driver",
         "prep_advance72_cli_preflight_refuses_before_execute_gate_date"),
        ("20261230T120000Z", "driver",
         "prep_advance73_cli_frontier_funding_monthly_landing_flips_readiness"),
        ("20261231T120000Z", "staging",
         "prep_advance74_look3_staging_refuses_before_20270208_boundary"),
    ]
    rs = _stage_template(tmp_path)
    template = TEMPLATE
    for i, (utc, kind, check) in enumerate(backlog):
        plan = prepare(utc=utc, template=template, dest_root=rs,
                       dry_run=False, deliverable_kind=kind,
                       deliverable_check=check,
                       deliverable_description=f"backlog item {i + 2} (test)")
        assert plan["advance_key"] == \
            f"prior_prep_advance_{68 + i}_prereg_sha256"
        dest = rs / f"session_{utc}"
        for path in dest.glob("*.py"):
            compile(path.read_text(), path.name, "exec")
        audit = _read(dest, "fclr_volfwd_evidence_audit_")
        assert check in audit, check
        # Driver checks landed so far must all survive in the hardening
        # tuple (later hops must not drop earlier deliverables).
        blk = re.search(r"(?ms)^DRIVER_HARDENING_CHECKS = \(\n(.*?)^\)$",
                        audit).group(1)
        for _, k2, c2 in backlog[:i + 1]:
            if k2 == "driver":
                assert f'"{c2}"' in blk, c2
        # Simulate the real session: prereg freeze + landed check code.
        prereg = b'{"hop": "' + utc.encode() + b'"}'
        (dest / f"fclr_volfwd_prereg_{utc}.json").write_bytes(prereg)
        pref = ("fclr_volfwd_execute_driver_" if kind == "driver"
                else "fclr_volfwd_staging_check_")
        landed = next(dest.glob(f"{pref}*.py"))
        landed.write_text(landed.read_text()
                          + f"\n# landed rehearsal: {check} = True\n")
        template = None  # latest-on-disk autodetect, as in real sessions
    # Final hop bound its own staging check and chain sha.
    last_utc = backlog[-1][0]
    audit = _read(rs / f"session_{last_utc}", "fclr_volfwd_evidence_audit_")
    prev_utc = backlog[-2][0]
    prev_sha = hashlib.sha256(
        b'{"hop": "' + prev_utc.encode() + b'"}').hexdigest()
    assert (f'"prior_prep_advance_74_prereg_sha256": "{prev_sha}"') in audit


def test_deliverable_dry_run_writes_nothing(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    plan = prepare(utc=NEW_UTC, template=None, dest_root=rs, dry_run=True,
                   deliverable_kind="driver",
                   deliverable_check=DRIVER_CHECK,
                   deliverable_description=DESC)
    assert plan["deliverable_check"] == DRIVER_CHECK
    assert not (rs / f"session_{NEW_UTC}").exists()


def test_deliverable_refusals_write_nothing(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    dest = rs / f"session_{NEW_UTC}"
    # Baseline/redo: name already live in the template driver.
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                dry_run=False, deliverable_kind="driver",
                deliverable_check="look3_scaffold_validates",
                deliverable_description=DESC)
    # Incomplete declaration: description missing.
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                dry_run=False, deliverable_kind="driver",
                deliverable_check=DRIVER_CHECK,
                deliverable_description=None)
    # Bad kind / bad check-name shape.
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                dry_run=False, deliverable_kind="both",
                deliverable_check=DRIVER_CHECK,
                deliverable_description=DESC)
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                dry_run=False, deliverable_kind="driver",
                deliverable_check="Bad-Name",
                deliverable_description=DESC)
    assert not dest.exists()


DL_DESC = "remainder cells published since the template probe (test)"


def test_downloads_rewires_audit_trigger(tmp_path: Path) -> None:
    # Bottleneck lock (2026-12-14T21:xxZ): the downloads route previously
    # required hand-editing the copied audit's trigger/verdict/
    # new_tested_deliverable/reason/gate_binder/campaign-status prose,
    # with the handoff mandating the literal PREP-advance-69 anchor only
    # for that one generation -- advance-70+ downloads hops were
    # unwritten and a wording drift would refuse every later hop
    # mid-session. The helper now rewires it generation-general, bound
    # live to the manifest counts, mirroring the deliverable rewiring.
    rs = _stage_template(tmp_path)
    plan = prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                   dry_run=False, downloads=True,
                   downloads_description=DL_DESC)
    assert plan["downloads_route"] is True
    assert plan["downloads_description"] == DL_DESC
    assert plan["deliverable_kind"] is None
    dest = rs / f"session_{NEW_UTC}"
    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    compile(audit, "audit", "exec")
    assert ('"trigger": "FORWARD_LOOK2_PREP_ADVANCE69_COMPLETE_'
            'DOWNLOADS_VERIFIED_EXECUTE_GATED_20270108"') in audit
    assert '"prep_verdict": "PREP_ADVANCE69_COMPLETE_NO_OUTCOME_COMPUTED"' \
        in audit
    assert "downloaded_verified" in audit and DL_DESC in audit
    # Bound to evidenced downloads + the audit's own backfill checks,
    # never to a baseline check name.
    assert 'int(bf.get("downloaded_verified") or 0) > 0' in audit
    assert 'checks.get("backfill_counts_sum") is True' in audit
    assert "look3_scaffold_prereg_frozen_pre_outcomes\") is True\n            and checks.get" not in audit
    assert "PREP-advance-68 complete + PREP-advance-69 complete incl. " \
           "sha-verified remainder downloads" in audit
    assert "PREP-advance-69 executed (downloads route:" in audit
    assert "PREP-advance-69 keeps" in audit
    # No hardening-tuple pollution: downloads invents no check.
    blk = re.search(r"(?ms)^DRIVER_HARDENING_CHECKS = \(\n(.*?)^\)$",
                    audit).group(1)
    assert "download" not in blk


def test_downloads_two_hop_chain(tmp_path: Path) -> None:
    # Successive downloads hops (advance-10 -> advance-11): the exact
    # generation-generalisation the old advance-10-only literal mandate
    # left unwritten. Hop 2 must anchor on hop 1's appended prose.
    import hashlib

    rs = _stage_template(tmp_path)
    prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
            dry_run=False, downloads=True, downloads_description=DL_DESC)
    hop1 = rs / f"session_{NEW_UTC}"
    (hop1 / f"fclr_volfwd_prereg_{NEW_UTC}.json").write_bytes(b'{"hop": 1}')
    hop2_utc = "20261226T120000Z"
    plan = prepare(utc=hop2_utc, template=None, dest_root=rs,
                   dry_run=False, downloads=True,
                   downloads_description=DL_DESC)
    assert plan["advance_key"] == "prior_prep_advance_69_prereg_sha256"
    dest = rs / f"session_{hop2_utc}"
    for path in dest.glob("*.py"):
        compile(path.read_text(), path.name, "exec")
    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    assert ('"trigger": "FORWARD_LOOK2_PREP_ADVANCE70_COMPLETE_'
            'DOWNLOADS_VERIFIED_EXECUTE_GATED_20270108"') in audit
    assert ("PREP-advance-69 complete + PREP-advance-70 complete incl. "
            "sha-verified remainder downloads") in audit
    hop1_sha = hashlib.sha256(b'{"hop": 1}').hexdigest()
    assert (f'"prior_prep_advance_69_prereg_sha256": "{hop1_sha}"') in audit


def test_downloads_after_deliverable_hop(tmp_path: Path) -> None:
    # Mixed chain: a section-2C driver hop (advance-10) followed by a
    # downloads hop (advance-11) -- December sessions alternate routes,
    # so the downloads anchors must match deliverable-generated prose
    # and the landed hardening check must survive untouched.
    rs = _stage_template(tmp_path)
    prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
            dry_run=False, deliverable_kind="driver",
            deliverable_check=DRIVER_CHECK,
            deliverable_description=DESC)
    hop1 = rs / f"session_{NEW_UTC}"
    (hop1 / f"fclr_volfwd_prereg_{NEW_UTC}.json").write_bytes(b'{"hop": 1}')
    driver1_path = next(hop1.glob("fclr_volfwd_execute_driver_*.py"))
    driver1_path.write_text(
        driver1_path.read_text()
        + f"\n# landed rehearsal: {DRIVER_CHECK} = True\n")
    hop2_utc = "20261226T120000Z"
    prepare(utc=hop2_utc, template=None, dest_root=rs,
            dry_run=False, downloads=True, downloads_description=DL_DESC)
    dest = rs / f"session_{hop2_utc}"
    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    compile(audit, "audit", "exec")
    assert ('"trigger": "FORWARD_LOOK2_PREP_ADVANCE70_COMPLETE_'
            'DOWNLOADS_VERIFIED_EXECUTE_GATED_20270108"') in audit
    assert (f"PREP-advance-69 complete + PREP-advance-70 complete incl. "
            f"sha-verified remainder downloads") in audit
    assert f"incl. new tested deliverable {DRIVER_CHECK}" in audit
    blk = re.search(r"(?ms)^DRIVER_HARDENING_CHECKS = \(\n(.*?)^\)$",
                    audit).group(1)
    assert f'"{DRIVER_CHECK}"' in blk


def test_downloads_refusals_write_nothing(tmp_path: Path) -> None:
    rs = _stage_template(tmp_path)
    dest = rs / f"session_{NEW_UTC}"
    # Downloads + deliverable: route must be declared exactly once.
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                dry_run=False, downloads=True,
                downloads_description=DL_DESC,
                deliverable_kind="driver",
                deliverable_check=DRIVER_CHECK,
                deliverable_description=DESC)
    # Description without the downloads flag.
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                dry_run=False, downloads_description=DL_DESC)
    # Empty/blank description.
    with pytest.raises(Refusal):
        prepare(utc=NEW_UTC, template=TEMPLATE, dest_root=rs,
                dry_run=False, downloads=True, downloads_description="  ")
    assert not dest.exists()
    # Dry-run downloads route writes nothing either.
    plan = prepare(utc=NEW_UTC, template=None, dest_root=rs, dry_run=True,
                   downloads=True, downloads_description=DL_DESC)
    assert plan["downloads_route"] is True
    assert not dest.exists()


LATEST_TEMPLATE = "session_20261217T091916Z"
LATEST_TSTAMP = "20261217T091916Z"
LATEST_DELIVERABLE = "execute_look2_end_to_end_rehearsal_all_checks_match"


def _stage_latest_template(tmp_path: Path) -> Path:
    rs = tmp_path / "research_state"
    src = REPO / "research_state" / LATEST_TEMPLATE
    dst = rs / LATEST_TEMPLATE
    dst.mkdir(parents=True)
    for prefix in SCRIPT_PREFIXES:
        hits = sorted(src.glob(f"{prefix}*.py"))
        assert len(hits) == 1, prefix
        shutil.copyfile(hits[0], dst / hits[0].name)
    shutil.copyfile(src / f"fclr_volfwd_prereg_{LATEST_TSTAMP}.json",
                    dst / f"fclr_volfwd_prereg_{LATEST_TSTAMP}.json")
    return rs


def test_latest_template_stale_campaign_status_anchor_is_repaired(
        tmp_path: Path) -> None:
    # Bottleneck lock (2026-12-17): the latest template's plain-route audit
    # has the md header at PREP-advance-24 but the campaign_status prose at
    # 23, so the first route-flagged hop used to refuse
    # ("campaign_status anchor ... not unique"). The helper must repair the
    # missing generation and append the new one instead.
    rs = _stage_latest_template(tmp_path)
    plan = prepare(utc="20261217T150000Z", template=LATEST_TEMPLATE,
                   dest_root=rs, dry_run=False, deliverable_kind="driver",
                   deliverable_check=LATEST_DELIVERABLE,
                   deliverable_description="synthetic end-to-end EXECUTE rehearsal (test)")
    assert plan["advance_key"] == "prior_prep_advance_24_prereg_sha256"
    dest = rs / "session_20261217T150000Z"
    audit = _read(dest, "fclr_volfwd_evidence_audit_")
    compile(audit, "audit", "exec")
    assert "PREP-advance-24 complete + PREP-advance-25 complete" in audit
    assert f'"{LATEST_DELIVERABLE}"' in audit
    assert f"dc.get(\"checks\", {{}}).get('{LATEST_DELIVERABLE}') is True" in audit
    # The helper still invents no implementation: the copied driver lacks
    # the new check until the session lands it before --self-test.
    driver = _read(dest, "fclr_volfwd_execute_driver_")
    assert LATEST_DELIVERABLE not in driver

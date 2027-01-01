#!/usr/bin/env python3
"""Mandatory current-item obligation gate for the durable handoff.

Fails closed unless AGENT_HANDOFF.md records the CURRENT ITEM as LANDED or
explicitly ESCALATED with a named blocker. This closes the documented
heavywork-gate blind spot where the grandfathered baseline session can keep
the heavywork gate green while the current mandatory item is unlanded. It is
a separate, cheap, read-only check; it does not replace the heavywork or
campaign gates, which must also be green.

Exit 0 = current item LANDED or ESCALATED with a named blocker.
Exit 1 = current item NOT STARTED / IN PROGRESS / not recorded / escalation
without a named blocker.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_HANDOFF = REPO / "AGENT_HANDOFF.md"

_ITEM_RE = re.compile(
    r"CURRENT ITEM:\s*(\d+)\s*/\s*PREP-advance-(\d+)\s*[—-]\s*"
    r"(NOT STARTED|IN PROGRESS|LANDED|ESCALATED)\b",
    re.IGNORECASE,
)
_ESCALATION_RE = re.compile(
    r"CURRENT_ITEM_ESCALATION:\s*(.+?)(?:\n|$)", re.IGNORECASE
)
_CHECK_RE = re.compile(
    r"prep_advance(\d+)_chain_link_and_gate_baseline_ratchet"
)


def expected_check(text: str, start: int) -> int | None:
    """Deliverable check number named in the current-item paragraph."""
    tail = text[start:]
    m = _CHECK_RE.search(tail)
    return int(m.group(1)) if m else None


def evaluate(handoff: Path) -> dict:
    text = handoff.read_text(encoding="utf-8", errors="ignore")
    matches = list(_ITEM_RE.finditer(text))
    if not matches:
        return {
            "pass": False,
            "reason_code": "CURRENT_ITEM_NOT_RECORDED",
            "failures": [
                "AGENT_HANDOFF.md has no parseable CURRENT ITEM line; "
                "record the current item and its status."
            ],
        }
    item = int(matches[0].group(1))
    advance = int(matches[0].group(2))
    check_no = expected_check(text, matches[0].end())
    status = matches[0].group(3).upper()
    if status in ("LANDED", "ESCALATED"):
        if status == "ESCALATED":
            m = _ESCALATION_RE.search(text)
            blocker = m.group(1).strip() if m else ""
            if not blocker:
                return {
                    "pass": False,
                    "reason_code": "ESCALATION_WITHOUT_BLOCKER",
                    "item": item,
                    "advance": advance,
                    "check": check_no,
                    "status": status,
                    "failures": [
                        "CURRENT ITEM is ESCALATED but "
                        "CURRENT_ITEM_ESCALATION has no named blocker/evidence."
                    ],
                }
            return {
                "pass": True,
                "reason_code": "CURRENT_ITEM_ESCALATED",
                "item": item,
                "advance": advance,
                "check": check_no,
                "status": status,
                "blocker": blocker,
                "failures": [],
            }
        return {
            "pass": True,
            "reason_code": "CURRENT_ITEM_LANDED",
            "item": item,
            "advance": advance,
            "check": check_no,
            "status": status,
            "failures": [],
        }
    check_label = (
        f"prep_advance{check_no}_chain_link_and_gate_baseline_ratchet"
        if check_no is not None
        else "prep_advance<item+18>_chain_link_and_gate_baseline_ratchet"
    )
    return {
        "pass": False,
        "reason_code": "CURRENT_ITEM_UNLANDED",
        "item": item,
        "advance": advance,
        "check": check_no,
        "status": status,
        "failures": [
            f"CURRENT ITEM {item} / PREP-advance-{advance} is {status.lower()}; "
            "it is not LANDED and not ESCALATED. Create a fresh genuine "
            "session_<UTC>/ from the genuine latest non-quarantined session "
            "recorded in AGENT_HANDOFF.md (for item 76 that is "
            "session_20270101T021500Z/115-21), land the new "
            f"{check_label} check, "
            "rebuild the full chain, ratchet VOL_FWD_BASELINE_DRIVER_CHECKS, "
            "pass both gates + the full suite, and rewrite this handoff LAST. "
            "A refresh-only/verify-only/probe-only/prepare-only/gate-only/"
            "copy-forward/generator/comment-only-check session is NOT an exit. "
            "If genuinely blocked, record CURRENT_ITEM_ESCALATION with a named "
            "blocker and evidence instead."
        ],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--handoff", default=str(DEFAULT_HANDOFF))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = evaluate(Path(args.handoff))
    if args.json:
        print(json.dumps(res, indent=2, sort_keys=True))
    else:
        if res["pass"]:
            print(f"[PASS] current-item obligation: item={res.get('item')} "
                  f"advance={res.get('advance')} status={res.get('status')} "
                  f"reason={res['reason_code']}")
        else:
            print(f"[FAIL] current-item obligation: "
                  f"reason={res['reason_code']}")
            for f in res["failures"]:
                print("  -", f)
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
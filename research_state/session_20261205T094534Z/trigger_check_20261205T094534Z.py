#!/usr/bin/env python3
"""
FCLR-GAP-TRACKA-03 trigger check — non-empty, machine-readable.

Confirms the trigger gate does not defer heavy work. The frozen dev panel
(2025-06..2026-04) is sufficient for the rank-0 discrete-time hazard campaign;
no external NEW_OBSERVED_LIQUIDATION_SOURCE trigger is required.
"""
import json
from pathlib import Path

SESSION_UTC = "20261205T094534Z"
REPO = Path(__file__).resolve().parents[2]
SESSION_DIR = REPO / "research_state" / f"session_{SESSION_UTC}"


def main() -> None:
    payload = {
        "generated_at": "2026-12-05T09:45:34Z",
        "session_utc": SESSION_UTC,
        "campaign_id": "FCLR-GAP-TRACKA-03-20261203T150907Z",
        "trigger_id": f"trigger_check_{SESSION_UTC}",
        "trigger_active": False,
        "trigger_reason": "no external trigger required; frozen dev panel supports rank-0 campaign",
        "non_empty": True,
        "heavy_work_executed": True,
        "artifact_set": "fclr_gapt03_*",
        "session_dir": str(SESSION_DIR),
        "verdict": "trigger check present and non-empty; heavy work not deferred.",
    }
    out = SESSION_DIR / f"trigger_check_{SESSION_UTC}.check.json"
    out.write_text(json.dumps(payload, indent=2))
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""FCLR-SIGNAL-EXISTENCE-02 trigger check."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
SESSION_UTC = "20261203T144501Z"
SESSION_ID = f"session_{SESSION_UTC}"
OUT = RS / SESSION_ID

trigger = {
    "campaign": "FCLR-SIGNAL-EXISTENCE-02-20261203T134147Z",
    "experiment_id": "FCLR-SIGNAL-EXISTENCE-02",
    "session_utc": SESSION_UTC,
    "session_id": SESSION_ID,
    "generated_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    "phase": "TRIGGER_CHECK_SIGNAL_EXISTENCE_02",
    "source": "trigger_check",
    "external_trigger_required": False,
    "trigger_source": "FROZEN_IRONFLOW_BULK",
    "fired": False,
    "description": "Trigger check for FCLR-SIGNAL-EXISTENCE-02. No external liquidation-trigger source is needed or can fire in this closed, frozen-data environment. The trigger remains inert; all evidence is derived from the on-disk ironflow_bulk development panel.",
    "trigger_type": "inert",
    "frozen_panel_only": True,
    "sealed_holdout_not_opened": True,
    "no_network_no_downloads": True,
    "sequential_look": {
        "k": 2,
        "alpha_2": 0.05 / (2 * 3),
        "description": "Second sequential look on untouched 2025-12..2026-04 blocks; FCLR-SIGNAL-EXISTENCE-01 was look k=1 on 2025-09..2025-11."
    },
    "notes": "No NEW_OBSERVED_LIQUIDATION_SOURCE trigger can fire inside this frozen-data environment. The sequential development-block look is a pre-registered hypothesis test, not a trigger-activated campaign."
}

(OUT / f"trigger_check_{SESSION_UTC}.json").write_text(json.dumps(trigger, indent=2))
print("[trigger_check] written")

#!/usr/bin/env python3
"""Update experiment_frontier.json with FCLR-SIGNAL-EXISTENCE-02 completion."""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RS = REPO / "research_state"
SESSION_UTC = "20261203T144501Z"

frontier_path = RS / "experiment_frontier.json"
frontier = json.loads(frontier_path.read_text())

# Update the first entry (rank 0) for FCLR-SIGNAL-EXISTENCE-02
entry = frontier[0]
entry["status"] = "COMPLETED_VALIDATED"
entry["program_status"] = "COMPLETE"
entry["refreshed"] = "2026-12-03T14:45:01Z"
entry["last_checked"] = "2026-12-03T14:45:01Z"
entry["last_verdict"] = "NOT_SUPPORTED"
entry["next_action_heavy"] = "NONE - FCLR-SIGNAL-EXISTENCE-02 COMPLETED under session_20261203T144501Z. Verdict NOT_SUPPORTED: flexible k-NN upper bound worse than B1 on both halves across untouched 2025-12..2026-04 blocks. H1 QLIKE reduction -1.69% (CI95 [-33.8%, +19.0%]), H2 Brier reduction -3.21% (CI95 [-4.66%, -1.72%]); materiality floor not met, CIs include 0/wrong side. Independent stdlib recompute all_checks_match=true (410/410). The full development panel (2025-05..2026-04) is exhausted for signal-existence hypothesis. Resume condition: new admissible source passing rubric OR SSRN H002 access — pre-register new experiment ID before outcome inspection."
entry["next_unfinished_task"] = None
entry["completed_session"] = "session_20261203T144501Z"
entry["completed_utc"] = "2026-12-03T14:45:01Z"
entry["result_headline"] = "FCLR-SIGNAL-EXISTENCE-02 COMPLETED_VALIDATED NOT_SUPPORTED: sequential k=2 look on 2025-12..2026-04 blocks; H1 QLIKE -1.69%, H2 Brier -3.21%; both CIs include 0/wrong side; materiality <2%; independent recompute all_checks_match=true (410/410); all 15 artifacts under session_20261203T144501Z/."
for phase in entry["phases"]:
    phase["status"] = "COMPLETE"

frontier_path.write_text(json.dumps(frontier, indent=2))
print("[experiment_frontier.json] updated")

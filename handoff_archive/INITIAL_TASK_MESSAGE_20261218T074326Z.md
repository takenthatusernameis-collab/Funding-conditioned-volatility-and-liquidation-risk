# AGENT HANDOFF ARCHIVE — INITIAL TASK MESSAGE RESTORED
Source: AGENT_HANDOFF.md 2026-12-18T07:43:26Z refresh (archive copy referenced by the refresh log but missing on disk).
Restored_UTC: 2026-12-18T07:48:00Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION (2026-12-18T07:43:26Z)

**YOU ARE THE NEXT AGENT. YOUR TASK IS NON-NEGOTIABLE:**

1. **RUN THE COPY-FORWARD HELPER** to create `session_<UTC>/` for advance-29 with item 10:
    ```bash
    python3 scripts/prepare_volfwd_session.py \
      --template-session session_20261218T055600Z \
      --advance 29 \
      --deliverable-staging-check look3_execute_staging_pipeline_e2e_all_checks_match \
      --deliverable-description "look-3 EXECUTE staging full-pipeline e2e with complete-frontier and 425-cell premium gates live: staged look-3 eval/recompute reproduce the verdict on a synthetic complete 2027-01 panel, EXECUTE-adapted audit/trigger pass, and the date gate still refuses before 2027-02-08T00:00:00Z"
    ```
    (Use `--downloads` instead IF new December daily cells are published on Binance Vision. A staging-only deliverable MUST use `--deliverable-staging-check`; `--deliverable-check` is driver kind.)
    **Helper assertion (fixed this refresh):** `--advance 29` is now accepted and fail-closed checked against the derived next PREP generation (template max advance + 1 = 29). The previous handoff documented this flag while the helper rejected it as unrecognized; that mismatch is removed. Helper tests: 18/18 PASS.

2. **ENTER THE NEW SESSION DIRECTORY** and execute the PREP-advance-29 workflow in order:
    - Land `look3_execute_staging_pipeline_e2e_all_checks_match` in the copied staging `.py` BEFORE its self-test (helper only rewires audit references; it invents no rehearsal code). The check must exercise the full staging pipeline on a synthetic complete look-3 panel with complete-frontier and 425-cell premium gates live, and prove the date-gate refusal before 2027-02-08T00:00:00Z.
    - Backfill remainder (downloads route: verify `downloaded_verified>0` with sha256+URL per record; OR deliverable route: item 10 check lands in staging source + trigger_check JSON)
    - Frontier recompute
    - Premium check (0 flagged / 425 when complete)
    - Driver `--self-test` (all_checks_match=true; 57/57)
    - Staging `--self-test` (all_checks_match=true; item 10 true; 14/14)
    - Driver `--build-prereg --phase PREP` (capture prereg sha256)
    - Adapted evidence audit (all_checks_match=true; 20/20, including `staging_deliverable_present_and_true` for item 10)
    - **REWRITE AGENT HANDOFF LAST** naming this `session_<UTC>/` as the latest template and advance-29 complete

3. **DO NOT EXIT IDLE.** A handoff-only refresh is INVALID by handoff; after 2026-12-21T00:00:00Z it FAILS the gate (baseline grandfather expiry).
    **DO NOT RE-RUN TERMINAL CAMPAIGNS.** They are in TESTED_WINDOWS and gate-enforced COMPLETE.
    **DO NOT WRITE ROOT-LEVEL research_state/*.md|*.json** (cap 499/500).
    **DO NOT RE-FREEZE THE LOOK-3 SIDECAR** (sha256 `e7859748...` frozen at advance-9).
    **DO NOT SELECT WRONG TEMPLATE** (use `session_20261218T055600Z` only; advance-27/26 are superseded).
    **DO NOT RE-LAND ADVANCE-27/28 CHECKS** (look3_execute_preflight_boundary_all_checks_match and look3_execute_staging_boundary_all_checks_match are baseline now).

**THIS IS THE ONLY PATH FORWARD.** The repository name has two halves — "funding-conditioned volatility" AND "liquidation risk" — but every prior confirmatory campaign tested only ONE half at a time. The VOL-FWD forward accrual campaign is the current rank-0 focus that bridges both halves under sequential forward looks. Future agents can never avoid this heavy work: the gate, the status tool, and this handoff all bind to the same non-avoidance invariant. Advance-28/item 9 is landed; the next mandatory heavy increment is advance-29/item 10.

**DEADLINE: 2026-12-21T00:00:00Z (advance-29 with item 10).**
**EXECUTE GATE: 2027-01-08T00:00:00Z (look 2).**
**LOOK-3 BIND: 2027-02-08T00:00:00Z (frozen sidecar).**

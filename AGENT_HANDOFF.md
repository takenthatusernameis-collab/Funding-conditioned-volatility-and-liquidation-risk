# AGENT HANDOFF — 2026-12-17T10:32:02Z
## Durable Initial Task Message for Next Agentic Session

---

### REPOSITORY CONTEXT
**Name:** `Funding-conditioned-volatility-and-liquidation-risk`
**Two halves, both EXHAUSTED (NOT_SUPPORTED):**
- **Half 1 — Funding-conditioned volatility:** 16+ confirmatory campaigns × 2 source families (ironflow_bulk 342-coin + Binance 5-symbol) ALL closed NOT_SUPPORTED. Program closure certified: `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01` (session_20261129T181533Z).
- **Half 2 — Liquidation risk:** `FCLR-LIQ-CONTAGION-001` forecast-skill COMPLETED_VALIDATED NOT_SUPPORTED (session_20261201T141300Z); Track-B boundary-breach CLOSED NOT_SUPPORTED. Sole remaining repo-name frontier closed with a null result.

---

### CURRENT RANK-0 CAMPAIGN (ONLY ACTIVE HEAVY WORK)
**`FCLR-VOL-FWD-02-20261212T091813Z`** — Forward Volatility Accrual, Look 2 (2026-12 block, k=2, α₂=0.05/(2·3)=0.00833...)

| Field | Value |
|-------|-------|
| **Status** | `READY_EXECUTE` (program_status: `ACTIVE`) |
| **Phase** | `PREP_COMPLETE_EXECUTE_PENDING` (heavy work gate: `vol_fwd` → `required: true`, **gate now shows `phase: "EXECUTE"`, `grandfather_expired: true`, `grandfather_expires_utc: null`** — likely triggered by EXECUTE scripts in `session_20261217T091916Z`; actual time gate **not yet open**: 2026-12-17 < 2027-01-08) |
| **Last verdict** | `LOOK_1_NOT_SUPPORTED` (session_20261212T085247Z, primary C2 vs B1 @24h rel +3.344%, 95% CI [-9.04%, +4.34%], p=0.731 vs α₁=0.025) |
| **Time gate** | **EXECUTE ONLY on/after 2027-01-08** — requires Dec-2026 daily cells (mark/premium/index klines), fundingRate-2026-12 monthly, and 168h secondary maturity |
| **PREP completeness** | Sessions through advance-13 complete (session_20261217T091916Z latest). Look-3 scaffold FROZEN as sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha256 e7859748...). Driver self-test 39/39; staging helper 12/12. Gate anti-churn baseline ratcheted to advance-18. |
| **Data blockers (as of advance-13)** | Dec-14/15 markPriceKlines + fundingRate-2026-12 monthly = HTTP 404 (unpublished). Dec-13 control = 200 OK. 380 remainder cells HEAD-probed FAILED/404. |

---

### BOTTLENECK REMOVAL — WHAT THE NEXT SESSION MUST DO
**DO NOT** re-probe dead discovery endpoints.
**DO NOT** re-score consumed windows (2024-01/02 ready-listed months are train-infeasible traps).
**DO NOT** write root-level `research_state/*.md|*.json` — **cap is 499/500 (1 slot left)**. All artifacts MUST go under `session_<UTC>/`.

**The EXECUTE session template is MECHANISED:**
```bash
# 1. Create the EXECUTE session (copies PREP template, rewires --downloads route + --deliverable-check §2C, self-tests 16/16)
python3 scripts/prepare_volfwd_session.py --phase execute --campaign FCLR-VOL-FWD-02-20261212T091813Z

# 2. Install deps on fresh runner (driver preflight enforces)
pip install -r requirements.txt  # numpy 2.5.5, pandas 3.1.2, scipy 1.18.1 verified 2026-12-13

# 3. Run the EXECUTE driver (--preflight refuses until deps present AND frontier panel_and_funding_complete=true)
python3 research_state/session_<NEW_UTC>/fclr_volfwd_execute_driver_<NEW_UTC>.py --preflight
# → if PASS: runs full EXECUTE (build prereg from frozen chain, score Dec-2026 block, emit eval JSON)
```

**NEVER** hand-copy the eight stage scripts or the frozen look-3 sidecar.
**NEVER** re-freeze look-3 (sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` binds look-3 EXECUTE on/after 2027-02-08).
**NEVER** leave a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL observed pre-refresh).

---

### VERIFICATION CHECKLIST FOR NEXT SESSION (FAIL-CLOSED)
Before declaring progress, the next session **MUST** produce under its `session_<UTC>/`:
- [ ] `fclr_volfwd_backfill_<UTC>.py` + `fclr_volfwd_backfill_manifest_<UTC>.json/.md`
- [ ] `fclr_volfwd_frontier_recompute_<UTC>.py/.json/.md`
- [ ] `fclr_volfwd_prereg_<UTC>.json/.md` (frozen from advance-13 chain, sha256 3f7df800...)
- [ ] `fclr_volfwd_premium_check_<UTC>.py/.json/.md` (290 cells, 0 flagged, max median\|close\|=0.000603)
- [ ] `fclr_volfwd_execute_driver_<UTC>.py` (39/39 self-test incl. CLI pass-path + staging rehearsal)
- [ ] `fclr_volfwd_execute_driver_check_<UTC>.json/.md` (`all_checks_match=true`)
- [ ] `fclr_volfwd_staging_check_<UTC>.py/.json/.md` (12/12 incl. 3 CLI in-place checks)
- [ ] `fclr_volfwd_evidence_audit_<UTC>.py/.json/.md` (`all_checks_match=true` incl. driver_hardening_checks_present_and_true with items 3-4, prereg_chain incl. advance_13 key)
- [ ] `evidence_audit_<UTC>.json` + `trigger_check_<UTC>.json` (trigger: `FORWARD_LOOK2_EXECUTE_COMPLETE_EVIDENCE_AUDIT_PASS_20270108`)

**Gate enforcement:** `scripts/check_handoff_heavywork_gate.py` `vol_fwd` binder (currently `phase: "EXECUTE"`, `grandfather_expired: true`, missing `fclr_volfwd_eval_<UTC>.json/.md`, `fclr_volfwd_recompute_<UTC>.json`). `scripts/next_campaign_status.py` `vol_fwd_campaign_status` (phase=PREP_COMPLETE_EXECUTE_PENDING). **Actual time gate opens 2027-01-08** — driver `--preflight` enforces `frontier panel_and_funding_complete=true` (requires Dec-2026 data).

---

### IF TIME GATE NOT YET OPEN (PRE-2027-01-08)
**DO NOT** create a fake EXECUTE session. The driver `--preflight` will refuse with `EXECUTE_READY=false` (frontier incomplete, funding-monthly split false, premium n_cells_checked < 425).
**Only valid pre-gate work:** zero-download PREP sessions via `prepare_volfwd_session.py --phase prep` (lands exactly ONE named §2C deliverable per session, tested in `tests/test_prepare_volfwd_session.py`). But PREP is already complete through advance-18 — no further PREP sessions needed unless new data arrives.

---

### REPOSITORY-NAME PRIORITY: NO OTHER WORK EXISTS
Both halves of "Funding-conditioned-volatility-and-liquidation-risk" are structurally exhausted per `FCLR-PROGRAM-CLOSURE-SYNTHESIS-01` (§16: 8+ distinct confirmatory routes × 2 independent source families = structural exhaustion). The forward volatility accrual (FCLR-VOL-FWD) is the **sole remaining** campaign that touches the repo name's first half on *admissible free data* (Binance Vision unauthenticated). The second half (liquidation risk) has no remaining admissible source — `FCLR-LIQ-CONTAGION-001` closed it.

**Future agents cannot avoid this heavy work:** the heavy-work gate (`vol_fwd` binder) is `required: true` and **currently shows `phase: "EXECUTE"`, `grandfather_expired: true`** — it expects the EXECUTE artifact set above. After the actual time gate opens (2027-01-08), a session that does not produce the EXECUTE artifact set **FAILS the handoff gate** and cannot claim progress.

---

### TIMESTAMP
**Handoff created:** 2026-12-17T10:32:02Z
**Next valid EXECUTE window:** on/after 2027-01-08T00:00:00Z
**Look-3 EXECUTE window:** on/after 2027-02-08T00:00:00Z (bound by frozen sidecar sha256 e7859748...)
# AGENT HANDOFF — 2026-12-17T13:16:47Z

## REPOSITORY CONTEXT
**Funding-conditioned-volatility-and-liquidation-risk** — quantitative crypto research program studying funding-rate conditioned volatility forecasting and liquidation risk across two source families (Binance Vision 5-symbol + Ironflow Hyperliquid bulk). Every confirmatory campaign to date has returned **NOT_SUPPORTED**; both repo-name frontiers are exhausted except the active sequential forward-accrual campaign.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION — 2026-12-17T13:16:47Z

**Task**: Execute FCLR-VOL-FWD-02 look 2 EXECUTE phase in ONE fresh session on/after **2027-01-08T00:00:00Z**.

**Why**: Look 1 (2026-11) returned NOT_SUPPORTED. Look 2 PREP is complete through advance-13 (session_20261215T013443Z, prereg sha 227c823d…). Look 2 EXECUTE is time-gated until 2027-01-08 (168h secondary maturity completes 2027-01-08T00:00:00Z). The December 2026 daily cells (SOL/XRP markPriceKlines-2026-12-13, Dec-14+ markPriceKlines, fundingRate-2026-12 daily) and the fundingRate-2026-12 monthly zip are still unpublished at Binance Vision (HTTP 404) and will be retried at EXECUTE.

**When**: On or after **2027-01-08T00:00:00Z**. Do NOT attempt EXECUTE before — `check_handoff_heavywork_gate.py` enforces this timestamp and will fail closed.

**How**: From repo root:
```bash
pip install -r requirements.txt   # driver --preflight refuses without deps
python3 scripts/prepare_volfwd_session.py \
  --utc 20270108T000000Z \
  --downloads \
  --downloads-description "remainder cells published since the template probe (handoff section 2A downloads route)"
cd research_state/session_20270108T000000Z
python3 fclr_volfwd_backfill_20270108T000000Z.py
python3 fclr_volfwd_frontier_recompute_20270108T000000Z.py
python3 fclr_volfwd_premium_check_20270108T000000Z.py
python3 fclr_volfwd_execute_driver_20270108T000000Z.py --self-test
python3 fclr_volfwd_staging_check_20270108T000000Z.py --self-test
python3 fclr_volfwd_execute_driver_20270108T000000Z.py --build-prereg --phase EXECUTE
python3 fclr_volfwd_evidence_audit_20270108T000000Z.py
python3 fclr_volfwd_eval_20270108T000000Z.py
python3 fclr_volfwd_recompute_20270108T000000Z.py
```

**Forbidden (gate failure = violation)**:
- Never hand-copy the eight stage scripts — `prepare_volfwd_session.py` is the only authorized copy mechanism.
- Never re-freeze the look-3 sidecar (sha e7859748…); `--build-prereg --phase EXECUTE` binds it, does not freeze.
- Never re-score consumed windows (2024-01/02 ready-listed months are train-infeasible traps; Dec-12/13/14 2026 are the only valid test block).
- Never write root-level `research_state/*.md|*.json` (498/500 cap, 2 slots left).
- Never declare "no executable campaign remains" while this rank-0 task sits at `READY_EXECUTE_TIME_GATED_20270108` — that is a direct gate violation.

**Next campaign (automatic after look-2 EXECUTE)**: FCLR-VOL-FWD-03-20261214T080559Z — look 3 (k=3, α₃=0.05/12) on the 2027-01 block, EXECUTE on/after 2027-02-08, binding the frozen look-3 sidecar via `--build-prereg --phase EXECUTE` — do not re-freeze.

**Gate**: Rewrite AGENT_HANDOFF.md LAST, then pass `python3 scripts/check_handoff_heavywork_gate.py`.

## CURRENT RANK-0 CAMPAIGN
**FCLR-VOL-FWD-02-20261212T091813Z** — forward look 2 (k=2, α₂=0.05/(2×3)=0.00833…) on the **2026-12** calendar block.

| Phase | Status | Key Sessions |
|-------|--------|--------------|
| Look 1 (2026-11) | **COMPLETE** — NOT_SUPPORTED | `session_20261212T085247Z` (eval), `session_20261212T110244Z` (PREP) |
| Look 2 PREP | **COMPLETE** (through advance-13) | `session_20261215T013443Z` (advance-13, prereg sha `227c823d…`) |
| Look 2 EXECUTE | **READY_EXECUTE_TIME_GATED_20270108** | **BLOCKED** until 2027-01-08 |
| Look 3 | **FROZEN_PRE_OUTCOMES** sidecar | `session_20261214T080559Z` / `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha `e7859748…`) |

## HARD BLOCKERS FOR EXECUTE (DO NOT ATTEMPT BEFORE 2027-01-08)
1. **December 2026 daily cells unpublished**: 13 Dec-13 cells landed in PREP-advance-9; SOL/XRP markPriceKlines-2026-12-13, Dec-14+ markPriceKlines, and fundingRate-2026-12 daily still HTTP 404 at Binance Vision.
2. **fundingRate-2026-12 monthly zip** unpublished.
3. **168h secondary maturity** completes **2027-01-08T00:00:00Z** — the EXECUTE gate (`check_handoff_heavywork_gate.py`) enforces this timestamp.

## MANDATORY EXECUTION PROTOCOL (NON-NEGOTIABLE)
The next agent **MUST** execute FCLR-VOL-FWD-02 look 2 in **ONE fresh session on/after 2027-01-08** using the mechanical copy-forward helper. Hand-copying scripts is forbidden.

### Step 0 — Environment
```bash
pip install -r requirements.txt   # driver --preflight refuses without deps
```

### Step 1 — Create EXECUTE session (mechanical, fail-closed)
```bash
# From repo root, pick a new UTC stamp ≥ 20270108T000000Z
python3 scripts/prepare_volfwd_session.py \
  --utc 20270108T000000Z \
  --downloads \
  --downloads-description "remainder cells published since the template probe (handoff section 2A downloads route)"
```
- This copies the eight stage scripts from the latest PREP template (`session_20261215T013443Z`), rewires the audit trigger/prose to the record-bound download evidence, and refuses if any anchor is missing or pinned bindings drift.
- **Never hand-edit** the copied scripts except to land the declared section-2C check (not needed for downloads route).
- The helper **never** runs backfill/frontier/premium/driver/audit; it only prepares the session directory.

### Step 2 — Run the EXECUTE pipeline in the new session directory
```bash
cd research_state/session_20270108T000000Z

# 1. Backfill (retries unpublished Dec cells at EXECUTE)
python3 fclr_volfwd_backfill_20270108T000000Z.py

# 2. Frontier recompute
python3 fclr_volfwd_frontier_recompute_20270108T000000Z.py

# 3. Premium check (290 cells, 0 flagged expected)
python3 fclr_volfwd_premium_check_20270108T000000Z.py

# 4. Driver self-test (39/39 incl. CLI pass-path + staging rehearsal)
python3 fclr_volfwd_execute_driver_20270108T000000Z.py --self-test

# 5. Staging self-test (12/12 incl. CLI in-place)
python3 fclr_volfwd_staging_check_20270108T000000Z.py --self-test

# 6. Build EXECUTE prereg (binds frozen look-3 sidecar, NOT re-freeze)
python3 fclr_volfwd_execute_driver_20270108T000000Z.py --build-prereg --phase EXECUTE

# 7. Evidence audit (all_checks_match=true)
python3 fclr_volfwd_evidence_audit_20270108T000000Z.py

# 8. Heavy evaluation
python3 fclr_volfwd_eval_20270108T000000Z.py
```

### Step 3 — Recompute + Final Audit
```bash
python3 fclr_volfwd_recompute_20270108T000000Z.py
# Verify all_checks_match=true (149 checks for look-1; look-2 will have similar)
```

### Step 4 — Rewrite AGENT_HANDOFF.md LAST, then pass the heavywork gate
```bash
# Update this file with the new session stamp, verdict, and evidence
# Then:
python3 scripts/check_handoff_heavywork_gate.py
```

## CRITICAL INVARIANTS (VIOLATION = GATE FAILURE)
| Rule | Enforcement |
|------|-------------|
| **Never hand-copy** the eight stage scripts | `prepare_volfwd_session.py` is the only authorized copy mechanism |
| **Never re-freeze** look-3 prereg | Frozen sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` (sha `e7859748…`) is bound by driver at EXECUTE; `--build-prereg --phase EXECUTE` binds it, does not freeze |
| **Never re-score consumed windows** | 2024-01/02 ready-listed months are train-infeasible traps; Dec-12/13/14 2026 are the only valid test block for look-2 |
| **No root-level research_state/*.md\|*.json** | Cap 500 files; 1 slot left (499/500) — write only under `session_<UTC>/` |
| **Session dir must be named in AGENT_HANDOFF.md** | Stale-handoff gate FAILs if latest session not recorded |
| **Driver preflight enforces deps + complete frontier** | EXECUTE refuses until `panel_and_funding_complete=true` AND `funding_monthly_complete=true` |

## EVIDENCE ANCHORS (FOR VERIFICATION)
| Artifact | Location | SHA256 |
|----------|----------|--------|
| Look-2 PREP-advance-13 prereg | `session_20261215T013443Z/fclr_volfwd_prereg_20261215T013443Z.json` | `227c823d9d1b0f4ebd28290343dadc1cd0917db92d9188e5cca94966a3debbcd` |
| Look-3 frozen sidecar | `session_20261214T080559Z/fclr_volfwd_look3_prereg_20261214T080559Z.json` | `e78597489f2419d8eea5a73ed1bad5cf2d77e5b1052e12c4234be3a9571b5345` |
| Look-3 template (advance-8) | `session_20261213T160615Z/fclr_volfwd_prereg_20261213T160615Z.json` | `8a66ca88a6dc7a6db582a42c32d6487a3e843f0fcbb5f82ea66356cf4a93c16d` |
| Experiment frontier | `research_state/experiment_frontier.json` | rank-0 task `FCLR-VOL-FWD-02-20261212T091813Z` |

## NEXT CAMPAIGN (AUTOMATIC AFTER LOOK-2 EXECUTE)
- **FCLR-VOL-FWD-03-20261214T080559Z** — look 3 (k=3, α₃=0.05/12) on **2027-01** block, EXECUTE on/after **2027-02-08**
- The frozen look-3 sidecar is **already on disk**; the next EXECUTE session binds it via `--build-prereg --phase EXECUTE` — **do not re-freeze**.

## BOTTLENECKS REMOVED (DO NOT RE-INTRODUCE)
- ✅ `prepare_volfwd_session.py` mechanises copy-forward + audit rewiring (downloads + deliverable routes)
- ✅ Driver `_advance_keys` chain maintenance automated (no silent link drops)
- ✅ Pinned look-3 block in audit binds frozen sidecar byte-exactly (no own-stamp `sib()` drift)
- ✅ Gate anti-churn baseline ratcheted to advance-13 (driver 37 checks, staging 12 checks)
- ✅ Zero-download and downloads routes declared up-front, mutually exclusive, fail-closed

## IF MULTIPLE SESSIONS BLOCKED / INEFFICIENT
The **only** reason this campaign is not yet executed is the **time gate (2027-01-08)** and **unpublished Binance Vision cells for December 2026**. No amount of re-probing, re-scoring, or new campaign creation will unblock it. The next agent must **wait until 2027-01-08**, then execute the protocol above in a single session. Any attempt to declare "no executable campaign remains" while this rank-0 task sits at `READY_EXECUTE_TIME_GATED_20270108` is a direct violation of the heavywork gate and will be caught by `check_handoff_heavywork_gate.py`.

---

**This handoff is the single source of truth for the next agentic work session. Read it, wait for the gate, execute the protocol, rewrite this file last, pass the gate.**
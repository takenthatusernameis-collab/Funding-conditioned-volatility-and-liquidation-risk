# AGENT_HANDOFF — 2026-12-15T18:42:28Z

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION

**Repository:** `Funding-conditioned-volatility-and-liquidation-risk`
**Scope:** Quantitative finance research — funding-conditioned volatility forecasting + liquidation risk modeling across Binance (5-symbol) and Hyperliquid (ironflow bulk) data domains.

---

### CURRENT PROGRAM STATE (source of truth: `research_state/experiment_frontier.json`)

**Rank-0 ACTIVE campaign:** `FCLR-VOL-FWD-02-20261212T091813Z`
**Status:** `READY_EXECUTE` | `program_status: ACTIVE` | **TIME-GATED until 2027-01-08**
**Campaign type:** Sequential forward-accrual look 2 (k=2, α₂ = 0.05/(2·3) = 0.00833…) on **2026-12 block**
**Last refresh:** 2026-12-15T17:48:26Z (this session)

**What this means:**
- All prior confirmatory campaigns on both repo-name frontiers are **TERMINAL NOT_SUPPORTED / NOT_MET / NOT_REPLICATED** (16+ routes × 2 source families exhausted).
- The 3-block kline frontier (Binance 5-symbol + Hyperliquid bulk) is **EXHAUSTED** — `next_campaign_status.py` confirms no feasible 3-block design remains in any cached domain.
- **BUT** the rank-0 campaign is a **DIFFERENT estimand** (sequential forward accrual, not 3-block disjoint), so declaring "program exhausted" is a §17 violation. The heavy work **cannot be avoided** — it must be executed when the time gate opens.

---

### WHAT IS COMPLETE (DO NOT RE-RUN)

| Campaign | Verdict | Session | Key Artifacts |
|----------|---------|---------|---------------|
| FCLR-VOL-BACKFILL-01 | NOT_SUPPORTED (4 disjoint cells) | `session_20261211T205004Z` | All 4 cells in `TESTED_WINDOWS` |
| FCLR-GAP-TRACKA-03-CALIBRATION | DEPLOY_WITH_RECALIBRATION | `session_20261207T040000Z` | 336 coins, 10 blocks, CI excludes zero but calibration degrades |
| FCLR-SIGNAL-EXISTENCE-01/02 | NOT_SUPPORTED | `session_20261203T124928Z` / `session_20261203T144501Z` | Dev panel exhausted |
| FCLR-JOINT-TAIL-DEPENDENCE-01 | NOT_SUPPORTED | `session_20261202T105249Z` | Holm fails |
| FCLR-JOINT-STRESS-REGIME-01 | NOT_SUPPORTED | `session_20261202T085000Z` | Rel Brier -1.95% < 2% floor |
| FCLR-LIQ-CONTAGION-001 | NOT_SUPPORTED | `session_20261201T141300Z` | 1.74M events, rel Brier -0.31% |
| FCLR-VOL-OI-01 | NOT_SUPPORTED | `session_20261201T020000Z` | 337 coins, 0% rel QLIKE |
| FCLR-FINAL-HOLDOUT-01 | NOT_SUPPORTED | `session_20261130T103000Z` | Sealed 2026-05..2026-10 holdout opened once |
| FCLR-FWD-VOL-011-CONFIRM | NOT_REPLICATED | `session_20261113T061555Z` | C2 worse by 5.55% on fresh 2026-08..10 data |
| All FCLR-FWD-VOL-2024Q4/2025/2025H2/2025Q1Q2-CROSS | NOT_REPLICATED | Various | Period-specificity closed |
| TRACKA-VOL-FULLHIST / TRACKA-LIQ-XSEC / TRACKA-LIQ-XSEC-FORWARD / TRACKA-VOL-FORWARD | NOT_MET / EXPLORATORY_NULL | 2026-11-13/14 | All cached Hyperliquid 3-block designs exhausted |

**All sealed verdicts are in `TESTED_WINDOWS` (next_campaign_status.py) and `hypothesis_registry.json` — do not re-score, do not re-open holdouts, do not threshold-shop.**

---

### THE ONLY REMAINING HEAVY WORK: FCLR-VOL-FWD-02 EXECUTE

**Campaign:** `FCLR-VOL-FWD-02` — Forward look 2 on **2026-12 calendar block** (k=2, α₂ = 0.00833…)
**Gate:** `scripts/check_handoff_heavywork_gate.py` — vol_fwd two-phase binder (PREP now, EXECUTE after 2027-01-08)
**Status tool:** `scripts/next_campaign_status.py` → `vol_fwd_campaign_status(phase=PREP_COMPLETE_EXECUTE_PENDING)`

#### PREP PHASE: **COMPLETE** (all advances through PREP-advance-13)
- `session_20261212T110244Z` — PREP base (prereg sha256 `2206def5…`)
- `session_20261213T002048Z` — PREP-advance (prereg sha256 `c8b1e413…`)
- `session_20261213T020730Z` — PREP-advance-2 (prereg sha256 `5df9ea44…`) — EXECUTE driver 10/10 self-test, CLI pass-path checks landed
- `session_20261213T022821Z` — PREP-advance-3 (prereg sha256 `38d9d4bf…`)
- `session_20261213T034702Z` — PREP-advance-4 (prereg sha256 `64867da1…`) — funding-split readiness + premium-repair --repair-flagged
- `session_20261213T045715Z` — PREP-advance-5 (prereg sha256 `1f5b93e8…`) — look-3 scaffold (k=3, α₃=0.05/12, panel 2026-11-15..2027-02-07, **NOT frozen**)
- `session_20261213T053909Z` — PREP-advance-6 (prereg sha256 `dad73e60…`) — EXECUTE driver 29/29 incl. 3 new CLI pass-path checks
- `session_20261213T134238Z` — PREP-advance-7 (prereg sha256 `62664330…`) — Dec-12 backfill 15 cells landed
- `session_20261213T160615Z` — PREP-advance-8 (prereg sha256 `8a66ca88…`) — **EXECUTE staging dress rehearsal** (driver 33/33, staging 10/10 incl. 3 CLI in-place checks)
- `session_20261214T080559Z` — PREP-advance-9 (prereg sha256 `3f7df800…`) — **Look-3 prereg FROZEN** sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` sha256 `e7859748…` campaign `FCLR-VOL-FWD-03-20261214T080559Z` — **do NOT re-freeze**
- `session_20261215T003359Z` — PREP-advance-11 (prereg sha256 `af5cce88…`)
- `session_20261215T003950Z` — PREP-advance-12 (prereg sha256 `aecc1ae2…`) — execute_adapted_audit_rehearsal (section 2C item 3)
- `session_20261215T013443Z` — PREP-advance-13 (prereg sha256 `227c823d…`) — backfill_corrupt_zip_quarantines_and_resume_idempotent (section 2C item 4)

**Gate anti-churn baseline ratcheted to advance-13:** driver 37 / staging 10 checks.

#### TIME GATE BLOCKERS (resolve automatically on/after 2027-01-08)
1. **December 2026 daily cells** — 13 Dec-13 cells landed in PREP-advance-9; SOL/XRP `markPriceKlines-2026-12-13` + Dec-14+ still unpublished
2. **`fundingRate-2026-12` monthly** — unpublished
3. **168h secondary maturity** — completes 2027-01-08

#### EXECUTE PHASE: **ONE FRESH SESSION on/after 2027-01-08**
```
python3 scripts/prepare_volfwd_session.py   # from latest PREP template
# Includes: --downloads downloads-route rewiring + --deliverable-check section-2C rewiring
# Helper tests: 16/16, 2026-12-14T23:33:52Z
# Driver self-test: 37/37 incl. advance-15 downloads route, §2C items 2-5 landed
```

**Required EXECUTE artifact set (all must be emitted under ONE fresh `session_<UTC>/`):**
1. Frozen look-2 prereg (already baked in PREP-advance-2 prereg sha256 `5df9ea44…`)
2. `fclr_volfwd_execute_driver_<UTC>.py` — runs the evaluation
3. Panel + build report with matching sha256
4. Evaluation summary JSON with recognised verdict
5. Independent stdlib recompute (`all_checks_match=true`)
6. Evidence audit + trigger check
6. Deliverable checks per section 2C (items 2-8 handoff rewiring mechanised by `prepare_volfwd_session.py`)

**Critical constraints (enforced by gate):**
- ❌ Do NOT hand-copy the eight stage scripts or the frozen look-3 sidecar
- ❌ Do NOT re-freeze look-3 (sidecar `fclr_volfwd_look3_prereg_20261214T080559Z.json` is final)
- ❌ Do NOT re-probe dead discovery endpoints
- ❌ Do NOT re-score consumed windows (2024-01/02 are train-infeasible traps)
- ❌ Do NOT write root-level `research_state/*.md|*.json` (498/500 cap, 2 slots left)
- ❌ Do NOT leave a session dir unnamed in AGENT_HANDOFF.md (stale-handoff gate FAIL)
- ✅ Copy-forward AND zero-download audit-trigger/prose rewiring are **mechanised** by `scripts/prepare_volfwd_session.py` (incl. `--deliverable-check/--deliverable-staging-check + --deliverable-description`, fail-closed, tested in `tests/test_prepare_volfwd_session.py`)
- ✅ Deps: `pip install -r requirements.txt` FIRST on fresh runner (driver preflight enforces; numpy 2.5.5/pandas 3.1.2/scipy 1.18.1 verified 2026-12-13)

---

### REOPEN CONDITIONS (machine-checkable; act ONLY when satisfied)

From `fclr_final_structural_closure.py` — exactly four triggers, all `do_not_act_until_satisfied: true`:

| Trigger | Predicate | Required Evidence | Gate Protocol |
|---------|-----------|-------------------|---------------|
| `GATE4_BRANCH_1` | `fclr016_v5_terms_evidence_RESOLVED_*.json` with `status=RESOLVED_VERIFIED`, `fabricated=false` | Human/legal attestation | RESEARCH_PROMPT.md Gate 4 Branch 1 |
| `NEW_OBSERVED_LIQUIDATION_SOURCE` | Admissibility audit: `status=ADMISSIBLE`, `observed_labels=true`, `instruments>=5`, `blocks>=3` (or `complete_month>=1`), `unauthenticated=true`, provenance/license/venue_consistent | `<source>_admissibility_audit_<UTC>.{md,json}` | §5 source acceptance + §16 audit BEFORE preregistration |
| `HL_LABEL_EXTENSION` | Verified ironflow labels after 2026-10-31, min 100 days depth, Hyperliquid perpetuals, observed only | `hl_label_extension_audit_<UTC>.{md,json}` | §5/§16 on post-2026-10-31 ironflow labels |
| `EXPANSION_ROBUSTNESS_REDO` | Newly preregistered design: LOIO ≥6/8 subsets pass, placebo/permutation true effect >95th pctl null | `expansion_robustness_redo_prereg_<UTC>.json` + evaluation | §17 conditions 1-7 all met by new design |

**No other reopen paths exist.** The program is `CLOSED_TERMINAL` with terminal verdict `NO_CLAIM_WORTHY_RESULT_PROMOTABLE; ALL_P1_P2_P3_SEALED` (see latest `fclr_final_structural_closure_*.json`).

---

### BOTTLENECKS REMOVED (so progress CAN continue)

1. **PREP → EXECUTE pipeline fully mechanised** — `prepare_volfwd_session.py` handles all copy-forward, audit rewiring, deliverable checks. No hand-copying scripts.
2. **Look-3 prereg frozen as sidecar** — bound to campaign `FCLR-VOL-FWD-03`; EXECUTE on/after 2027-02-08 will bind it, not re-freeze.
3. **Gate anti-churn baseline ratcheted** — advance-8→9→11→12→13 each added net-new deliverable checks; copy-forwarding old checks fails closed.
4. **Stale-handoff gate enforced** — session dir must be named in AGENT_HANDOFF.md; observed failure pre-refresh this session (`HANDOFF_STALE_LATEST_SESSION:session_20261213T045715Z`).
5. **Root-level file cap respected** — 498/500 used; only 2 slots left. No new root-level `research_state/*.md|*.json`.
6. **All dead discovery endpoints documented** — do not re-probe.

---

### NEXT SESSION CHECKLIST (copy into your session init)

```bash
# 1. Verify time gate
date -u  # must be >= 2027-01-08T00:00:00Z

# 2. Verify deps on fresh runner
pip install -r requirements.txt  # numpy 2.5.5 / pandas 3.1.2 / scipy 1.18.1

# 3. Generate EXECUTE session from latest PREP template
python3 scripts/prepare_volfwd_session.py \
  --deliverable-check \
  --deliverable-staging-check \
  --deliverable-description "FCLR-VOL-FWD-02 EXECUTE look 2 on 2026-12 block"

# 4. Run the EXECUTE driver (created by prepare_volfwd_session.py)
python3 session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py --preflight
python3 session_<UTC>/fclr_volfwd_execute_driver_<UTC>.py

# 5. Verify all_checks_match=true on independent recompute
# 6. Verify evidence audit + trigger check pass
# 7. Update AGENT_HANDOFF.md with THIS session's dir name and timestamp
```

---

### IF MULTIPLE SESSIONS BLOCKED / INEFFICIENT

**The only bottleneck is the time gate (2027-01-08).** No parallel work can accelerate it — the data simply isn't published yet. Any session before 2027-01-08 that claims to "make progress" on this campaign is either:
- Re-scoring sealed data (banned)
- Probing dead endpoints (banned)
- Writing root-level files (cap 500, 2 slots left)
- Leaving unnamed session dirs (stale-handoff gate FAIL)

**Do not spawn busy-work sessions.** Wait for the gate. When it opens, execute in ONE session per the checklist above.

---

### FOCUS CAMPAIGN FOR FUTURE AGENTS (non-avoidable heavy work)

**The repository name has TWO halves: "funding-conditioned volatility" AND "liquidation risk".** Every prior confirmatory campaign tested only ONE half at a time. The current rank-0 campaign (FCLR-VOL-FWD-02) addresses the **volatility half** via sequential forward accrual.

**After FCLR-VOL-FWD-02 completes**, the program will advance to the next forward look (FCLR-VOL-FWD-03, already frozen as sidecar, EXECUTE on/after 2027-02-08), then FCLR-VOL-FWD-04, etc. — each consuming one never-scored calendar month under αₖ = 0.05/(k·(k+1)).

**Simultaneously**, the liquidation-risk half has its own rank-0 campaigns in the frontier:
- `FCLR-LIQ-CONTAGION-001` (COMPLETED NOT_SUPPORTED)
- `FCLR-GAP-TRACKA-03` (COMPLETED DEPLOY_WITH_RECALIBRATION)
- `FCLR-SIGNAL-EXISTENCE-01/02` (COMPLETED NOT_SUPPORTED)
- `FCLR-JOINT-STRESS-REGIME-01` (COMPLETED NOT_SUPPORTED)
- `FCLR-JOINT-TAIL-DEPENDENCE-01` (COMPLETED NOT_SUPPORTED)

**All are TERMINAL.** The only way the liquidation-risk half reopens is via the four machine-checkable triggers above — **none of which can be agent-set or bypassed**.

**Therefore: The next agent CANNOT avoid doing the heavy work of FCLR-VOL-FWD-02 EXECUTE.** It is the sole remaining executable campaign. The program structure, gates, and handoff mechanics are all designed to make this unavoidable.

---

**Generated:** 2026-12-15T18:42:28Z
**Source:** `scripts/next_campaign_status.py`, `scripts/fclr_campaign_gate.py`, `research_state/experiment_frontier.json`, `research_state/hypothesis_registry.json`, `scripts/fclr_final_structural_closure.py`
**Next refresh due:** On/after 2027-01-08 when time gate opens
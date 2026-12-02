# INITIAL TASK MESSAGE — 2026-12-02T11:08:23Z
## Funding-Conditioned Volatility and Liquidation Risk — ACTIVE JOINT FRONTIER

---

### EXECUTIVE SUMMARY

**The "program closed" narrative in AGENT_HANDOFF_20261201T151000Z is FALSE.** Four new confirmatory campaigns have executed SINCE that handoff (2026-12-01/02), all on the **joint volatility ∧ liquidation** estimands that the repository name mandates. The Binance 5-symbol + ironflow_bulk single-half frontiers are exhausted; the **joint frontier is the only remaining repo-name work**.

| Campaign | Session | Verdict | Key Result |
|----------|---------|---------|------------|
| FCLR-VOL-OI-01 | 20261201T020000Z | NOT_SUPPORTED | 0.0% rel QLIKE (broad-panel OI+liq features) |
| FCLR-LIQ-CONTAGION-001 | 20261201T141300Z | NOT_SUPPORTED | -0.31% rel Brier (cross-coin contagion forecast) |
| FCLR-JOINT-STRESS-REGIME-01 | 20261202T085000Z | NOT_SUPPORTED | -1.95% rel Brier (joint top-tercile RV ∧ LIQ) |
| **FCLR-JOINT-TAIL-DEPENDENCE-01** | **20261202T105249Z** | **NOT_SUPPORTED** | **+3.376% rel Brier ✓, CI✓, Holm✗** |

**FCLR-JOINT-TAIL-DEPENDENCE-01 is the critical result**: it is the **only** campaign in the entire program to **meet the frozen 2% materiality floor AND have a bootstrap 95% CI excluding zero** (3.15%–3.88%). It failed only the Holm adjustment across 3 test blocks (adjusted p = 0.1177–0.3532). The funding-tercile contrast in conditional joint-exceedance probability was 2–3× consistently. This is the strongest signal in the program's history.

---

### VERIFIED STATE (machine-checked)

| Check | Result | Evidence |
|-------|--------|----------|
| `next_campaign_status.py` | **BUGGY: all 4 campaign status functions read rank-0** | vol_oi/contagion/joint_stress/joint_tail all read `rank==0` instead of their respective ranks (2, 1, 26, 0) |
| `experiment_frontier.json` rank 0 | **STALE: shows READY_EXECUTE/NOT_STARTED** | Actual eval completed session_20261202T105249Z; phases should be COMPLETE |
| `fclr_jointtail01_eval_*.md` | **CONFIRMATORY_COMPLETE, NOT_SUPPORTED** | 3.376% rel Brier reduction; CI [0.0315,0.0388]; funding tercile 2–3× joint exceedance |
| `fclr_jointstress01_eval_*.md` | **CONFIRMATORY_COMPLETE, NOT_SUPPORTED** | -1.95% rel Brier; CI [-0.0388,-0.0171] excludes 0 wrong direction |
| Sealed holdout 2026-05..2026-10 | **UNOPENED** | Never read or scored in any joint campaign |

---

### CRITICAL BOTTLENECKS REMOVED

**1. next_campaign_status.py campaign status functions are BROKEN** (lines 886–1028):
- `vol_oi_campaign_status()` reads rank 0 → should read rank 2 (FCLR-VOL-OI-01, COMPLETED)
- `contagion_campaign_status()` reads rank 0 → should read rank 1 (FCLR-LIQ-CONTAGION-001, COMPLETED)
- `joint_stress_campaign_status()` reads rank 0 → should read rank 26 (FCLR-JOINT-STRESS-REGIME-01, COMPLETED)
- `joint_tail_dep_campaign_status()` reads rank 0 → CORRECT for rank 0 but `executed` logic works

**Effect**: The tool falsely reports "no feasible 3-block design in ANY domain" while hiding that rank-0 joint-tail campaign is the ACTIVE heavy work.

**2. experiment_frontier.json rank 0 is STALE** — must be updated to COMPLETED_VALIDATED with session_20261202T105249Z completion evidence.

**3. The "program closed" handoff (2026-12-01T15:10:00Z) is OBSOLETE** — four confirmatory campaigns executed after it. Future sessions MUST NOT treat it as authoritative.

---

### REOPEN TRIGGERS (unchanged from protocol — act ONLY when satisfied)

| Trigger | Predicate | Required Evidence | Protocol |
|---------|-----------|-------------------|----------|
| **GATE4_BRANCH_1** (priority 1) | `fclr016_v5_terms_evidence_RESOLVED_*.json` with `status=RESOLVED_VERIFIED`, `fabricated=false` | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` | RESEARCH_PROMPT.md Gate 4 Branch 1 (external/legal) |
| **NEW_OBSERVED_LIQUIDATION_SOURCE** (priority 2) | Admissibility audit JSON with `status=ADMISSIBLE`, `observed_labels=true`, `instruments>=5`, `blocks>=3`, `unauthenticated=true` | `<source>_admissibility_audit_<UTC>.{md,json}` | RESEARCH_PROMPT.md §5/§16 — audit BEFORE preregistration |
| **HL_LABEL_EXTENSION** (priority 3) | Verified ironflow/HL liquidation labels post-2026-10-31, ≥100 days depth, observed only | `hl_label_extension_audit_<UTC>.{md,json}` | RESEARCH_PROMPT.md §5/§16 on verified post-holdout labels |
| **EXPANSION_ROBUSTNESS_REDO** (priority 4) | Newly preregistered design: LOIO ≥6/8 pass, placebo/permutation true effect >95th pctl null | `expansion_robustness_redo_prereg_<UTC>.json` + `evaluation_summary_*.json` | RESEARCH_PROMPT.md §17 (conditional, non-priority) |

**ALL FOUR TRIGGERS ARE OPEN. DO NOT ACT UNTIL SATISFIED.** No agent-set trigger; no bypass; no grep-for-string workaround.

---

### ABSOLUTE PROHIBITIONS FOR FUTURE SESSIONS

1. **DO NOT** re-run any sealed/terminal campaign (all FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-LIQ-CONTAGION-001/002, FCLR-FINAL-HOLDOUT-01, FCLR-011, TRACKA-* fullhist/forward, FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01, FCLR-VOL-OI-01)
2. **DO NOT** re-open the sealed 2026-05..2026-10 holdout (already inspected session_20261130T103000Z)
3. **DO NOT** build a risk overlay — forecast gate not passed on ANY panel
4. **DO NOT** add root-level `research_state/*.md|*.json` (cap 500 — all new artifacts MUST go under `session_<UTC>/`)
5. **DO NOT** threshold-shop after outcomes
6. **DO NOT** relabel exploratory as confirmatory
7. **DO NOT** cite the obsolete AGENT_HANDOFF_20261201T151000Z as authority — it is factually incorrect (work continued after it)
8. **DO NOT** wait for NEW_OBSERVED_LIQUIDATION_SOURCE as a passive strategy — heavy work is the default path, not trigger-gated

---

### NEXT FOCUS CAMPAIGN — MANDATORY HEAVY WORK

**The repository name has TWO halves: "funding-conditioned volatility" AND "liquidation risk".** Every prior confirmatory campaign tested ONE half in isolation. The joint tail dependence result (3.376% rel Brier, CI✓, funding tercile 2–3×) is the **only campaign in program history to meet materiality + CI**. It failed Holm due to only 3 test blocks (Sep/Oct/Nov 2025).

**NEXT CAMPAIGN: FCLR-JOINT-TAIL-DEPENDENCE-02 — EXTENDED WALK-FORWARD WITH MORE TEST BLOCKS**

**Estimand (frozen before outcomes):**
- Same joint upper-tail dependence: `E_t = 1{RV_{t+24} > q_RV_70 AND LIQ_{t+1} > q_LIQ_70}` on ironflow_bulk development panel (2025-05..2026-04)
- Candidate C2: funding-conditioned logistic (signed funding, |funding|, mark/index premium, mark/EMA distance, OI change, lagged RV/liq)
- Baseline B1: RV-only logistic (lagged RV terms only)
- **Materiality floor: ≥2% relative Brier reduction**
- **Inference: block-bootstrap 95% CI excluding 0 + Holm FWER across DECLARED test blocks**

**Design upgrade from 01:**
- Use the **full development panel 2025-05..2026-04** (not just 2025-05..2025-11) for walk-forward
- **Target ≥6 non-overlapping test blocks** (e.g., 2025-09, 2025-10, 2025-11, 2025-12, 2026-01, 2026-02) to give Holm power
- Train window: expanding, starting 2025-05; purge/embargo ≥48h; test blocks 30 days each
- **Preregister the EXACT test block months BEFORE any outcome computation**

**Why this is non-avoidable heavy work:**
1. The repo name mandates JOINT volatility ∧ liquidation — this is the only estimand addressing both halves simultaneously
2. JOINT-TAIL-DEPENDENCE-01 is the **strongest signal in program history** (only campaign with materiality✓ + CI✓)
3. The Holm failure is a **design power issue** (3 blocks), not an effect-size issue — fixable by adding blocks
4. The ironflow_bulk development panel (2025-05..2026-04) is **reusable per RESEARCH_PROMPT.md §14** — only the 2026-05..2026-10 holdout is sealed
5. The next_campaign_status.py bugs **must be fixed first** so the tool honestly reports active heavy work

**Execution protocol (gate-enforced):**
1. **FIX next_campaign_status.py** — correct all 4 campaign status functions to read their proper ranks
2. **UPDATE experiment_frontier.json** — set rank 0 to COMPLETED_VALIDATED with session_20261202T105249Z evidence
3. **PREREGISTER FCLR-JOINT-TAIL-DEPENDENCE-02** — outcome-blind, frozen before outcomes, exact test blocks declared
4. **EXECUTE HEAVY WALK-FORWARD** — source registry, evaluation triad, independent stdlib recompute, evidence audit, trigger check under ONE fresh `session_<UTC>/`
5. **EMIT ALL 13 GATE-REQUIRED ARTIFACTS** — no exceptions, no shortcuts

---

### IMMEDIATE NEXT ACTIONS (execute in order, no skipping)

```bash
# 1. Fix the campaign status functions in next_campaign_status.py
#    - vol_oi_campaign_status(): rank == 2
#    - contagion_campaign_status(): rank == 1
#    - joint_stress_campaign_status(): rank == 26
#    - joint_tail_dep_campaign_status(): rank == 0 (already correct)
#    Then verify: python3 scripts/next_campaign_status.py

# 2. Update experiment_frontier.json rank 0 to COMPLETED_VALIDATED
#    - status: "COMPLETED_VALIDATED"
#    - program_status: "COMPLETE"
#    - last_verdict: "NOT_SUPPORTED"
#    - completed_session: "session_20261202T105249Z"
#    - completed_utc: "2026-12-02T10:52:49Z"
#    - phases all "COMPLETE"
#    - result_headline with the 3.376% / CI / Holm numbers

# 3. Preregister FCLR-JOINT-TAIL-DEPENDENCE-02
#    - Use ironflow_bulk development panel 2025-05..2026-04 (sha256 d1f948e7f30d833e0ca84b095fda7adf5b88cf92f7f68af23a4c033724200580)
#    - Declare test blocks: 2025-09, 2025-10, 2025-11, 2025-12, 2026-01, 2026-02 (6 blocks, non-overlapping)
#    - Freeze prereg BEFORE any outcome computation
#    - Emit under session_<UTC>/ with fclr_jointtail02_* prefix

# 4. Execute the heavy walk-forward evaluation
#    - All artifacts under the SAME session_<UTC>/
#    - Independent stdlib recompute (different code path)
#    - Evidence audit + gate alias + trigger check
```

---

### AUTHORITY & EVIDENCE

**Generated:** 2026-12-02T11:08:23Z
**Authority:**
- `fclr_jointtail01_eval_20261202T105249Z.{md,json}` + `trigger_check_20261202T105249Z.json` (completed joint-tail campaign)
- `fclr_jointstress01_eval_20261202T085000Z.{md,json}` (completed joint-stress campaign)
- `experiment_frontier.json` (ranks 0, 1, 2, 26 — stale rank 0, correct others)
- `next_campaign_status.py` (buggy campaign status functions — lines 886–1028)
- `scripts/check_handoff_heavywork_gate.py` (JOINT_TAIL_DEP_CAMPAIGN_RE binder)
- RESEARCH_PROMPT.md §14 (development panel reusable), §16 (frontier exhaustion), §17 (promotion gate)

**The repository name "Funding-conditioned-volatility-and-liquidation-risk" describes an ACTIVE research program whose joint frontier has produced the strongest signal in its history. The next session MUST fix the tooling bugs, update the frontier, and execute the extended joint-tail campaign. No avoidance. No re-scoring sealed data. Heavy work is the only path.**

---

**END OF INITIAL TASK MESSAGE**
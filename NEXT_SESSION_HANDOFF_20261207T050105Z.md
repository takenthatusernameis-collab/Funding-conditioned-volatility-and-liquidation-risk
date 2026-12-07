# NEXT SESSION HANDOFF — 2026-12-07T05:01:05Z
**Repository**: Funding-conditioned-volatility-and-liquidation-risk
**Priority**: TRACKA liquidation-risk campaign closure — resolve GAP-TRACKA-03 INCONCLUSIVE
**Status**: CLOSED_TERMINAL with 4 reopen triggers; active campaign blocked on recompute reconciliation

---

## 🎯 IMMEDIATE MISSION (Non-negotiable)
**Close FCLR-GAP-TRACKA-03-20261203T150907Z** by completing the independent recompute reconciliation that is currently blocking the campaign verdict.

### Current Blockade
- **Eval gate verdict**: PASS (CI excludes zero, materiality met, Holm passes)
- **Recompute point estimates**: DISAGREE with eval
  - Eval C2-B1 cindex diff: **+0.0348** (rel +5.55%)
  - Recompute C2-B1 cindex diff: **+0.0185** (bootstrap mean: +0.0177)
  - Eval C2 logloss: **0.343** | Recompute C2 logloss: **0.255**
  - Both bootstrap CIs exclude zero, but point-estimate gap is material
- **Verdict**: INCONCLUSIVE — "pending independent recompute completion and eval/recompute C2 gap reconciliation"

### Required Work (Heavy Lifting — No Shortcuts)
1. **Root-cause the eval↔recompute divergence** in `research_state/session_20261205T094534Z/`:
   - Compare `fclr_gapt03_eval_*.py` vs `fclr_gapt03_recompute_*.py` implementations
   - Check estimator differences (eval: fixed-sign Newton-Raphson logistic MLE; recompute: stdlib/numpy vectorized rolling)
   - Verify data splits, feature engineering, scaling, purging identical
   - Run per-fold reconciliation (`fclr_gapt03_perfold_reconciliation_*.json` exists — extend it)
   - Run point-estimate reconciliation (`fclr_gapt03_recompute_pointest_reconciliation_*.json` exists — extend it)

2. **Produce a unified reconciliation artifact** that either:
   - Confirms eval is correct and recompute has a bug → document fix, re-run recompute
   - Confirms recompute is correct and eval has a bug → document fix, re-run eval
   - Identifies a genuine methodological difference → document it, decide which is canonical per protocol

3. **Finalize campaign verdict** — only after reconciliation is complete and both eval + recompute agree within tolerance.

---

## 🔒 REOPEN TRIGGERS (Do Not Touch Unless Satisfied)
Per `fclr_final_structural_closure_20261201T150911.json`, program reopens **only** via these 4 registry entries — never agent-set, never bypassed:

| Priority | Trigger | Required Evidence | Status |
|----------|---------|-------------------|--------|
| 1 | **GATE4_BRANCH_1** | `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` (human/legal attestation, `fabricated=false, status=RESOLVED_VERIFIED`) | OPEN |
| 2 | **NEW_OBSERVED_LIQUIDATION_SOURCE** | `<source>_admissibility_audit_<UTC>.{md,json}` with `blocks≥3, complete_month≥1, instruments≥5, observed_labels=true, unauthenticated=true, status=ADMISSIBLE` | OPEN |
| 3 | **HL_LABEL_EXTENSION** | `hl_label_extension_audit_<UTC>.{md,json}` with verified post-2026-10-31 Hyperliquid perpetuals labels, min 100-day depth | OPEN |
| 4 | **EXPANSION_ROBUSTNESS_REDO** | Newly preregistered design meeting §17 promotion (LOIO ≥6/8, placebo/permutation true effect >95th percentile) — **never re-score sealed 19.04%** | OPEN |

**Do not work on these.** They require external evidence or new preregistrations. The only actionable work is the GAP-TRACKA-03 reconciliation above.

---

## 📁 KEY ARTIFACTS TO READ FIRST
```
research_state/session_20261205T094534Z/
├── fclr_gapt03_eval_20261205T094534Z.json          # Eval results (gate PASS)
├── fclr_gapt03_eval_20261205T094534Z.py            # Eval implementation
├── fclr_gapt03_recompute_20261205T094534Z.json     # Recompute results (divergent)
├── fclr_gapt03_recompute_20261205T094534Z.py       # Recompute implementation
├── fclr_gapt03_perfold_reconciliation_20261206T130000Z.json  # Partial per-fold
├── fclr_gapt03_recompute_pointest_reconciliation_unified_20261206T125819Z.json  # Partial point-est
├── fclr_gapt03_prereg_20261205T094534Z.json        # Frozen prereg (FROZEN_PRE_OUTCOMES)
├── fclr_gapt03_source_registry_20261205T094534Z.json  # Data provenance
└── trigger_check_20261205T094534Z.json             # Confirms heavy work executed
```

---

## ⚠️ BOUNTY: BOTTLENECK REMOVAL
If you find **multiple sessions blocked** (e.g., eval vs recompute divergence appears in other campaigns), apply the same reconciliation protocol systematically:
- FCLR-LIQ-EXPANSION-RECOMPUTE (2026-11-14) — check `recompute_independent.py` vs eval
- FCLR-FWD-VOL-2025-DISJOINT-CORRECTED-AUDIT — check audit vs original
- Any campaign with "INCONCLUSIVE" or "UNEXPLAINED" verdict in final structural closure

**Standard reconciliation protocol**:
1. Load both implementations side-by-side
2. Diff: data loading, splits, features, scaling, estimator, prediction, metric computation
3. Run on identical data (frozen panel hash-verified)
4. Produce unified JSON with `all_checks_match: true` or documented differences
5. Update campaign verdict only after agreement

---

## 🚀 NEXT FOCUS CAMPAIGN (Post-GAP-TRACKA-03)
Once GAP-TRACKA-03 resolves, the **only** path forward for heavy work is Trigger 4: **EXPANSION_ROBUSTNESS_REDO**.
- Preregister a **new design** (not a re-score) meeting §17 promotion:
  - LOIO ≥ 6 of 8 subsets pass
  - Placebo/permutation: true effect > 95th percentile of null
  - Basis: `H_tracka_hl_expansion_robustness` (currently sealed FRAGILE at 19.04%)
- This is a **fresh confirmatory campaign** — not a continuation.

**Do not start this until GAP-TRACKA-03 is closed.** The structural closure explicitly forbids re-scoring the sealed result.

---

## ✅ DEFINITION OF DONE FOR THIS HANDOFF
- [ ] Eval↔recompute divergence root-caused and documented
- [ ] Unified reconciliation artifact produced with `all_checks_match: true`
- [ ] Campaign verdict updated from INCONCLUSIVE → {PASS | FAIL | INADMISSIBLE} with evidence
- [ ] No work done on reopen triggers 1-4 (they remain OPEN, correctly)
- [ ] Handoff updated with next session timestamp if further work needed

---

**Generated**: 2026-12-07T05:01:05Z
**Next session should start here** — read the artifacts above, run the reconciliation, close the campaign.
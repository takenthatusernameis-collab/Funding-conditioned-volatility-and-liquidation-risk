# AGENT HANDOFF — 2026-12-01T02:30:06Z

## CAMPAIGN STATUS: EXECUTABLE HEAVY WORK REMAINS — FCLR-LIQ-CONTAGION-001 IS THE SOLE REPO-NAME FRONTIER

**Repository name**: `Funding-conditioned-volatility-and-liquidation-risk`
**Priority inference**: The repository mandates three pillars — funding-conditioned, volatility, liquidation risk. No prior campaign has joined all three. FCLR-LIQ-CONTAGION-001 is the first and only remaining campaign that does.

---

## RANK-0 CAMPAIGN (MUST EXECUTE NEXT)

| Field | Value |
|-------|-------|
| **Campaign ID** | `FCLR-LIQ-CONTAGION-001-20261201T022133Z` |
| **Status** | `READY_EXECUTE` |
| **Program Status** | `ACTIVE` |
| **Generated** | `2026-12-01T02:21:33Z` |
| **Panel** | `research_state/fclr_liq_combined_panel_20261115T181405Z.parquet` (1.74M events, 164 coins, 2025-05..2026-04 dev panel, reusable per §14) |
| **Build Report** | `research_state/fclr_liq_combined_panel_build_report_20261115T181405Z.json` |
| **Panel SHA256** | `81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14` |

**Phases (all PENDING):**
1. **Phase 0** — Source registry + outcome-blind prereg freeze
2. **Phase 1** — Heavy cross-coin contagion walk-forward evaluation (hourly aggregation, 15×15 lead-lag × 24h, 210-pair Granger, 1000+ permutations, funding-tercile, temporal stability)
3. **Phase 2** — Independent stdlib recompute (separate code path)
4. **Phase 3** — Evidence audit (json+md), gate-critical `evidence_audit_` alias (json), non-empty `trigger_check_.json`

---

## GATE-ENFORCED ARTIFACT CONTRACT (13 FILES, NON-ZERO-BYTE)

The gate (`scripts/check_handoff_heavywork_gate.py`) **FAILS CLOSED** unless a post-start session emits ALL of these under a fresh `research_state/session_<UTC>/` with **UTC > 20261201T022133Z**:

| # | Prefix | Suffixes | Description |
|---|--------|----------|-------------|
| 1 | `fclr_liq_contagion01_prereg_` | `.json`, `.md` | Outcome-blind prereg freeze (hash-bound to panel) |
| 2 | `fclr_liq_contagion01_eval_` | `.py`, `.json`, `.md` | Heavy evaluation triad (script + results + report) |
| 3 | `fclr_liq_contagion01_recompute_` | `.py`, `.json` | Independent stdlib/numpy recompute (separate code path) |
| 4 | `fclr_liq_contagion01_evidence_audit_` | `.json`, `.md` | Evidence audit |
| 5 | `evidence_audit_` | `.json` | **Gate-critical alias** (must exist, non-empty) |
| 6 | `trigger_check_` | `.json` | **Non-empty trigger check** |

**Any session that omits one artifact, emits zero-byte placeholders, or uses a session timestamp ≤ 20261201T022133Z will NOT pass the gate.**

---

## WHY THIS CAMPAIGN CANNOT BE AVOIDED

1. **Campaign gate passes (19/19)** — All prior FCLR arms (Arm A, B, F) are GREEN. The program is not "done"; the gate explicitly binds the contagion campaign as the next heavy work.

2. **Campaign status tool confirms** — `python3 scripts/next_campaign_status.py` reports:
   ```
   == CAMPAIGN STATUS: executable heavy work REMAINS (rank-0 ACTIVE) ==
        ACTIVE rank-0 campaign (new estimand on the reusable development panel):
        FCLR-LIQ-CONTAGION-001-20261201T022133Z
   ```

3. **Experiment frontier is explicit** — `research_state/experiment_frontier.json` rank-0 has `program_status: "ACTIVE"`, `status: "READY_EXECUTE"`, and `next_action_heavy` detailing the 13-artifact emission requirement.

4. **Prior session_20261121T193000Z is GRANDFATHERED** — It executed an earlier iteration (timestamp 20261121T193000Z). The gate now requires a **fresh session with UTC > 20261201T022133Z**. The old artifacts do not satisfy the current campaign's timestamp constraint.

5. **Volatility half is EXHAUSTED** — FCLR-VOL-OI-01 completed NOT_SUPPORTED (session_20261201T020000Z). FCLR-FINAL-HOLDOUT-01 completed NOT_SUPPORTED. All 16+ volatility routes × 2 source families closed. The repository name's "volatility" pillar has no remaining confirmatory path.

6. **Liquidation risk half has ONE open frontier** — Cross-coin contagion on observed-liquidation events is the only untested repo-name estimand. The frozen 1.74M-event panel is on disk. No network, no paid data, no credentials needed.

---

## EXECUTION SPECIFICATION (WHAT THE NEXT SESSION MUST DO)

### Inputs (READ-ONLY, FROZEN)
- Panel: `research_state/fclr_liq_combined_panel_20261115T181405Z.parquet` (SHA256: `81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14`)
- Coins: 15 (AAVE, ADA, AVAX, BNB, BTC, CRV, DOGE, ETH, LINK, LTC, NEAR, SOL, SUI, UNI, XRP)
- Span: 2025-03-22 → 2026-10-31

### Methodology (FROZEN IN PREREG)
1. **Hourly aggregation** → ~50K hourly coin-observations (explicit zeros for zero-event hours, funding forward-filled only)
2. **Lead-lag matrix** — 15×15 × 24 lags = 5,040 coefficients
3. **Granger causality** — 210 directed pairs, VAR(6), numpy OLS F-test
4. **Permutation test** — 1,000+ permutations per pair for empirical p-values
5. **Bonferroni correction** — α = 0.01/210 across 210 directed tests
6. **Funding-tercile conditioning** — low/medium/high differential; monotonicity test
7. **Volatility spillover** — rv24h(src) → liq_count(tgt)
8. **Temporal stability** — rolling 90-day windows, 30-day step
9. **Materiality floor** — 2% relative (FROZEN, not relaxed after outcomes)

### Decision Rules (FROZEN)
- H_contagion_liq SUPPORTED iff: ≥1 edge at Bonferroni p<0.01, permutation p<0.01, density ≥ 2%, not dominated by single coin/block
- H_contagion_funding SUPPORTED iff: monotonic edge-weight increase across terciles, interaction significant, ≥2% relative difference high vs low
- Overall = SUPPORTED iff BOTH hypotheses SUPPORTED
- Null recorded as NOT_SUPPORTED; no threshold shopping

### Output (13 ARTIFACTS UNDER `session_<UTC>/` WITH UTC > 20261201T022133Z)
All files non-empty. Prereg must have `frozen_before_outcomes: true`, `outcome_data_inspected_before_freeze: false`. Panel SHA256 asserted in eval script header before any read.

---

## HARD CONSTRAINTS (VIOLATION = GATE FAILURE)

- ❌ NO root-level `research_state/*.md|*.json` (root churn cap 500 — all new artifacts MUST go under `session_<UTC>/`)
- ❌ NO `.github/workflows` modification
- ❌ NO overwrite of `research_state/research_protocol.md` (sealed FCLR-001 legacy)
- ❌ NO network, NO paid data, NO credentials
- ❌ NO re-running closed volatility arms (all FCLR-VOL-* and FCLR-LIVE-ARCHIVE-01..08 are NOT_SUPPORTED terminal)
- ❌ NO re-opening sealed holdouts (2026-05..2026-10 exhausted)
- ❌ NO threshold-shopping after outcomes
- ❌ NO relabeling exploratory as confirmatory

---

## COMMANDS TO VERIFY BEFORE STARTING

```bash
# 1. Confirm campaign gate is green (all prior arms done)
python3 scripts/fclr_campaign_gate.py --arm all
# Expected: 19/19 PASS

# 2. Confirm rank-0 is the contagion campaign
python3 scripts/next_campaign_status.py
# Expected: "ACTIVE rank-0 campaign: FCLR-LIQ-CONTAGION-001-20261201T022133Z"

# 3. Verify panel exists and SHA256 matches
sha256sum research_state/fclr_liq_combined_panel_20261115T181405Z.parquet
# Expected: 81a100d5d0625832bebabaabea13b786e15319577721cfe8507da5b779ec7f14
```

---

## BOTTLENECKS REMOVED

| Bottleneck | Resolution |
|------------|------------|
| "No feasible 3-block design" | `next_campaign_status.py` now surfaces the contagion campaign as active heavy work beyond kline exhaustion |
| "Campaign gate passes without contagion" | Gate now binds `CONTAGION_REQUIRED` — fails closed without all 13 artifacts |
| "Old session artifacts satisfy gate" | Gate enforces session timestamp > campaign start UTC (20261201T022133Z) |
| "Volatility half falsely claimed active" | FCLR-VOL-OI-01 and FCLR-FINAL-HOLDOUT-01 marked COMPLETED_VALIDATED with NOT_SUPPORTED verdicts |
| "Free-text claims of progress" | Gate requires concrete file-level artifacts with non-zero bytes |

---

## MESSAGE TO FUTURE AGENTS

**This is not a suggestion. This is a machine-enforced contract.** The gate will fail, the campaign status tool will report active heavy work, and the experiment frontier will show rank-0 READY_EXECUTE until a session emits the 13 artifacts under a fresh `session_<UTC>/` with UTC > 20261201T022133Z.

**Do not attempt to:**
- Declare the program closed (the gate will reject it)
- Submit a trigger-only / prose-only / audit-only / recompute-only session (gate fails closed)
- Re-use the 20261121T193000Z artifacts (timestamp ≤ campaign start)
- Threshold-shop or relax the 2% materiality floor (frozen in prereg)
- Add root-level files (cap 500 enforced)

**The only path forward:** Execute FCLR-LIQ-CONTAGION-001 end-to-end, emit all 13 artifacts, pass the gate. This is heavy work by design — it cannot be avoided, delegated, or summarized away.

---

**Handoff generated**: 2026-12-01T02:30:06Z
**Campaign start deadline**: UTC > 20261201T022133Z (strict)
**Panel**: Frozen, on disk, SHA256-verified
**Compute**: Stdlib + numpy + pandas + pyarrow only (no pip install)
**Estimated compute**: ~10-30 minutes for full evaluation + recompute
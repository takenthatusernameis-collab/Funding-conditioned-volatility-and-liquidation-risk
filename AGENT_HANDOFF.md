# AGENT HANDOFF — 2026-12-16T09:34:50Z
## Funding-conditioned-volatility-and-liquidation-risk — Next Session Initial Task

---

### REPOSITORY PRIORITY (from name)
**Track C (Forward Volatility)** — `FCLR-VOL-FWD-02` sequential forward look 2 is the only active experimental track with a defined path to decision-grade evidence. Track A (liquidation risk) is **structurally blocked** with zero admissible unauthenticated sources after exhaustive search.

---

### CURRENT PROGRAM STATE: `CLOSED_TERMINAL` (fclr_final_structural_closure_20261201T150911.json)

| Track | Status | Verdict | Blockers |
|-------|--------|---------|----------|
| **Track A (Observed Liquidations)** | `STRUCTURALLY_BLOCKED` | No admissible source | 22 candidates probed, 0 GO; Binance 404/451, Bybit/OKX no census, HF datasets fail §16 minima |
| **Track B (Funding/Volatility)** | `EXHAUSTED` | NOT_REPLICATED / INCONCLUSIVE / FRAGILE | All designs consumed; no §17 promotion met |
| **Track C (Forward Volatility)** | `PREP_FROZEN` | `FCLR-VOL-FWD-02` awaiting EXECUTE | **Date-gated: EXECUTE on/after 2027-01-08** |

---

### FOUR REOPEN TRIGGERS (all OPEN, priority order)

1. **GATE4_BRANCH_1** (Priority 1) — **EXTERNAL/LEGAL BOTTLENECK**
   - Required: `research_state/fclr016_v5_terms_evidence_RESOLVED_<UTC>.json` with `status=RESOLVED_VERIFIED`, `fabricated=false`, human/legal attestation
   - Current: only `*_BLOCKED_20261108T014835Z.json` exists
   - **Agent cannot satisfy** — requires external action

2. **NEW_OBSERVED_LIQUIDATION_SOURCE** (Priority 2) — **EXHAUSTED**
   - Required: §16 admissibility audit proving ≥5 instruments, ≥1 complete month OR ≥3 non-overlapping 30-day blocks, unauthenticated, provenance+license, venue-consistent perpetual-futures liquidation events
   - Structural exhaustion confirmed 2026-11-14: 0/22 candidates admissible

3. **HL_LABEL_EXTENSION** (Priority 3) — **DATA DEPTH INSUFFICIENT**
   - Required: Hyperliquid ≥100d depth post-2026-10-31 observed liquidation labels
   - Current: HL forward labels end 2026-10-31; 2026-11+ depth ~12d

4. **EXPANSION_ROBUSTNESS_REDO** (Priority 4) — **CONDITIONAL**
   - Required: Newly preregistered design meeting §17 promotion (LOIO ≥6/8, placebo/permutation >95th percentile)
   - Basis: `H_tracka_hl_expansion_robustness` sealed FRAGILE (19.04% result forbidden from re-scoring)

---

### IMMEDIATE ACTIONABLE WORK: **NONE** (all paths blocked or date-gated)

**Do not start polling, repeated probes, or status-only sessions.**

---

### NEXT HEAVY WORK CAMPAIGN (when date gate opens)

**Campaign ID:** `FCLR-VOL-FWD-02-EXECUTE-20270108`
**Trigger:** `2027-01-08T00:00:00Z` (panel_end + 7d maturity buffer for 168h horizon)
**Phase:** EXECUTE (prereg frozen 2026-12-15T16:45:49Z, `FROZEN_PRE_OUTCOMES`)

#### Required EXECUTE Actions (single session, no outcome peeking before freeze):
1. **Re-verify complete panel** — Backfill manifest `research_state/session_20261215T164418Z/fclr_volfwd_backfill_manifest_20261215T164418Z.json` must show `complete: true` for 5 symbols (BTCUSDT, ETHUSDT, BNBUSDT, SOLUSDT, XRPUSDT) over 2026-10-15..2027-01-07
2. **Premium QC re-check** — Median \|close\| ≤ 0.05 per cell over complete panel (PREP: 290 cells, 0 flagged, max 0.000603)
3. **Run frozen estimator** — Train-only standardization + train-only Duan smearing back-transform (identical to FCLR-VOL-FWD-01 / BACKFILL-01; `fit_sealed` forbidden)
4. **Primary test** — C2 vs B1 paired QLIKE at 24h, sequential alpha_2 = 0.008333..., Holm trivial (1 test)
5. **Bootstrap CI** — Joint time-block (UTC day) resampling across symbols, paired diffs, 2000 reps, seed 20261114
6. **Verdict per prereg** — `SUPPORTED_FORWARD_PILOT` iff: rel_reduction_pct ≥ 2% AND bootstrap 95% CI upper < 0 AND Holm adj p < 0.008333...; else `NOT_SUPPORTED`; `INCONCLUSIVE` only for lineage/coverage failure
7. **Status ceiling** — Maximum `FORWARD_LOOK_2_PILOT_COMPLETE` (<3 claim-worthy blocks per RESEARCH_PROMPT §14); never `FORECAST_GATE_PASSED` or `CONFIRMATORY_COMPLETE` from this look alone

#### Artifacts to Produce (atomic write, no partials):
- `research_state/fclr_volfwd_eval_<UTC>.json` + `.md`
- `research_state/fclr_volfwd_evidence_audit_<UTC>.json` + `.md`
- `research_state/evaluation_summary_FCLR-VOL-FWD-02-<UTC>.json` + `.md`
- Update `fclr_final_structural_closure` registry with new row

---

### VERIFICATION GATES (run before claiming progress)

```bash
# 1. Confirm no valid Gate 4 trigger (must remain NONE)
python3 -c "import glob; print(len(glob.glob('research_state/fclr016_v5_terms_evidence_RESOLVED_*.json')))"

# 2. Confirm structural closure tests pass
python3 -m pytest tests/test_fclr_final_structural_closure.py -v

# 3. Confirm Gate 4 blocker resolution tests pass
python3 -m pytest tests/test_fclr019_gate4_evidence_bundle_index.py tests/test_fclr020_gate4_readiness_action_matrix.py tests/test_fclr021_gate4_blocker_resolution_checklist_validator.py tests/test_fclr022_gate4_blocker_resolution_evidence_preflight.py -v

# 4. Confirm next campaign status (expect: no feasible 3-block design)
python3 scripts/next_campaign_status.py
python3 -m pytest tests/test_next_campaign_status.py -v
```

---

### BOTTLENECK REMOVAL STATUS

| Bottleneck | Removable by Agent? | Status |
|------------|---------------------|--------|
| GATE4_BRANCH_1 (legal attestation) | **NO** | External dependency |
| Track A data source | **NO** | Exhaustively proven impossible |
| HL label depth | **NO** | Time-dependent (wait for 2027-Q2+) |
| Date gate (2027-01-08) | **NO** | Wall-clock constraint |
| **EXECUTE work** | **YES** | **Only agent-removable heavy work** |

---

### DIRECTIVE FOR NEXT AGENT

**If current UTC < 2027-01-08:** Exit immediately. No work can be done. The program is correctly closed. Any session claiming progress before the date gate is performing theater.

**If current UTC ≥ 2027-01-08 AND panel complete:** Execute the EXACT campaign above. Do not deviate. Do not inspect outcomes before freeze. Do not promote beyond `FORWARD_LOOK_2_PILOT_COMPLETE`.

**If panel incomplete:** Log the gap, do not fabricate. The prereg requires `complete: true` at EXECUTE.

---

### SESSION BOUNDARY

This handoff is the **single durable artifact** for the next session. No other context carries forward. Read `fclr_final_structural_closure_20261201T150911.json` and `fclr_volfwd_prereg_20261215T164418Z.json` as the frozen contracts.

**Generated:** 2026-12-16T09:34:50Z
**Expires:** 2027-01-08T00:00:00Z (or when a valid reopen trigger appears)
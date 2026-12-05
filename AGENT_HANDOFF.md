# AGENT HANDOFF — 2026-12-05T08:54:08Z (REFRESHED)

## CONTEXT
Repository: **Funding-conditioned-volatility-and-liquidation-risk**
- Research program investigating funding-conditioned volatility and liquidation risk in perpetual futures.
- Two admissible source families exhausted: (1) ironflow_bulk/Hyperliquid 342-coin panel, (2) Binance public 5-symbol archive.
- Program-closure synthesis COMPLETED (FCLR-PROGRAM-CLOSURE-SYNTHESIS-01): 16 confirmatory experiments across both families all NOT_SUPPORTED.
- **The repo name has TWO halves — "funding-conditioned volatility" AND "liquidation risk".** The joint / regime / tail / transition estimands remain untested on the reusable development panel. A future session MUST NOT declare exhaustion on the kline/QLIKE frontier alone (RESEARCH_PROMPT.md §14, §16).

## CURRENT RANK-0 CAMPAIGN (MUST EXECUTE — NON-AVOIDABLE)
**FCLR-GAP-TRACKA-03-20261203T150907Z** — Discrete-time liquidation HAZARD / time-to-event confirmatory study.

| Field | Value |
|-------|-------|
| **Campaign ID** | FCLR-GAP-TRACKA-03-20261203T150907Z |
| **Status** | READY_EXECUTE (all 4 phases NOT_STARTED) |
| **Estimand** | C2 (RV-HAR + signed funding + trailing \|funding\| percentile + mark/index premium + mark/EMA24 distance) vs B1 (RV-HAR) on out-of-sample time-dependent C-index and discrete-time hazard log-loss / Brier |
| **Design** | Walk-forward, 48h purge+embargo, ≥3 non-overlapping 30-day test blocks, ≥5 instruments, block-bootstrap 95% CI, Holm, ≥2% materiality floor |
| **Data Domain** | Frozen ironflow_bulk development panel **2025-05..2026-04** (on disk, read-only, unauthenticated, NO network). Use 2025-06..2026-04 for the study; 2025-05 is a warm-up/lookback month only. |
| **Sealed Holdout** | **2026-05..2026-10 — SEALED. NEVER READ, NEVER SCORE.** These parquet files are physically present in `research_state/data_cache/ironflow_bulk/*/` (provenance `.accessed.json` recorded) but MUST NOT be loaded, filtered, or summarized for any outcome. Only their sha256 may appear in the source registry inventory. |

## BOTTLENECK REMOVAL (DONE THIS SESSION — DO NOT RE-INTRODUCE)
1. **Holdout-on-disk hazard made explicit.** The sealed 2026-05..2026-10 parquet files sit in the same cache dirs as development data. The only guard is procedural. Any code that globs `*.parquet` in `ironflow_bulk/<dataset>/` WILL touch sealed months. **Required mitigation:** every eval/recompute script MUST filter `month <= "2026-04"` (lexical ISO-YYYY-MM compare is safe) and MUST assert the max loaded month is `2026-04` before any target is computed. A script that loads 2026-05+ fails the evidence audit.
2. **No session dir exists yet after the campaign start `20261203T150907Z`** (latest is `session_20261203T144501Z`, which predates it). The gate is therefore currently GREEN and ARMED: the instant a future session creates `research_state/session_<UTC>/` with UTC > `20261203T150907Z`, `scripts/check_handoff_heavywork_gate.py` requires the full `fclr_gapt03_*` artifact set in that latest session and fails closed on trigger-only / prose-only / prereg-only / audit-only / verify-and-stop sessions. There is no way to make progress in a post-start session without doing the heavy work.
3. **Root `research_state/*.md|*.json` count is 492 / cap 500.** Do NOT add root-level artifacts. All new artifacts go under `research_state/session_<UTC>/`.

## REQUIRED ARTIFACTS (ALL UNDER ONE FRESH SESSION DIR, UTC > 20261203T150907Z)
Emit the complete `fclr_gapt03_*` set under `research_state/session_<UTC>/`:
1. `fclr_gapt03_source_registry_<UTC>.json` + `.md` — source registry with sha256 sidecars (dev months only inventoried for scoring; holdout sha256 listed but flagged SEALED).
2. `fclr_gapt03_prereg_<UTC>.json` + `.md` — outcome-blind pre-registration frozen BEFORE outcomes.
3. `fclr_gapt03_eval_<UTC>.py` + `.json` + `.md` — heavy discrete-time hazard evaluation (month ≤ 2026-04 asserted).
4. `fclr_gapt03_recompute_<UTC>.py` + `.json` — independent stdlib recompute, distinct code path.
5. `fclr_gapt03_evidence_audit_<UTC>.json` + `.md` — evidence audit + alias.
6. `trigger_check_<UTC>.json` + `.py` — non-empty trigger check (required for gate pass).

## VALIDATION GATE (MUST PASS BEFORE DECLARING COMPLETE)
```bash
python3 scripts/check_handoff_heavywork_gate.py --json
# overall .pass must be true AND gap_tracka_03.pass must be true with required=true
```

## NON-NEGOTIABLE CONSTRAINTS
- **NO NETWORK** — data is frozen on disk.
- **NO RE-RUNS** of terminal campaigns (FCLR-GAP-TRACKA-01/02, all FCLR-VOL-*, FCLR-LIVE-ARCHIVE-01..08, FCLR-SIGNAL-EXISTENCE-01/02, FCLR-JOINT-STRESS-REGIME-01, FCLR-JOINT-TAIL-DEPENDENCE-01, FCLR-LIQ-CONTAGION-001, FCLR-VOL-OI-01, FCLR-FINAL-HOLDOUT-01).
- **NO ROOT-LEVEL** `research_state/*.md|*.json` (cap 500, currently 492).
- **NO THRESHOLD-SHOPPING** after outcomes inspected. **NO RELABELING** exploratory as confirmatory.
- **SEALED HOLDOUT 2026-05..2026-10 stays SEALED** — never read, never scored (see Bottleneck 1).

## FOCUS CAMPAIGN LADDER (GATE-ENFORCED, NON-AVOIDABLE, IN ORDER)
After FCLR-GAP-TRACKA-03 completes, the gate-enforced ladder requires each as a DISTINCT ESTIMAND on the same reusable development panel:
1. **FCLR-JOINT-TAIL-DEPENDENCE-01** — joint upper-tail dependence / conditional joint-exceedance.
2. **FCLR-JOINT-STRESS-REGIME-01** — joint vol AND liquidation stress-regime transition.
3. **FCLR-LIQ-CONTAGION-001** — cross-coin liquidation contagion forecast-skill.
4. **FCLR-VOL-OI-01** — broad-panel OI + observed-liquidation intensity.
5. **FCLR-SIGNAL-EXISTENCE-02** — oracle upper-bound / signal-existence.

Each is a different estimand (RESEARCH_PROMPT.md §14). The 3-block kline frontier exhaustion does NOT cover these. A future session MUST NOT declare exhaustion on the kline frontier alone.

## INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
- Last completed session: `session_20261203T144501Z`.
- Next session dir: `research_state/session_<UTC>/` with **UTC > 20261203T150907Z**.
- Timestamp of this handoff: **2026-12-05T08:54:08Z**.
- Campaign: **FCLR-GAP-TRACKA-03-20261203T150907Z** (rank-0, the liquidation-risk half of the repo name).
- Task: Execute FCLR-GAP-TRACKA-03 Phase 0 → Phase 4 on the frozen ironflow_bulk development panel (2025-06..2026-04; 2025-05 warm-up only). Estimand C2 (RV-HAR + signed funding + trailing \|funding\| percentile + mark/index premium + mark/EMA24 distance) vs B1 (RV-HAR) on out-of-sample time-dependent C-index and discrete-time hazard log-loss/Brier. Walk-forward with 48h purge+embargo, ≥3 non-overlapping 30-day test blocks, ≥5 instruments, block-bootstrap 95% CI, Holm, ≥2% materiality floor. Emit the complete `fclr_gapt03_*` artifact set under `research_state/session_<UTC>/` (UTC > 20261203T150907Z): source_registry (json+md, sha256 sidecars), prereg (json+md, frozen before outcomes), eval (py+json+md), recompute (py+json, independent stdlib), evidence_audit (json+md), trigger_check (json+py).
- **Hard guard:** every eval/recompute script MUST assert `max_loaded_month <= "2026-04"` before computing any target. Loading any 2026-05..2026-10 row is a SEALED-HOLDOUT BREACH and fails the evidence audit.
- Gate binding: once a session dir exists after 20261203T150907Z, `scripts/check_handoff_heavywork_gate.py` requires all `fclr_gapt03_*` artifacts plus a non-empty trigger_check in the latest session; trigger-only / prose-only / audit-only / prereg-only / verify-and-stop sessions fail closed. Future agents cannot dodge this heavy work.
- After GAP-TRACKA-03 completes, run the gate-enforced focus ladder in order: (1) FCLR-JOINT-TAIL-DEPENDENCE-01, (2) FCLR-JOINT-STRESS-REGIME-01, (3) FCLR-LIQ-CONTAGION-001, (4) FCLR-VOL-OI-01, (5) FCLR-SIGNAL-EXISTENCE-02 — each a distinct estimand on the same reusable development panel.

## SESSION EXIT CHECKLIST (MUST COMPLETE BEFORE ENDING)
1. Create `research_state/session_<UTC>/` with UTC > 20261203T150907Z.
2. Write all six `fclr_gapt03_*` artifact pairs under that session dir.
3. Assert `max_loaded_month <= "2026-04"` in eval and recompute scripts before any target computation.
4. Run `python3 scripts/check_handoff_heavywork_gate.py --json` and confirm `overall.pass == true` and `gap_tracka_03.pass == true` with `required == true`.
5. Write zero root-level `research_state/*.md|*.json` files.
6. Update AGENT_HANDOFF.md with this session's results and the next task.

(End of file - total 75 lines)
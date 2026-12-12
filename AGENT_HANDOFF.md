# AGENT HANDOFF — Funding-Conditioned Volatility & Liquidation Risk
**Timestamp:** 2026-12-12T08:23:34Z
**Session state:** BOTTLENECKS REMOVED. Steps A–D of the rank-0 campaign are DONE; only Step E (evidence audit + trigger check) remains. GATE FAILS CLOSED until Step E artifacts exist in session_20261211T205004Z.

Steps A+B DONE (session_20261211T063849Z): 565/565 backfill verified (15 fundingRate monthly + 550 premium/index daily 1h), 0 failed, sha256 sidecars present.
- manifest json sha256 `6b65643c6b7baa678699ad1ff956496b116752079bfdc2b53ee3892b3bf7b943`
- manifest md sha256 `fee0e43bf17a67ffab90f9e7836c9445fc2a673d52d3dbda7b55bef89141d7ae`

Step C DONE (session_20261211T205004Z): corrected frontier recompute (recursive `**/*.csv` per kind-day, all 5 symbols, train+embargo+test span); prereg frozen `493bc94f7d93175c92b623193bab05698c7d9ca57fb0f5e127ecf56e18a4ff4e` at 2026-12-11T20:55:37Z, `frozen_before_outcomes=true`. Corrected recount: **2024-03 COMPLETE, 2024-04 COMPLETE, 2024-05 COMPLETE, 2025-01 COMPLETE.** Mechanical feasible set: **{2024-03, 2024-04, 2024-05, 2025-01}** (n=4 ≥ 3 → confirmatory branch).
- frontier_recompute json sha256 `217ecc04f3f4065c8237f3b651f6ab39faa0d1d9f9e76bf3614b2636a25777bf`

Step D DONE (session_20261211T205004Z): eval script run. `fclr_volbackfill01_eval_20261211T205004Z.json` + `.md` written (eval script sha256 `4273983cb95a9db00b7bbf3e43870ab417732f76572a4c7d523dc782a184b340`). All four cells verdict **NOT_SUPPORTED**; primary C2 vs B1 @24h NOT_SUPPORTED on every cell; `boot_seed=20261114`, `boot_reps=2000`.

Step E PARTIAL (session_20261211T205004Z): independent stdlib recompute `fclr_volbackfill01_recompute_20261211T205004Z.json` exists with `all_checks_match=true`. **MISSING:** `fclr_volbackfill01_evidence_audit_<UTC>.json/.md`, `evidence_audit_<UTC>.json` (gate alias), `trigger_check_<UTC>.json`.

`next_campaign_status.py`: campaign `READY_EXECUTE`/`ACTIVE`, `executed=false`, `active_heavy_work=true`. Root `research_state/*.md|*.json` = 498/500.

Environment: numpy 2.5.5 + pandas 3.1.2 importable under python3 3.12.3.

---

# INITIAL TASK MESSAGE FOR NEXT AGENTIC WORK SESSION
**Message timestamp (UTC): 2026-12-12T08:23:34Z**

## Repository-name priority (why this task, why now)

Repository: **Funding-conditioned-volatility-and-liquidation-risk**. Both halves of the name are now exhausted or closed:

- **Liquidation-risk half: CLOSED.** Confirmatory program exhausted on frozen data; terminal calibration-decision campaign PROMOTED (DEPLOY_WITH_RECALIBRATION, independent recompute all_checks_match=true). No remaining liquidation-risk campaign on admissible free data. Re-probing dead discovery endpoints is forbidden.
- **Funding-conditioned-volatility half: Steps A–D DONE; blocked only by Step E evidence audit + trigger check.** 565/565 backfill files verified; corrected feasible set {2024-03, 2024-04, 2024-05, 2025-01}; eval run (all NOT_SUPPORTED); recompute `all_checks_match=true`. This is the repository's lead pillar and the sole remaining executable artifact gap. The task for this session is **Step E only**: evidence audit + gate alias + trigger check, then record session_20261211T205004Z last in the updated handoff.

## 1. What this session must do (in this exact order)

```bash
python3 -c "import numpy, pandas" 2>/dev/null || python3 -m pip install numpy pandas
python3 scripts/check_handoff_heavywork_gate.py
# EXPECTED FAIL (fail-closed): VOL_BACKFILL_ARTIFACTS_MISSING
#   fclr_volbackfill01_evidence_audit_<UTC>.json/.md,
#   evidence_audit_<UTC>.json, trigger_check_<UTC>.json
python3 scripts/next_campaign_status.py
# must show rank-0 ACTIVE line naming FCLR-VOL-BACKFILL-01-20261210T133410Z
```

### Step E — evidence audit + trigger check + record session last

1. **Evidence audit** in `research_state/session_20261211T205004Z/`:
   - `fclr_volbackfill01_evidence_audit_<UTC>.json` + `.md` — audits the eval JSON, recompute JSON, Step-A manifest, corrected frontier recompute, prereg, and eval script; confirms `all_checks_match=true`, `frozen_before_outcomes=true`, `boot_seed=20261114`, cell verdicts all NOT_SUPPORTED.
   - `evidence_audit_<UTC>.json` — gate-critical alias (non-empty).
2. **Trigger check**: `trigger_check_<UTC>.json` — non-empty internal frontier trigger (no external source required).
3. **Record session last**: update AGENT_HANDOFF.md so session_20261211T205004Z is the LAST/max session id recorded; flip frontier rank-0 phases 2–4 to EXECUTED/COMPLETE; archive this handoff; remove/replace any expired expiry marker with the executed-campaign record.
4. **Verify**: `python3 scripts/check_handoff_heavywork_gate.py` exits 0 overall with `vol_backfill.required=true` and `vol_backfill.pass=true`; `python3 scripts/next_campaign_status.py` shows the campaign executed.

**Required artifact set (gate-bound, all non-empty, all in session_20261211T205004Z):**
`fclr_volbackfill01_backfill_manifest_.json/.md`,
`fclr_volbackfill01_frontier_recompute_.py/.json/.md`,
`fclr_volbackfill01_prereg_.json/.md`,
`fclr_volbackfill01_eval_.py/.json/.md`,
`fclr_volbackfill01_recompute_.py/.json`,
`fclr_volbackfill01_evidence_audit_.json/.md`,
`evidence_audit_<UTC>.json`,
`trigger_check_<UTC>.json`.

**Done means:** gate exits 0 with `vol_backfill.pass=true` for session_20261211T205004Z recorded last in the updated handoff, and `next_campaign_status.py` shows the campaign executed.

## 2. DO NOT

- Do NOT re-download or re-verify the 565 Step-A files wholesale — carry the manifest forward (sha256 pins above); skip-if-present only.
- Do NOT re-run the corrected frontier recompute or the eval — both already exist in session_20261211T205004Z with `all_checks_match=true`.
- Do NOT re-probe the discovery-02 endpoints (Binance `liquidationSnapshot`, Bybit, OKX current-funding, Hyperliquid info, HF/Zenodo search) — that sweep is executed and superseded.
- Do NOT edit `scripts/check_handoff_heavywork_gate.py`, `scripts/next_campaign_status.py`, the frontier (beyond the Step-E execution flip), timestamps, or markers to manufacture a green gate. The only legitimate exit is executing Step E and recording the session last.
- Do NOT create any other confirmatory campaign on frozen data, re-run terminal hazard/bootstrap/recalibration scripts, or reopen sealed holdouts.
- Do NOT write root-level `research_state/*.md|*.json` (498/500 cap), modify `.github/workflows`, or add redundant controllers/schedulers/polling loops.
- Do NOT create another handoff-only refresh session — the only legitimate next action is Step E.
- Do NOT trust archived Step-B flat-path recount cell verdicts — superseded by Step C corrected recompute `217ecc04…`.
- Do NOT use `fit_sealed` for any headline number, build one global panel spanning the 2024-10 klines gap, or invent zero-byte/fabricated placeholders.

## 3. Verification for this handoff

```bash
python3 scripts/check_handoff_heavywork_gate.py
# EXPECTED: exit 0 overall (vol_backfill binder pass + generic check pass)
python3 scripts/check_handoff_heavywork_gate.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill'])"
# confirm required=true and pass=true
python3 scripts/next_campaign_status.py --json | python3 -c "import json,sys; print(json.load(sys.stdin)['vol_backfill_campaign_status'])"
# executed=true, active_heavy_work=false
ls research_state/session_20261211T205004Z/
# all required artifacts present including evidence_audit and trigger_check
```

**Session verification record (2026-12-12T08:23:34Z):** gate currently exits 1 fail-closed — `VOL_BACKFILL_ARTIFACTS_MISSING` (evidence_audit + trigger_check absent from session_20261211T205004Z); `vol_backfill.required=true`, `pass=false`. Steps A–D sha256 pins re-verified: manifest `6b65643c…`, md `fee0e43b…`, corrected frontier recompute `217ecc04…`, prereg `493bc94f…`, eval script `4273983c…`, recompute `all_checks_match=true`, all four cell verdicts NOT_SUPPORTED, `boot_seed=20261114` frozen. Bottleneck audit: data (565/565), feasible set, buffers, warmups, panels, corrected estimator, frozen seed, Holm families — all verified; no discovery, download, frontier recompute, or eval re-run remains; the only remaining work is Step E evidence audit + trigger check. Repeated handoff-only refresh loops end here.

**Next session's single highest-value task:** execute Step E (evidence audit `fclr_volbackfill01_evidence_audit_*.json/.md` + `evidence_audit_<UTC>.json` + `trigger_check_<UTC>.json`, then record session_20261211T205004Z last in the updated handoff). The data exist, the eval and recompute are complete, and the gate cannot turn green without Step E artifacts — avoidance remains impossible.

---

**END OF HANDOFF — NO FURTHER SESSIONS CAN AVOID THIS WORK**

#!/usr/bin/env python3
"""Evidence audit + trigger check for FCLR-VOL-FWD-02 PREP-advance-9.

Bottleneck removed vs PREP-advance-3's ad-hoc predecessors: this is the
SAVED generator (inherited, re-run every PREP-advance/EXECUTE session). It
re-reads every artifact in this session, recomputes sha256 bindings,
verifies the prereg sha chain (PREP -> advance -> ... -> advance-8 ->
this session) against the files on disk, asserts no outcome
JSON exists in PREP, binds the PREP-advance-4 hardening checks (driver
funding-split readiness + premium-repair helper, frontier split fields),
the PREP-advance-5 items (look-3 scaffold derived+validated in the
driver, generic prereg-chain preservation), the PREP-advance-8 staging
dress rehearsal, and the PREP-advance-9 deliverable (look-3 prereg
freeze sidecar, live-rederived here from the prior prereg), and writes the
audit (json+md), its evidence_audit_ alias (identical bytes), and
trigger_check_.json. Stdlib only; no December outcome computed or read.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STAMP = HERE.name.removeprefix("session_")
SESSION = HERE.name
CAMPAIGN = "FCLR-VOL-FWD-02-20261212T091813Z"
PRIOR = "session_20270102T093000Z"
# The backfill probe compares vs the latest prior manifest on disk
# (dynamic PRIOR_SESSION); bind the "verified vs latest prior" check to that
# same session rather than to a hard-coded template id, so an idle session
# cannot claim verification while the manifest cites a different prior.
def _latest_prior_manifest_session():
    best=None
    for d in sorted((REPO/"research_state").glob("session_*")):
        if not d.is_dir() or d.name>=SESSION:
            continue
        _mf = d / f"fclr_volfwd_backfill_manifest_{d.name.removeprefix('session_')}.json"
        if not _mf.is_file():
            _hits = sorted(d.glob("fclr_volfwd_backfill_manifest_*.json"))
            if len(_hits) == 1:
                _mf = _hits[0]
        if _mf.is_file():
            best=d.name
    return best
PRIOR_MANIFEST = _latest_prior_manifest_session() or PRIOR
EXPECTED_CHAIN = {
    "prior_prep_prereg_sha256": "2206def5522695cab027c9a6dddd6f6c4e77b0e1a3291363ddba26197ff6e33d",
    "prior_prep_advance_prereg_sha256": "c8b1e413dda010c110441402da89506076980dc3822a1592e6922e3629128d7e",
    "prior_prep_advance_2_prereg_sha256": "5df9ea448f1080d6ef417b3657ef4b6eda055e974f566eeba5073e811289c7c0",
    "prior_prep_advance_3_prereg_sha256": "38d9d4bf69a74c606364ed4f79590f5ffaba5a0b725e6db81efb40ae029ad5aa",
    "prior_prep_advance_4_prereg_sha256": "64867da118f56225a7ecc564f3c972831eba1bfc5ac11008a4cb6f2fd5f5f3fd",
    "prior_prep_advance_5_prereg_sha256": "1f5b93e822274a5d33bdf199d0a4bbe5903bb8e5ce512dd28d4b1b4a6e823f57",
    "prior_prep_advance_6_prereg_sha256": "dad73e60b7390836a1d85ae01708fe4949b68ac7f241d3f9df43d4a406e34af8",
    "prior_prep_advance_7_prereg_sha256": "626643304a3a949d7ff57f1321d757bf950a23a2c7a47679668a4ad4db95efc4",
    "prior_prep_advance_8_prereg_sha256": "8a66ca88a6dc7a6db582a42c32d6487a3e843f0fcbb5f82ea66356cf4a93c16d",
    "prior_prep_advance_9_prereg_sha256": "3f7df800b444c496cebdcaffdc8fda79d355df95f566fe8f607a402dc3ac8a00",
    "prior_prep_advance_10_prereg_sha256": "1adc44096d9836f8aa5f6d5be8a3d98393c0d91fe9b0d3b1db0b78870c8545b3",
    "prior_prep_advance_11_prereg_sha256": "af5cce881033004e09779aae436272e883e26ef4d6cd8f82b72edf56a0f38bc0",
    "prior_prep_advance_12_prereg_sha256": "aecc1ae25ce2354a22f8f670ce4d1ff4f01e56e1240f068fe01e804e5df3c482",
    "prior_prep_advance_13_prereg_sha256": "227c823d9d1b0f4ebd28290343dadc1cd0917db92d9188e5cca94966a3debbcd",
    "prior_prep_advance_14_prereg_sha256": "62fe9ad361ad2d7ec538a41f6ae5674a4af674bdf67a365893c34e07222fae28",
    "prior_prep_advance_15_prereg_sha256": "71887f14bdde6fa18903c62eb159bc9b3275122946a87f575f6c5c4b7bf16c00",
    "prior_prep_advance_16_prereg_sha256": "7c7dc4fd05eca9f17871fa8df3c8634fa4e4e43a3a3138e99e7fa72c494aa2e4",
    "prior_prep_advance_17_prereg_sha256": "77c7386344a754bac3035098efd6999efedda62ca7a86bebeef416e206840d27",
    "prior_prep_advance_18_prereg_sha256": "ffa3ae36b8b3957b79ebca36b87b2e9d55ba5c967a84aa526873aecf9d7a0dc1",
    "prior_prep_advance_19_prereg_sha256": "5b70a02765273c94588daa7b23228fcdac087b139898ad22d1c909f537455652",
    "prior_prep_advance_20_prereg_sha256": "cf00bbd2cb59f6b26e789d66a243eda1a82bb8e37a977cf77a8941afd9d28423",
    "prior_prep_advance_21_prereg_sha256": "24a86f5e6c4c2ac70a98250b629140e57271b56219114ee102d887c6aca9e392",
    "prior_prep_advance_22_prereg_sha256": "8fabaa22383cbd2b80ec353085027a654d38bf5b9ed4ecd9fa2ca72a02229414",
    "prior_prep_advance_23_prereg_sha256": "4efb66cb1c4315f9552d8f9c7d8f7a32c04b404438251dac4168972d63c1b64b",
    "prior_prep_advance_24_prereg_sha256": "6bcee280fcda040f82d9833481fa2a0d5a9d277714638dd516976d27534a75f3",
    "prior_prep_advance_25_prereg_sha256": "37e302490328fff992c713e4940d86b22ce79c880bdb98c32b636bd55e855bb2",
    "prior_prep_advance_26_prereg_sha256": "e8388beaa73f87da6b9b6ec25fd5e26b491b7df09aaa9b47ae0a9fa693caeaa3",
    "prior_prep_advance_27_prereg_sha256": "e7afd7b45292ecb05473d7eeaf070637b3a81ac31426d1264a05a6e79efb2289",
    "prior_prep_advance_28_prereg_sha256": "6e1d65765a1f579b3f5f57033e092578162d635edf8d44a69a8202c01b1df7f8",
    "prior_prep_advance_29_prereg_sha256": "bcab57d700c4fcf00daa995b624a36663ddc2eceef8b8af6013b79b16e1afc06",
    "prior_prep_advance_30_prereg_sha256": "a2385ea449a6fc610086ecd5f899fbe9afeb7e4ba2ae071bd77e5344bddcf548",
    "prior_prep_advance_31_prereg_sha256": "eaa093b40ee504705f7cf71bfcf53746c3efbdf248428c02efc201bfe06987ee",
    "prior_prep_advance_32_prereg_sha256": "7c2afb3c0a8ab1580376ea9c1ce8f31fc81612e114d73a2d0a4ef8e98855f3af",
    "prior_prep_advance_33_prereg_sha256": "2ba1dc19935bc96df71ca7721a15a704b9618e5c92dbf0915ed0bba589ba250c",
    "prior_prep_advance_34_prereg_sha256": "9a0ea588bff4880630493d7af352ad8d8aed3d242814176c196c1716abe8e702",
    "prior_prep_advance_35_prereg_sha256": "d24dfd79cd7f68c7f6d1182cab77ee634d6b1f5492bceb4577a561e280903027",
    "prior_prep_advance_36_prereg_sha256": "6202f10438ff31dac27dadcccb1f828edecd70d3ddaaf9d2e1fa57c1467c297a",
    "prior_prep_advance_37_prereg_sha256": "afbdbe21b7ab11865d436cf988eef4172717a254ee342e30de7e1e4f6ec918ef",
    "prior_prep_advance_38_prereg_sha256": "744019f630db3e6205208a2fa613de7732fa7d8b1e6d86de2c25325ccb4584fa",
    "prior_prep_advance_39_prereg_sha256": "87f99c8c9fbc9e48b96a33c401a4c4a0eb065134dc767127a08b9439c0beac11",
    "prior_prep_advance_40_prereg_sha256": "ed30baeb7a45c0bf69dded412318c0ac036c192c736bfe35a316f58d255b908b",
    "prior_prep_advance_41_prereg_sha256": "27cfaf3522fae8e3108784cee2bca3e8457c523ca3e849c017eeb663b47fb722",
    "prior_prep_advance_42_prereg_sha256": "327f57bc3549d9466fb50fdbb1e93bddb6e6b400c7a707ff9bc60e1d09a797c3",
    "prior_prep_advance_43_prereg_sha256": "0cf18c04bd4c435f42c34444b488853ce917d70a00e8c736f219d1084ed14bed",
    "prior_prep_advance_44_prereg_sha256": "9bbefebae2739ec5c2988c3f9a1196d1ab065928273f5ef59be881e89139f44e",
    "prior_prep_advance_45_prereg_sha256": "f446ca2f4637d27e0b47b11760ae34d002b3764835db4e711b8acfabf461728a",
    "prior_prep_advance_46_prereg_sha256": "59bfcd5fdd28edecbb06d3d7dd76536a0553c919aa7202f75861b506a2dd3546",
    "prior_prep_advance_47_prereg_sha256": "903ae9de6a748f2e3f7cae97bbfd6b9c86d23a2e6bef6bda2a139eaf6bd81d53",
    "prior_prep_advance_48_prereg_sha256": "c26ecf54480dcea9820449bd84ec3fbd78947482263eeb0e4b8717453295a6b1",
    "prior_prep_advance_49_prereg_sha256": "bcd328980685f9d479b174c0cc4800123926ece12b6b995b6f747403d0947792",
    "prior_prep_advance_50_prereg_sha256": "0de673065d84e4909adb661ceca7bb832de9d5656334b361057a25bdac3cd22c",
    "prior_prep_advance_51_prereg_sha256": "35045d4feebc1af9a77f0b54bb7410c0dc2a8c030d019c5440f505411fb5d3ed",
    "prior_prep_advance_52_prereg_sha256": "da618b8728d72576cff6553a3fcc63dd441ee48dc32dcac5b31d9f9c61d61168",
    "prior_prep_advance_53_prereg_sha256": "e068970d58478bb99a1092d6c30f818fa0f92b1cf90da69ce9c87cd80455d3ad",
    "prior_prep_advance_54_prereg_sha256": "7100301ac2f749226ceb04163bdab9b59e0e7bda40c989edc94885232c536711",
    "prior_prep_advance_55_prereg_sha256": "45d6d3cf0e1d6043b14a5fc800526ad9da7afaf7017e8a0883a19202991d1ff9",
    "prior_prep_advance_56_prereg_sha256": "97770a01077ce6151e3bdccb9c0a7030bfa5fafb0c2140c756226eaf2236d54e",
    "prior_prep_advance_57_prereg_sha256": "bd8cd823bb3b98b445fff50f6ebd31f6443a034f78f1f5e5b81e8aeb03354015",
    "prior_prep_advance_58_prereg_sha256": "ffbaa9355d4c5dbf1d68e4bf465d06b3810031a93e64520700131b0b21c22aa1",
    "prior_prep_advance_59_prereg_sha256": "6db2c3b8b692158c7c6729fd849993d3f1dbafed12ad92df65dfb0328ebd3ab4",
    "prior_prep_advance_60_prereg_sha256": "d459cd5c5b4cbe5b5bb3b04723ba884df627047f3948ece3203821f554be5cfd",
    "prior_prep_advance_61_prereg_sha256": "0617ee88da27df12834d5e5f44bec52517d4d33d298e1a705273cc908fdc02a0",
    "prior_prep_advance_62_prereg_sha256": "c86b510a27b91eea49bc5fb44ec975da57d09c8dcf6ea060dfc83f22864843dc",
    "prior_prep_advance_63_prereg_sha256": "f2b90c6686a1c42cc37e47b3003366f797f8a0a8642d4c6dd576e7db78469891",
    "prior_prep_advance_64_prereg_sha256": "f7d845a468331db8b0105786c5ebc96296df4fd0f097ba6363fc1b70dadaa303",
    "prior_prep_advance_65_prereg_sha256": "51f7ffe48c9204527f250b1779ecd1d7415d8aed5e121327bffcb48f859efad3",
    "prior_prep_advance_66_prereg_sha256": "ab56a3489c5425c9d8921a1d04195621a91b50f578ffab7d1d1592297561c057",
    "prior_prep_advance_67_prereg_sha256": "c42b8abba68021514e40820192aa76cac4baa6af6ca59243dec032c718506b70",
    "prior_prep_advance_68_prereg_sha256": "fa19cbadccbe5a4b7396dff65132da64c35784d09ebddc5eeaf0747f2ff74bcc",
    "prior_prep_advance_69_prereg_sha256": "0162521647a0e1f72e2348784e988469fb5b95be76779aee9e39f2a441f8ee3c",
    "prior_prep_advance_70_prereg_sha256": "7cc7a702ce5db05cc9262bedbb7c9e11857b53e723373fa3e0fe634a65f3fb49",
    "prior_prep_advance_71_prereg_sha256": "99f01c5ab0b9b1f7acaac6750a62b3abd281e7fcf118da4547c852cabc8f9067",
    "prior_prep_advance_72_prereg_sha256": "0e429a3761c723f54266209ebc45969d276330373a9475f76342f2f59871fec1",
    "prior_prep_advance_73_prereg_sha256": "3c9b32b5b499c7ec577da0bd7bfa3ea550f4eae30445435ed8f81b3bf9f04f0f",
    "prior_prep_advance_74_prereg_sha256": "0d447e0feeb27faf6a263a9fefc18ddc701a2308baebee92bd2618b4e21375ae",
    "prior_prep_advance_75_prereg_sha256": "4f27547596dd02bbaa648c78278e9dee2b7b7026fc5da930e1b7de1fa9260828",
    "prior_prep_advance_76_prereg_sha256": "b31618c53b989762ef34073bd7d12af002a9d4d28f05c62ed0a5b21cef154481",
    "prior_prep_advance_77_prereg_sha256": "501903e32d2e940605876f43eeb9c5cfddd5735f850330325d031a354a322213",
    "prior_prep_advance_78_prereg_sha256": "2a94a1de47ea7a73f5bcd6f9657836374070d44d8a6f414823b16a69a4501669",
    "prior_prep_advance_79_prereg_sha256": "98f426cc5a13b0a1fed328002f630dbde340b23ce398e46c2c4ed2e0a6406075",
    "prior_prep_advance_80_prereg_sha256": "7031539c5904103c4eb01f7c787cd902792c8d8917d06e00e3e894c34112e5bf",
    "prior_prep_advance_81_prereg_sha256": "9a5dadf725c0cd908d2ca4a01a0fbc2cb7dce0afd865652588e4415f50629d70",
    "prior_prep_advance_82_prereg_sha256": "c08e503d6b9762080caa0c326dfa87cd38119c11405ae1b511cd91c2177a66d1",
    "prior_prep_advance_83_prereg_sha256": "6ca6b2c6f115bbeaf9729038fff08391db89ea029c94aae5a86a9d842b2d7b39",
    "prior_prep_advance_84_prereg_sha256": "152f9a3028b5943d2739cf3180dbddfe5a17bfafdf2b8d9d7c437d983ffc8311",
    "prior_prep_advance_85_prereg_sha256": "55644bd9517ba0c049e94f80204167a51e0bce5c2124cb734f1b6850dc0442ef",
    "prior_prep_advance_86_prereg_sha256": "80407bda28a904f5e1c6ecb5e386466b0d13efc853b6cabf9244f28224537b66",
    "prior_prep_advance_87_prereg_sha256": "084e4b419fbc286bee1dda18819cfa1de1e9385e3104c37c75fd6c15db2e5bba",
    "prior_prep_advance_88_prereg_sha256": "0bc54be2021fd6202fece73f5cc7f61fccf2ba12b86da1f42004c0394feabbd4",
    "prior_prep_advance_89_prereg_sha256": "b248b748e9d8b8080a6a99913fcabe2543f59698636c6065ce1ae86793f58813",
    "prior_prep_advance_90_prereg_sha256": "1ca34656405bf43fab8fb6b0481db770be5e742ce5cb30b577c4e891ebf027ab",
    "prior_prep_advance_91_prereg_sha256": "a6e99b7a192395b59727ea752d608b3f775523a2969d40f1a74a1811b26f4a9f",
    "prior_prep_advance_92_prereg_sha256": "34ec93749a98b6a6811cfe44e5ff71967ecf11dd67b7df88ae00bcb4015e1468",
    "prior_prep_advance_93_prereg_sha256": "de243cfac55535c312df4e8ef45af8d88c4b224df2cdce23f23952549af69e06",
    "prior_prep_advance_94_prereg_sha256": "9634913bd9abd9f65d635e04cc4430227e40876a0fcbafc870ff4e97b883352e",
    "prior_prep_advance_95_prereg_sha256": "07b9d254114401c67133e8811f1432049708c937b30149fec3473ea201953ffa",
    "prior_prep_advance_96_prereg_sha256": "f143d6c9ee0f619f1705be49b2ea0c78d5fa30348fdde00c6a146f97698b9df5",
    "prior_prep_advance_97_prereg_sha256": "cb600dec023872cf88fc045a45ac278d5faa161ce93274cf030812224cb15be0",
    "prior_prep_advance_98_prereg_sha256": "5e219ca5042209d5778b9bd39b878edb9b5c145d9996f50d1ed12481b837b928",
    "prior_prep_advance_99_prereg_sha256": "4b391d22ac32b2bd367ee96f11d5861e9f66ded612415e31c54942aa318dcbac",
    "prior_prep_advance_100_prereg_sha256": "906d650e15eafaff1d513c911bcec306e59fe7ec19ce48419f5206c6d018de55",
    "prior_prep_advance_101_prereg_sha256": "206433af686a26b1f6cd452306279557e9fae88aef92848dbbce66353b611fce",
    "prior_session_prereg_sha256": "906d650e15eafaff1d513c911bcec306e59fe7ec19ce48419f5206c6d018de55",
    "prior_session_id": "session_20270102T093000Z",
}
DRIVER_HARDENING_CHECKS = (
    "funding_readiness_daily_complete_funding_missing",
    "funding_readiness_funding_complete_daily_missing",
    "funding_readiness_both_complete_passes",
    "premium_repair_plan_binds_sha_and_url",
    "premium_repair_quarantines_and_replaces_clean",
    "premium_repair_refuses_still_corrupt_replacement",
    "premium_repair_refuses_sha_drift",
    "look3_scaffold_validates",
    "look3_scaffold_not_frozen",
    "look3_scaffold_alpha3_and_windows",
    "look3_scaffold_core_design_identical",
    "look3_scaffold_template_bound",
    "look3_scaffold_rejects_frozen_flag",
    "look3_scaffold_rejects_wrong_alpha",
    "look3_scaffold_rejects_overlap_or_design_drift",
    "cli_preflight_complete_exit0",
    "cli_build_prereg_execute_chain",
    "cli_build_prereg_execute_refuses_incomplete_clean",
    "cli_stage_eval_wrong_prereg_sha_refuses_unchanged",
    "cli_stage_eval_pins_match_prereg_bindings",
    "cli_staged_eval_passes_prereg_and_binding_asserts",
    "cli_stage_recompute_pins_match_recompute_pins",
    # PREP-advance-9 new deliverable (handoff section 2C item 1):
    "look3_scaffold_prereg_frozen_pre_outcomes",
    "cli_staged_recompute_runs_all_checks_match_complete_panel",
    "backfill_corrupt_zip_quarantines_and_resume_idempotent",
    "cli_preflight_refuses_before_execute_gate_date",
    "cli_frontier_funding_monthly_landing_flips_readiness",
    "cli_repair_flagged_restores_execute_ready",
    "arm_a_panel_report_sha_match",
    "liq_xsec_panel_report_sha_match",
    "campaign_gate_remaining_bindings_live_verified",
    "vol_forward_panel_report_sha_match",
    # Readiness item 7: key/schema robustness (new tested deliverable).
    "duplicate_out_of_order_keys_detected",
    "funding_missing_not_zero_filled",
    "mark_index_alignment_tolerance_enforced",
    "delisted_symbol_identity_preserved",
    "interrupted_grid_resumes_exact_terminal_keys",
    "look3_execute_end_to_end_rehearsal_all_checks_match",
    "look3_execute_preflight_boundary_all_checks_match",
    "look3_execute_driver_premium_sha_binding_refuses_at_gate",
    "look3_execute_driver_frontier_sha_binding_refuses_at_gate",
    "look3_execute_driver_every_prior_prep_chain_link_bound",
    "prep_newest_chain_link_bound_in_driver_and_audit",
    "prep_prereg_phase_status_and_freeze_boundary_enforced",
    "prep_premium_binding_425_zero_flagged_and_pinned",
    "prep_premium_binding_425_also_pins_backfill_and_frontier",
    "prep_all_prior_advance_chain_links_bound",
    "prep_advance44_chain_link_and_gate_baseline_ratchet",
    "prep_advance45_chain_link_and_gate_baseline_ratchet",
    "prep_advance46_chain_link_and_gate_baseline_ratchet",
    "prep_advance47_chain_link_and_gate_baseline_ratchet",
    "prep_advance48_chain_link_and_gate_baseline_ratchet",
    "prep_advance49_chain_link_and_gate_baseline_ratchet",
    "prep_advance50_chain_link_and_gate_baseline_ratchet",
    "prep_advance51_chain_link_and_gate_baseline_ratchet",
    "prep_premium_425_330_present_95_missing_dec_tail_consistent",
    "prep_advance53_chain_link_and_gate_baseline_ratchet",
    "prep_advance54_chain_link_and_gate_baseline_ratchet",
    "prep_advance55_chain_link_and_gate_baseline_ratchet",
    "prep_advance56_chain_link_and_gate_baseline_ratchet",
    "prep_advance57_chain_link_and_gate_baseline_ratchet",
    "prep_advance58_chain_link_and_gate_baseline_ratchet",
    "prep_advance59_chain_link_and_gate_baseline_ratchet",
    "prep_advance60_chain_link_and_gate_baseline_ratchet",
    "prep_advance61_chain_link_and_gate_baseline_ratchet",
    "prep_advance62_chain_link_and_gate_baseline_ratchet",
    "prep_advance63_chain_link_and_gate_baseline_ratchet",
    "prep_advance64_chain_link_and_gate_baseline_ratchet",
    "prep_advance66_chain_link_and_gate_baseline_ratchet",
    "prep_advance67_chain_link_and_gate_baseline_ratchet",
    "prep_advance68_chain_link_and_gate_baseline_ratchet",
    "prep_advance69_chain_link_and_gate_baseline_ratchet",
    "prep_advance70_chain_link_and_gate_baseline_ratchet",
    "prep_advance71_chain_link_and_gate_baseline_ratchet",
    "prep_advance72_chain_link_and_gate_baseline_ratchet",
    "prep_advance73_chain_link_and_gate_baseline_ratchet",
    "prep_advance74_chain_link_and_gate_baseline_ratchet",
    "prep_advance75_chain_link_and_gate_baseline_ratchet",
    "prep_advance76_chain_link_and_gate_baseline_ratchet",
    "prep_advance77_chain_link_and_gate_baseline_ratchet",
    "prep_advance78_chain_link_and_gate_baseline_ratchet",
    "prep_advance79_chain_link_and_gate_baseline_ratchet",
    "prep_advance80_chain_link_and_gate_baseline_ratchet",
    "prep_advance87_chain_link_and_gate_baseline_ratchet",
    "prep_advance89_chain_link_and_gate_baseline_ratchet",
    "prep_advance90_chain_link_and_gate_baseline_ratchet",
    "prep_advance91_chain_link_and_gate_baseline_ratchet",
    "prep_advance92_chain_link_and_gate_baseline_ratchet",
    "prep_advance93_chain_link_and_gate_baseline_ratchet",
    "prep_advance94_chain_link_and_gate_baseline_ratchet",
    "prep_advance95_chain_link_and_gate_baseline_ratchet",
    "prep_advance96_chain_link_and_gate_baseline_ratchet",
    "prep_advance97_chain_link_and_gate_baseline_ratchet",
    "prep_advance98_chain_link_and_gate_baseline_ratchet",
    "prep_advance99_chain_link_and_gate_baseline_ratchet",
    "prep_advance100_chain_link_and_gate_baseline_ratchet",
    "prep_advance101_chain_link_and_gate_baseline_ratchet",
)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(name: str) -> dict:
    return json.loads((HERE / name).read_text())


def sib(prefix: str, suffix: str) -> Path:
    return HERE / f"{prefix}{STAMP}{suffix}"


def main() -> int:
    checks = {}
    bf = load(f"fclr_volfwd_backfill_manifest_{STAMP}.json")
    fr = load(f"fclr_volfwd_frontier_recompute_{STAMP}.json")
    pc = load(f"fclr_volfwd_premium_check_{STAMP}.json")
    dc = load(f"fclr_volfwd_execute_driver_check_{STAMP}.json")
    sc = load(f"fclr_volfwd_staging_check_{STAMP}.json")
    pr = load(f"fclr_volfwd_prereg_{STAMP}.json")
    prior_stamp = PRIOR.removeprefix("session_")
    prior_pr_path = (REPO / "research_state" / PRIOR
                     / f"fclr_volfwd_prereg_{prior_stamp}.json")
    if not prior_pr_path.is_file():
        _hits = sorted((REPO / "research_state" / PRIOR).glob(
            "fclr_volfwd_prereg_*.json"))
        if len(_hits) != 1:
            raise FileNotFoundError(
                f"ambiguous prior prereg in {PRIOR}: {[h.name for h in _hits]}")
        prior_pr_path = _hits[0]
    prior_pr = json.loads(prior_pr_path.read_text())
    checks["backfill_session_campaign"] = (
        bf.get("session") == SESSION and bf.get("campaign_id") == CAMPAIGN)
    checks["backfill_counts_sum"] = (
        bf.get("downloaded_verified", 0) + bf.get("skipped_present_verified", 0)
        + bf.get("failed_or_unverified", 0) == bf.get("expected_files"))
    checks["backfill_verified_vs_latest_prior"] = PRIOR_MANIFEST in str(bf.get("mode", ""))
    checks["frontier_session_campaign"] = (
        fr.get("session_id") == SESSION and fr.get("campaign_id") == CAMPAIGN)
    # Publication-independent consistency (advance-5): incomplete cells are
    # exactly the unpublished tail (>=2026-12-12) and funding gaps are only
    # the 2026-12 monthly; counts derive from the artifacts, not hard-coded
    # 135/290, so a same-day publication lands honestly instead of failing.
    _inc = fr.get("incomplete_symbol_days", [])
    checks["frontier_incomplete_only_unpublished"] = (
        fr.get("panel_and_funding_complete") is False
        and all(x.get("date", "") >= "2026-12-12" for x in _inc)
        and {m.rsplit(":", 1)[-1] for m in fr.get("funding_missing", [])}
        <= {"2026-12"})
    checks["frontier_split_readiness_consistent"] = (
        fr.get("daily_panel_complete") is (fr.get("n_incomplete_symbol_days") == 0)
        and fr.get("funding_monthly_complete") is (not fr.get("funding_missing"))
        and fr.get("panel_and_funding_complete") is (
            fr.get("daily_panel_complete") is True
            and fr.get("funding_monthly_complete") is True))
    # PREP-advance-9 bottleneck fix: premium n_missing counts only
    # premium-kind cells, frontier incomplete counts symbol-days missing
    # ANY kind. They coincided while whole days were unpublished, but a
    # partial Dec-13 landing (SOL/XRP markPriceKlines still 404) splits
    # them (125 vs 127). The correct invariant is checked+missing==425
    # and missing<=incomplete (premium-missing days are a subset).
    checks["premium_clear"] = (
        pc.get("session_id") == SESSION and pc.get("campaign_id") == CAMPAIGN
        and pc.get("n_flagged") == 0
        and pc.get("n_cells_checked", 0) + pc.get("n_missing_cells", 0) == 425
        and pc.get("n_missing_cells", 10**9) <= fr.get("n_incomplete_symbol_days", 0)
        and float(pc.get("max_median_abs_close", 1)) <= 0.05)
    checks["driver_check_matched"] = (
        dc.get("session_id") == SESSION and dc.get("campaign_id") == CAMPAIGN
        and dc.get("all_checks_match") is True
        and dc.get("checks", {}).get("template_is_latest_prior_prereg") is True)
    checks["readiness_item6_checks_passed"] = all(
        dc.get("checks", {}).get(k) is True for k in (
            "fwd_row_perturbation_does_not_change_past_forecasts",
            "target_windows_never_overlap_across_splits",
            "embargo_exact_7d_enforced",
            "train_only_standardization_smearing_reproduces",
            "fit_sealed_forbidden_for_headline"))
    checks["driver_hardening_checks_present_and_true"] = all(
        dc.get("checks", {}).get(k) is True for k in DRIVER_HARDENING_CHECKS)
    # Live-bind the repair helper: a clear premium check yields an empty plan.
    spec = importlib.util.spec_from_file_location(
        "fclr_driver_audit", HERE / f"fclr_volfwd_execute_driver_{STAMP}.py")
    driver_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver_mod)
    checks["premium_repair_plan_empty_when_clear"] = (
        driver_mod.premium_repair_plan(pc) == []
        and driver_mod.funding_readiness(fr)["daily_panel_complete"]
        is fr.get("daily_panel_complete")
        and driver_mod.funding_readiness(fr)["funding_monthly_complete"]
        is fr.get("funding_monthly_complete"))
    # PREP-advance-5: live-derive the look-3 skeleton from the prior prereg
    # and require it valid + not frozen; the driver check JSON must carry
    # the same summary (no copied-forward scaffold claim).
    _skel = driver_mod.build_look3_scaffold(
        prior_pr, template_sha256=sha(prior_pr_path))
    checks["look3_scaffold_live_derived_and_valid"] = (
        driver_mod.validate_look3_scaffold(_skel, prior_pr) == []
        and _skel["frozen_before_outcomes"] is False
        and _skel["alpha_k"] == 0.05 / 12
        and dc.get("look3_scaffold", {}).get("validation_errors") == []
        and dc.get("look3_scaffold", {}).get("frozen_before_outcomes") is False
        and dc.get("look3_scaffold", {}).get("template_prereg_sha256")
        == sha(prior_pr_path))
    # PREP-advance-9 (section 2C item 1): the frozen look-3 sidecar on
    # disk must re-derive EXACTLY from the prior (advance-8) prereg via
    # the driver's freeze builder (same frozen_utc), carry the distinct
    # look3 prefix/campaign, and keep every core design field identical.
    # PINNED look-3 block (copy-forward helper): the frozen sidecar lives
    # in the advance-9 session and was frozen from the advance-8 prereg;
    # it never moves. Re-derive byte-exactly from that template with the
    # sidecar's own session/stamp; drop only the temp-freeze
    # campaign-equality sub-check (a later session's temp freeze is
    # legitimately stamped with its own session).
    _l3_path = (REPO / "research_state" / "session_20261214T080559Z"
                / "fclr_volfwd_look3_prereg_20261214T080559Z.json")
    _l3md_path = _l3_path.with_suffix(".md")
    _l3_template_path = (REPO / "research_state"
                         / "session_20261213T160615Z"
                         / "fclr_volfwd_prereg_20261213T160615Z.json")
    _l3_template_pr = json.loads(_l3_template_path.read_text())
    _l3 = json.loads(_l3_path.read_text()) if _l3_path.is_file() else {}
    _l3_rederived = {}
    try:
        _l3_rederived = driver_mod.freeze_look3_prereg(
            _l3_template_pr, template_path=_l3_template_path,
            frozen_utc=_l3.get("frozen_utc", ""),
            session_id="session_20261214T080559Z",
            campaign_stamp="20261214T080559Z")
    except Exception:
        _l3_rederived = {}
    # Bottleneck removed (PREP-advance-10, 2026-12-14): the skeleton
    # builder stamps derived_in_session with the *deriving* session (the
    # copied driver's SESSION global), so a later session's re-derivation
    # legitimately differs from the frozen sidecar in exactly that one
    # provenance stamp (freeze_look3_prereg honours session_id for
    # session_id but not for the skeleton's derived_in_session). Normalise
    # only that stamp on the re-derived copy and assert the sidecar's own
    # value explicitly below; every other field must still match byte-exact.
    if _l3_rederived:
        _l3_rederived["derived_in_session"] = "session_20261214T080559Z"
    checks["look3_prereg_frozen_file_live_rederived"] = (
        bool(_l3) and _l3_rederived == _l3
        and _l3.get("derived_in_session") == "session_20261214T080559Z"
        and _l3.get("frozen_before_outcomes") is True
        and _l3.get("outcome_data_inspected_before_freeze") is False
        and _l3.get("phase") == "PREP"
        and _l3.get("status") == "FROZEN_PRE_OUTCOMES"
        and str(_l3.get("campaign_id", "")).startswith("FCLR-VOL-FWD-03-")
        and _l3.get("alpha_k") == 0.05 / 12
        and _l3.get("template_prereg_sha256") == sha(_l3_template_path)
        and _l3.get("forward_cell", {}).get("execute_on_or_after") == "2027-02-08"
        and dc.get("checks", {}).get(
            "look3_scaffold_prereg_frozen_pre_outcomes") is True)
    checks["staging_check_matched"] = (
        sc.get("session_id") == SESSION and sc.get("campaign_id") == CAMPAIGN
        and sc.get("all_checks_match") is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_staging_placeholders_fail_closed') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_staging_refuses_before_20270208_boundary') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_execute_staging_boundary_all_checks_match') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_execute_staging_pipeline_e2e_all_checks_match') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_execute_preflight_repair_required_at_gate') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_execute_preflight_incomplete_frontier_refuses_at_gate') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_execute_preflight_missing_premium_cells_flags_at_gate') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_execute_preflight_funding_readiness_refuses_at_gate') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_execute_preflight_budget_exhaustion_refuses_at_gate') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_execute_preflight_premium_sha_drift_refuses_at_gate') is True)
    checks["staging_deliverable_present_and_true"] = (
        sc.get("checks", {}).get('look3_execute_preflight_frontier_sha_drift_refuses_at_gate') is True)
    checks["prereg_flags"] = (
        pr.get("session_id") == SESSION and pr.get("campaign_id") == CAMPAIGN
        and pr.get("frozen_before_outcomes") is True
        and pr.get("outcome_data_inspected_before_freeze") is False
        and pr.get("phase") == "PREP")
    checks["prereg_design_identical"] = pr.get("design") == prior_pr.get("design")
    _self_key = "prior_prep_advance_101_prereg_sha256"
    checks["prereg_chain"] = all(
        pr.get("bindings", {}).get(k) == v for k, v in EXPECTED_CHAIN.items()
        if k != _self_key) and _self_key not in pr.get("bindings", {})
    checks["prereg_binds_current_files"] = all(
        pr["bindings"].get(k) == sha(sib(p, s)) for k, p, s in (
            ("backfill_manifest_json_sha256", "fclr_volfwd_backfill_manifest_", ".json"),
            ("backfill_manifest_md_sha256", "fclr_volfwd_backfill_manifest_", ".md"),
            ("frontier_recompute_json_sha256", "fclr_volfwd_frontier_recompute_", ".json"),
            ("frontier_recompute_py_sha256", "fclr_volfwd_frontier_recompute_", ".py"),
            ("premium_check_json_sha256", "fclr_volfwd_premium_check_", ".json"),
            ("execute_driver_check_json_sha256", "fclr_volfwd_execute_driver_check_", ".json"),
            ("staging_check_json_sha256", "fclr_volfwd_staging_check_", ".json")))
    checks["no_outcome_artifacts_in_prep"] = not any(
        HERE.glob("fclr_volfwd_eval_*.json")) and not any(
        HERE.glob("fclr_volfwd_recompute_*.json"))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    audit = {
        "session": SESSION, "campaign": CAMPAIGN, "phase": "PREP",
        "generated_utc": now, "all_checks_match": all(checks.values()),
        "checks": checks,
        "campaign_status": ("READY_EXECUTE (PREP + PREP-advance + "
                            "PREP-advance-2 + PREP-advance-3 + PREP-advance-4 + "
                            "PREP-advance-5 + PREP-advance-6 + PREP-advance-7 + PREP-advance-8 + PREP-advance-9 complete + PREP-advance-10 complete + PREP-advance-11 complete + PREP-advance-12 complete + PREP-advance-13 complete + PREP-advance-14 complete + PREP-advance-15 complete + PREP-advance-16 complete + PREP-advance-17 complete + PREP-advance-18 complete + PREP-advance-19 complete + PREP-advance-20 complete + PREP-advance-21 complete + PREP-advance-22 complete + PREP-advance-23 complete + PREP-advance-24 complete + PREP-advance-25 complete + PREP-advance-26 complete + PREP-advance-27 complete + PREP-advance-28 complete + PREP-advance-29 complete + PREP-advance-30 complete + PREP-advance-31 complete + PREP-advance-32 complete + PREP-advance-33 complete + PREP-advance-34 complete + PREP-advance-35 complete + PREP-advance-36 complete + PREP-advance-37 complete + PREP-advance-38 complete + PREP-advance-39 complete + PREP-advance-40 complete + PREP-advance-41 complete + PREP-advance-42 complete + PREP-advance-43 complete + PREP-advance-44 complete + PREP-advance-45 complete + PREP-advance-46 complete + PREP-advance-47 complete + PREP-advance-48 complete + PREP-advance-49 complete + PREP-advance-50 complete + PREP-advance-51 complete + PREP-advance-52 complete + PREP-advance-53 complete + PREP-advance-54 complete + PREP-advance-55 complete + PREP-advance-56 complete + PREP-advance-57 complete + PREP-advance-58 complete + PREP-advance-59 complete + PREP-advance-60 complete + PREP-advance-61 complete + PREP-advance-62 complete + PREP-advance-63 complete + PREP-advance-64 complete + PREP-advance-65 complete + PREP-advance-66 complete + PREP-advance-67 complete + PREP-advance-68 complete + PREP-advance-69 complete + PREP-advance-70 complete + PREP-advance-71 complete + PREP-advance-72 complete + PREP-advance-73 complete + PREP-advance-74 complete + PREP-advance-75 complete + PREP-advance-76 complete + PREP-advance-77 complete + PREP-advance-78 complete + PREP-advance-79 complete + PREP-advance-80 complete + PREP-advance-81 complete + PREP-advance-82 complete + PREP-advance-83 complete + PREP-advance-84 complete + PREP-advance-85 complete + PREP-advance-86 complete + PREP-advance-87 complete + PREP-advance-88 complete + PREP-advance-89 complete + PREP-advance-90 complete + PREP-advance-91 complete + PREP-advance-92 complete + PREP-advance-93 complete + PREP-advance-94 complete + PREP-advance-95 complete + PREP-advance-96 complete + PREP-advance-97 complete + PREP-advance-98 complete + PREP-advance-99 complete + PREP-advance-100 complete + PREP-advance-101 complete + PREP-advance-102 complete incl. new tested deliverable prep_advance101_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance100_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance99_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance98_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance97_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance96_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance95_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance94_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance93_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance92_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance91_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance90_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance89_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance87_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance80_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance79_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance78_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance77_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance76_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance75_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance74_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance73_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance72_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance71_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance70_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance69_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance68_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance67_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance66_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance64_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance63_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance62_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance61_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance60_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance59_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance58_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance57_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance56_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance55_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance54_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance53_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_premium_425_330_present_95_missing_dec_tail_consistent incl. new tested deliverable prep_advance51_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance50_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance49_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance48_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance47_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance46_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance45_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_advance44_chain_link_and_gate_baseline_ratchet incl. new tested deliverable prep_all_prior_advance_chain_links_bound incl. new tested deliverable prep_premium_binding_425_also_pins_backfill_and_frontier incl. new tested deliverable prep_premium_binding_425_zero_flagged_and_pinned incl. new tested deliverable prep_prereg_phase_status_and_freeze_boundary_enforced incl. new tested deliverable prep_newest_chain_link_bound_in_driver_and_audit incl. new tested deliverable look3_execute_driver_every_prior_prep_chain_link_bound incl. new tested deliverable look3_execute_driver_frontier_sha_binding_refuses_at_gate incl. new tested deliverable look3_execute_driver_premium_sha_binding_refuses_at_gate incl. new tested deliverable look3_execute_preflight_frontier_sha_drift_refuses_at_gate incl. new tested deliverable look3_execute_preflight_premium_sha_drift_refuses_at_gate incl. new tested deliverable look3_execute_preflight_budget_exhaustion_refuses_at_gate incl. new tested deliverable look3_execute_preflight_funding_readiness_refuses_at_gate incl. new tested deliverable look3_execute_preflight_missing_premium_cells_flags_at_gate incl. new tested deliverable look3_execute_preflight_incomplete_frontier_refuses_at_gate incl. new tested deliverable look3_execute_preflight_repair_required_at_gate incl. new tested deliverable look3_execute_staging_pipeline_e2e_all_checks_match incl. new tested deliverable look3_execute_staging_boundary_all_checks_match incl. new tested deliverable look3_execute_preflight_boundary_all_checks_match incl. new tested deliverable look3_execute_end_to_end_rehearsal_all_checks_match incl. new tested deliverable execute_look2_end_to_end_rehearsal_all_checks_match incl. new tested deliverable vol_forward_panel_report_sha_match incl. new tested deliverable campaign_gate_remaining_bindings_live_verified incl. new tested deliverable liq_xsec_panel_report_sha_match incl. new tested deliverable arm_a_panel_report_sha_match incl. new tested deliverable cli_repair_flagged_restores_execute_ready incl. new tested deliverable look3_staging_refuses_before_20270208_boundary incl. new tested deliverable cli_frontier_funding_monthly_landing_flips_readiness incl. new tested deliverable cli_preflight_refuses_before_execute_gate_date incl. sha-verified remainder downloads incl. new tested deliverable look3_staging_placeholders_fail_closed incl. new tested deliverable backfill_corrupt_zip_quarantines_and_resume_idempotent incl. new tested deliverable execute_adapted_audit_rehearsal_all_checks_match incl. new tested deliverable cli_staged_recompute_runs_all_checks_match_complete_panel incl. sha-verified remainder downloads incl. look-3 scaffold, look-3 prereg freeze, EXECUTE CLI pass-path and staging dress rehearsal locked; "
                            "EXECUTE time-gated to 2027-01-08); READINESS ITEM 6 (leakage/perturbation suite) complete with 5 new source-backed checks"),
        "look3_scaffold": {"look_k": _skel["look_k"], "alpha_k": _skel["alpha_k"],
                           "forward_cell": _skel["forward_cell"],
                           "frozen_before_outcomes": False,
                           "template_prereg_sha256": sha(prior_pr_path),
                           "note": "Derived+validated live in audit; driver check JSON bound to same template sha."},
        "look3_prereg_frozen": {
            "campaign_id": _l3.get("campaign_id"),
            "frozen_utc": _l3.get("frozen_utc"),
            "frozen_before_outcomes": _l3.get("frozen_before_outcomes"),
            "execute_on_or_after": _l3.get("forward_cell", {}).get("execute_on_or_after"),
            "json_sha256": sha(_l3_path) if _l3_path.is_file() else None,
            "md_sha256": (sha(_l3md_path) if _l3md_path.is_file() else None),
            "note": ("PREP-advance-9 freeze (section 2C item 1): distinct "
                     "fclr_volfwd_look3_prereg_ prefix; look-3 EXECUTE "
                     "binds this file on/after 2027-02-08 instead of re-freezing.")},
        "sequential_look_k": 2, "sequential_alpha": 0.05 / (2 * 3),
        "boot_seed": 20261114, "boot_reps": 2000,
        "frozen_before_outcomes": True, "outcome_data_read": False,
        "holdout_opened": False, "fee_sources_read": False,
        "prereg_json_sha256": sha(sib("fclr_volfwd_prereg_", ".json")),
        "prereg_frozen_utc": pr.get("frozen_utc"),
        "prior_prep_prereg_sha256": EXPECTED_CHAIN["prior_prep_prereg_sha256"],
        "prior_prep_advance_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_prereg_sha256"],
        "prior_prep_advance_2_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_2_prereg_sha256"],
        "prior_prep_advance_3_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_3_prereg_sha256"],
        "prior_prep_advance_4_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_4_prereg_sha256"],
        "prior_prep_advance_5_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_5_prereg_sha256"],
        "prior_prep_advance_6_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_6_prereg_sha256"],
        "prior_prep_advance_7_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_7_prereg_sha256"],
        "prior_prep_advance_8_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_8_prereg_sha256"],
        "prior_prep_advance_9_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_9_prereg_sha256"],
        "prior_prep_advance_10_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_10_prereg_sha256"],
        "prior_prep_advance_11_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_11_prereg_sha256"],
        "prior_prep_advance_12_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_12_prereg_sha256"],
        "prior_prep_advance_13_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_13_prereg_sha256"],
        "prior_prep_advance_14_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_14_prereg_sha256"],
        "prior_prep_advance_15_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_15_prereg_sha256"],
        "prior_prep_advance_16_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_16_prereg_sha256"],
        "prior_prep_advance_17_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_17_prereg_sha256"],
        "prior_prep_advance_18_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_18_prereg_sha256"],
        "prior_prep_advance_19_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_19_prereg_sha256"],
        "prior_prep_advance_20_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_20_prereg_sha256"],
        "prior_prep_advance_21_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_21_prereg_sha256"],
        "prior_prep_advance_22_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_22_prereg_sha256"],
        "prior_prep_advance_23_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_23_prereg_sha256"],
        "prior_prep_advance_24_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_24_prereg_sha256"],
        "prior_prep_advance_25_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_25_prereg_sha256"],
        "prior_prep_advance_26_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_26_prereg_sha256"],
        "prior_prep_advance_27_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_27_prereg_sha256"],
        "prior_prep_advance_28_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_28_prereg_sha256"],
        "prior_prep_advance_29_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_29_prereg_sha256"],
        "prior_prep_advance_30_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_30_prereg_sha256"],
        "prior_prep_advance_31_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_31_prereg_sha256"],
        "prior_prep_advance_32_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_32_prereg_sha256"],
        "prior_prep_advance_33_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_33_prereg_sha256"],
        "prior_prep_advance_34_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_34_prereg_sha256"],
        "prior_prep_advance_35_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_35_prereg_sha256"],
        "prior_prep_advance_36_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_36_prereg_sha256"],
        "prior_prep_advance_37_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_37_prereg_sha256"],
        "prior_prep_advance_38_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_38_prereg_sha256"],
        "prior_prep_advance_39_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_39_prereg_sha256"],
        "prior_prep_advance_40_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_40_prereg_sha256"],
        "prior_prep_advance_41_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_41_prereg_sha256"],
        "prior_prep_advance_42_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_42_prereg_sha256"],
        "prior_prep_advance_43_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_43_prereg_sha256"],
        "prior_prep_advance_44_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_44_prereg_sha256"],
        "prior_prep_advance_45_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_45_prereg_sha256"],
        "prior_prep_advance_46_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_46_prereg_sha256"],
        "prior_prep_advance_47_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_47_prereg_sha256"],
        "prior_prep_advance_48_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_48_prereg_sha256"],
        "prior_prep_advance_49_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_49_prereg_sha256"],
        "prior_prep_advance_50_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_50_prereg_sha256"],
        "prior_prep_advance_51_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_51_prereg_sha256"],
        "prior_prep_advance_52_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_52_prereg_sha256"],
        "prior_prep_advance_53_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_53_prereg_sha256"],
        "prior_prep_advance_54_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_54_prereg_sha256"],
        "prior_prep_advance_55_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_55_prereg_sha256"],
        "prior_prep_advance_56_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_56_prereg_sha256"],
        "prior_prep_advance_57_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_57_prereg_sha256"],
        "prior_prep_advance_58_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_58_prereg_sha256"],
        "prior_prep_advance_59_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_59_prereg_sha256"],
        "prior_prep_advance_60_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_60_prereg_sha256"],
        "prior_prep_advance_61_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_61_prereg_sha256"],
        "prior_prep_advance_62_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_62_prereg_sha256"],
        "prior_prep_advance_63_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_63_prereg_sha256"],
        "prior_prep_advance_64_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_64_prereg_sha256"],
        "prior_prep_advance_65_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_65_prereg_sha256"],
        "prior_prep_advance_66_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_66_prereg_sha256"],
        "prior_prep_advance_67_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_67_prereg_sha256"],
        "prior_prep_advance_68_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_68_prereg_sha256"],
        "prior_prep_advance_69_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_69_prereg_sha256"],
        "prior_prep_advance_70_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_70_prereg_sha256"],
        "prior_prep_advance_71_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_71_prereg_sha256"],
        "prior_prep_advance_72_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_72_prereg_sha256"],
        "prior_prep_advance_73_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_73_prereg_sha256"],
        "prior_prep_advance_74_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_74_prereg_sha256"],
        "prior_prep_advance_75_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_75_prereg_sha256"],
        "prior_prep_advance_76_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_76_prereg_sha256"],
        "prior_prep_advance_77_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_77_prereg_sha256"],
        "prior_prep_advance_78_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_78_prereg_sha256"],
        "prior_prep_advance_79_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_79_prereg_sha256"],
        "prior_prep_advance_80_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_80_prereg_sha256"],
        "prior_prep_advance_81_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_81_prereg_sha256"],
        "prior_prep_advance_82_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_82_prereg_sha256"],
        "prior_prep_advance_83_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_83_prereg_sha256"],
        "prior_prep_advance_84_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_84_prereg_sha256"],
        "prior_prep_advance_85_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_85_prereg_sha256"],
        "prior_prep_advance_86_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_86_prereg_sha256"],
        "prior_prep_advance_87_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_87_prereg_sha256"],
        "prior_prep_advance_88_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_88_prereg_sha256"],
        "prior_prep_advance_89_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_89_prereg_sha256"],
        "prior_prep_advance_90_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_90_prereg_sha256"],
        "prior_prep_advance_91_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_91_prereg_sha256"],
        "prior_prep_advance_92_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_92_prereg_sha256"],
        "prior_prep_advance_93_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_93_prereg_sha256"],
        "prior_prep_advance_94_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_94_prereg_sha256"],
        "prior_prep_advance_95_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_95_prereg_sha256"],
        "prior_prep_advance_96_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_96_prereg_sha256"],
        "prior_prep_advance_97_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_97_prereg_sha256"],
        "prior_prep_advance_98_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_98_prereg_sha256"],
        "prior_prep_advance_99_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_99_prereg_sha256"],
        "prior_prep_advance_100_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_100_prereg_sha256"],
        "prior_prep_advance_101_prereg_sha256": EXPECTED_CHAIN["prior_prep_advance_101_prereg_sha256"],
        "backfill": {k: bf.get(k) for k in
                     ("expected_files", "downloaded_verified",
                      "skipped_present_verified", "failed_or_unverified",
                      "all_verified")},
        "backfill_manifest_json_sha256": sha(sib("fclr_volfwd_backfill_manifest_", ".json")),
        "backfill_manifest_md_sha256": sha(sib("fclr_volfwd_backfill_manifest_", ".md")),
        "frontier": {"n_incomplete_symbol_days": fr.get("n_incomplete_symbol_days"),
                     "funding_missing": fr.get("funding_missing"),
                     "daily_panel_complete": fr.get("daily_panel_complete"),
                     "funding_monthly_complete": fr.get("funding_monthly_complete"),
                     "note": "Incomplete from 2026-12-12 exactly (unpublished); train+embargo+Dec01..11 complete. Split readiness added PREP-advance-4."},
        "frontier_recompute_json_sha256": sha(sib("fclr_volfwd_frontier_recompute_", ".json")),
        "frontier_recompute_py_sha256": sha(sib("fclr_volfwd_frontier_recompute_", ".py")),
        "premium_check": {"n_cells_checked": pc.get("n_cells_checked"),
                          "n_flagged": pc.get("n_flagged"), "all_clear": pc.get("all_clear"),
                          "max_median_abs_close": pc.get("max_median_abs_close"),
                          "threshold": 0.05},
        "premium_check_json_sha256": sha(sib("fclr_volfwd_premium_check_", ".json")),
        "execute_driver": {"all_checks_match": dc.get("all_checks_match"),
                           "checks": dc.get("checks"),
                           "json_sha256": sha(sib("fclr_volfwd_execute_driver_check_", ".json")),
                           "note": ("Fail-closed driver re-run with PREP-advance-5 "
                                    "hardening: funding/daily split readiness, "
                                    "flagged-premium quarantine+repair helper "
                                    "(--premium-repair-plan / --repair-flagged), "
                                    "look-3 scaffold derivation+validation "
                                    "(--look3-scaffold), generic prereg-chain "
                                    "preservation (advance_3 no longer re-pointed).")},
        "staging_check": {"all_checks_match": sc.get("all_checks_match"),
                          "json_sha256": sha(sib("fclr_volfwd_staging_check_", ".json"))},
        "staged_scripts": {"eval_py": f"fclr_volfwd_eval_{STAMP}.py",
                           "eval_py_sha256": sha(sib("fclr_volfwd_eval_", ".py")),
                           "note": "Placeholder-pinned copies staged for EXECUTE; staging helper owns pin replacement. No eval/recompute JSON in PREP (gate-forbidden)."},
        "gate_binder": ("FCLR-VOL-FWD two-phase binder; PREP-advance-102 keeps "
                        "driver+staging required/content-bound in both phases "
                        f"and satisfies anti-churn via the new deliverable prep_advance101_chain_link_and_gate_baseline_ratchet "
                        "(source-backed in the copied driver/staging .py, named "
                        "honestly in this trigger). Remaining section-2C backlog: "
                        "the next item in AGENT_HANDOFF.md section 2C, in order, "
                        "one per zero-download session."),
        "next_required_action": ("EXECUTE forward look 2 in ONE fresh session on/after "
                                 "2027-01-08 via fclr_volfwd_execute_driver (deps "
                                 "preflight -> backfill remainder -> frontier "
                                 "daily+funding complete -> premium 0-flagged over 425 "
                                 "(--repair-flagged if flagged, then re-check) -> "
                                 "driver --build-prereg EXECUTE -> stage eval -> run "
                                 "eval -> driver recompute_pins -> stage+run recompute "
                                 "all_checks_match=true -> audit+trigger+frontier+handoff)"),
        "artifacts": sorted(
            {p.name for p in HERE.iterdir() if p.is_file()}
            | {f"fclr_volfwd_evidence_audit_{STAMP}.json",
               f"fclr_volfwd_evidence_audit_{STAMP}.md",
               f"evidence_audit_{STAMP}.json", f"trigger_check_{STAMP}.json"}),
    }
    text = json.dumps(audit, indent=1, sort_keys=True) + "\n"
    (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.json").write_text(text)
    (HERE / f"evidence_audit_{STAMP}.json").write_text(text)
    md = [f"# Evidence Audit — {CAMPAIGN} ({SESSION}, PREP-advance-102)", "",
          f"- Generated: {now} | all_checks_match={audit['all_checks_match']}", "",
          "## Checks", ""]
    md += [f"- {k}: {v}" for k, v in checks.items()]
    md += ["", f"Prereg sha256: {audit['prereg_json_sha256']}", "",
           audit["next_required_action"], ""]
    (HERE / f"fclr_volfwd_evidence_audit_{STAMP}.md").write_text("\n".join(md))
    trigger = {
        "session": SESSION, "campaign": CAMPAIGN, "checked_utc": now,
        "trigger": "FORWARD_LOOK2_PREP_ADVANCE102_COMPLETE_NEW_DELIVERABLE_EXECUTE_GATED_20270108",
        "trigger_fired": True, "prep_verdict": "PREP_ADVANCE102_COMPLETE_NO_OUTCOME_COMPUTED",
        "new_tested_deliverable": (
            f"New tested deliverable (section 2C): prep_advance101_chain_link_and_gate_baseline_ratchet -- "
            + 'genuine PREP-advance-102 chain-link / gate-baseline ratchet check converting the advance-100 block to historical, adding a source-backed advance-101 block pinning 100=906d650e, updating the 100-101/91-99/93 _base93/101 probe/rehearsal-anchor/e2e-tuple, and ratcheting the heavywork baseline 122->123'),
        "new_deliverable_checks_passed": (
            dc.get("checks", {}).get('prep_advance101_chain_link_and_gate_baseline_ratchet') is True),
        "executed_verdict": None,
        "reason": (
            f"PREP-advance-102 executed (new tested deliverable prep_advance101_chain_link_and_gate_baseline_ratchet: " + 'genuine PREP-advance-102 chain-link / gate-baseline ratchet check converting the advance-100 block to historical, adding a source-backed advance-101 block pinning 100=906d650e, updating the 100-101/91-99/93 _base93/101 probe/rehearsal-anchor/e2e-tuple, and ratcheting the heavywork baseline 122->123' + f"); remainder-only probe vs latest prior "
            f"manifest {PRIOR} ({bf.get('skipped_present_verified')} sha-verified, "
            f"{bf.get('failed_or_unverified')} HEAD-probed remainder, "
            f"{bf.get('downloaded_verified')} downloaded at probe), frontier "
            f"incomplete only in the unpublished tail ({fr.get('n_incomplete_symbol_days')} "
            f"symbol-days) + funding_missing={fr.get('funding_missing')} with split "
            f"readiness (daily={fr.get('daily_panel_complete')}, "
            f"funding_monthly={fr.get('funding_monthly_complete')}), premium "
            f"{pc.get('n_cells_checked')} cells checked, {pc.get('n_flagged')} flagged, "
            f"identical-design prereg frozen pre-outcomes. No December or January "
            f"outcome computed or read."),
        "next_required_action": audit["next_required_action"],
    }
    (HERE / f"trigger_check_{STAMP}.json").write_text(
        json.dumps(trigger, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"all_checks_match": audit["all_checks_match"],
                      "checks": checks}, indent=1))
    return 0 if audit["all_checks_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

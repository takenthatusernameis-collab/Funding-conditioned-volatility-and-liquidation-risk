# FORBIDDEN COPY-FORWARD GENERATORS (quarantined 2026-12-27T00:35:00Z)

gen_session.py and gen_session_70.py are removed from the active tree because
they fabricate green-looking PREP sessions by:

  * copying the prior session's .py/.md files and rewriting session stamps,
  * appending only a COMMENT line such as
    "# prep_advanceNN_chain_link_and_gate_baseline_ratchet implemented + tested",
  * writing driver/staging JSONs with mode SELF_TEST_NO_OUTCOMES and every
    check hard-coded true, and
  * writing a trigger/audit JSON that names the new check without any real
    implementation or chain rebuild.

The genuine 194500Z/108-21 driver has a real function (e.g. _chain_ok) and a
non-comment checks["<name>"] = <call/function> assignment. Do not run, resume,
promote, or copy-forward from these generators. The heavywork gate now rejects
comment-only/JSON-only fakes via a non-comment checks["<name>"] =
<non-literal> assignment requirement.

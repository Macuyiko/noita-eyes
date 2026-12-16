import runpy

from check import HERE, read, sha


mode_audit = HERE / "audit.json"
support_audit = HERE / "support_audit.json"
main, support = read(mode_audit), read(support_audit)
assert main["status"] == support["status"] == "PASS"
assert main["result_sha256"] == sha(HERE / "result.json")
assert support["mode_audit_sha256"] == sha(mode_audit)
assert support["support_sha256"] == sha(HERE / "support.json")
assert main["cases"][-2]["clique"] == main["cases"][-1]["clique"] == 17
register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
register("N962", [
    "N963", "Arbitrary-permutation landing-skip mode and first-landing projections", "OBSERVED",
    "Full1036/1009; exact observable clique forces at least 17 input permutations without ties. "
    "Two42-input full plants replay; pair projection SAT on both policies and all cases. "
    "Eyes all93 selected modes close to691 partial maps; tie-free selection conflicts, "
    "as do some plant selections. Separate exact-degree support SAT at17/37 Eyes and42 plants. "
    "No joint selection/complete permutation witness, key or plaintext. "
    "AuditSHA256=" + sha(mode_audit) + " SupportAuditSHA256=" + sha(support_audit),
    "experiments/landing_skip_permutation_modes/RESULTS.md",
    "Combine forced-identification and common-support constraints before physical completion."
], HERE, "support_audit.json")

import runpy

from run import HERE, read, sha


audit = read(HERE/"audit.json")
assert audit["status"] == "PASS" and audit["recovered_controls"] == 2
assert audit["verified_component_matchings"] == 16272
assert all(sha((HERE/p).read_bytes())==digest for p,digest in audit["hashes"].items())
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N964", [
    "N965", "Exact cyclic key recovery given true first-landing support", "OBSERVED",
    "Both full N942 true supports recover unordered42-code books by directed refinement and "
    "verified83-cycle, no supplied ring/codes/trace, all1009 emissions/all93 ties/global inverse. "
    "Two degree/loop-preserving switched controls fail invariance. Four archived Eyes supports "
    "fail ring invariants (mixed identity entries); both plant refits fail too. All16272 "
    "component-wise full matching necessary tests pass including refit Eyes17/37. "
    "No target codebook, exclusion of either degree, plaintext or held-out result. AuditSHA256="
    +sha((HERE/"audit.json").read_bytes()),
    "experiments/landing_skip_support_symmetry/RESULTS.md",
    "Find a support using identifiable structural evidence or require globally compatible code permutations."
], HERE, "audit.json")

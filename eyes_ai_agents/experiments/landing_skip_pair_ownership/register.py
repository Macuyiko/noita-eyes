import runpy

from run import HERE, read, sha


audit = read(HERE/"audit.json")
assert audit["status"] == "PASS"
assert all(sha((HERE/path).read_bytes())==digest for path,digest in audit["hashes"].items())
assert [mode["minimum_long"] for mode in audit["modes"]]==[2,1,1,2]
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N967", [
    "N968", "Unordered short-cycle ownership gives a two-tie four-cell obstruction", "OBSERVED",
    "Full1036/1009. Short-cycle globally unique book assigns each unordered nonreturn chord "
    "to one input. E2[66]/[101] plus E4[59]/E5[60] ties force opposite conclusions from "
    "disjoint predecessor sets and same unordered pair25/45. Excludes any cycles<=3 book "
    "with both ties; other tested window subsets locally pass. Arbitrary book with both ties "
    "needs implicated long cycles mode minima2/1/1/2, sharp for four cells via full83 two-code "
    "witnesses. Two new affine-line controls K17/37 globally replay all93. No full Eyes "
    "witness or plaintext. AuditSHA256="+sha((HERE/"audit.json").read_bytes()),
    "experiments/landing_skip_pair_ownership/RESULTS.md",
    "Use the proved input inequality and long-cycle constraint under those two ties."
], HERE, "audit.json")

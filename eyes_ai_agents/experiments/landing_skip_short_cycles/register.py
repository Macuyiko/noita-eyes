import runpy

from run import HERE, read, sha


audit = read(HERE/"audit.json")
assert audit["status"] == "PASS"
assert all(sha((HERE/file).read_bytes())==digest for file,digest in audit["hashes"].items())
assert [(r["k"],r["status"]) for r in audit["cases"][-1]["certified"]]==[
    (6,"VERIFIED_UNSAT"),(7,"SAT")]
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N966", [
    "N967", "Short-cycle landing skip and exact lag-two partition bound", "OBSERVED",
    "Full1036/1009. Repeated reciprocal chord17/36 proves four observed cells use "
    "one2-cycle code if all cycles<=3; no ties needed, order-dividing3 excluded. "
    "Local single-code constraints pass with or without93 ties for <=3. Two new "
    "spliced three-part controls K17/26 all states/replay. Actual nonreturn graph "
    "775 edges K6 clique, checked six-color UNSAT and seven-color SAT, excludes "
    "fixed <=6 partitions with all nonreturns crossing. No broader short-cycle "
    "exclusion, key or plaintext. AuditSHA256="+sha((HERE/"audit.json").read_bytes()),
    "experiments/landing_skip_short_cycles/RESULTS.md",
    "Any surviving short-cycle book must explain the forced 17/36 input and admit a nonreturn graph requiring seven parts."
], HERE, "audit.json")

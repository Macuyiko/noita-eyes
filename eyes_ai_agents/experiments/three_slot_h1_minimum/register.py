import runpy

from run import HERE, read, sha


if __name__ == "__main__":
    path = HERE / "audit.json"
    audit = read(path)
    assert audit["status"] == "PASS" and set(audit["proofs"]) == {"2", "3", "4"}
    assert audit["result_sha256"] == sha(HERE / "result.json")
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N985", [
        "N986", "At least five of the E2 H1 ties must fail in a one-parent fit", "OBSERVED",
        "Full1036 exposed, E2raw[3:118), arbitrary entry deck, uncapped leaf pools. "
        "Direct Boolean optional path selectors with conditional internal arc symmetry; "
        "at-most2/3/4 tie deletions each VERIFIED UNSAT by regenerated CNF/Glucose/DRAT. "
        "Pinned plant zero cuts and actual old pinned word exact deletion threshold PASS. "
        "At most25/30 H1 ties in any one-parent fit, tightness untested, no plaintext. "
        "AuditSHA256=" + sha(path),
        "experiments/three_slot_h1_minimum/RESULTS.md",
        "Seek a structurally better full-tie mechanism and use the bound to calibrate tolerated alignment failures."
    ], HERE, path.name)

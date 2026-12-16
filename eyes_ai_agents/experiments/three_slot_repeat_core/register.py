import runpy

from core import HERE, read, sha


if __name__ == "__main__":
    path = HERE / "audit.json"
    audit = read(path)
    assert audit["status"] == "PASS"
    assert audit["result_sha256"] == sha(HERE / "result.json")
    assert audit["verified_proofs"]["local"]["region"] == [39, 110]
    assert audit["verified_proofs"]["local"]["ties"] == [13, 2]
    assert all(case["status"] == "SAT" for case in audit["local_singletons"])
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N980", [
        "N981", "A two-tie E2 obstruction for every one-parent three-slot recipe", "OBSERVED",
        "Full1036 exposed. Exact uncapped N980 Boolean relaxation. E2[54]=input[89] and E2[55]=input[90] "
        "jointly impossible on full E2[3:118) and local[39:110), both Glucose/DRAT regenerated and reverified. "
        "Each singleton and both one-cell flank trims clause-checked SAT locally. "
        "Single discovery5SAT25UNKNOWN, adjacent14 trials2SAT11UNKNOWN1UNSAT, no global minimum. "
        "Local190173 clauses/core4214. Full untied and fixed planted controls PASS. "
        "Model-conditional, no plaintext. AuditSHA256=" + sha(path),
        "experiments/three_slot_repeat_core/RESULTS.md",
        "Test the next topology class on E2 and distinguish local obstruction recovery from a full tied replay."
    ], HERE, "audit.json")

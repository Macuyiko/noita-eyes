import runpy

from catalogue import HERE, ROOT, TOOLS, onehot


if __name__ == "__main__":
    file = HERE / "audit.json"
    audit = onehot.read(file)
    assert audit["status"] == "PASS" and len(audit["cases"]) == 8
    assert audit["result_sha256"] == onehot.sha(HERE / "result.json")
    assert onehot.read(TOOLS / "audit.json")["proven"]
    assert onehot.read(HERE.parent / "three_slot_three_parents/initial_proof.json")["status"] == "VERIFIED_UNSAT"
    for tag, row in audit["cases"].items():
        assert row["status"] == "VERIFIED_UNSAT"
        assert onehot.sha(HERE / (tag + ".recheck.log")) == row["recheck_sha256"]
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N988", [
        "N989", "Every three-parent 83-card backbone fails the full E2 repeat", "OBSERVED",
        "Canonical full1036 exposed, E2raw[3:118)/115/all30H1/arbitrary 83-deck, cap38. "
        "All eight formerly open backbones VERIFIED UNSAT via binary-time CaDiCaL/LRAT; "
        "full and trimmed verified in Linux, exported condensed proof independently rechecked. "
        "4byte-identical prior targets and 4new exact formulas regenerated; prior pinned replay controls. "
        "Together with N983+N988 all10, N980+N982 conditional >=4parent pairs. "
        "No historical key or plaintext. AuditSHA256=" + onehot.sha(file),
        "experiments/three_slot_lrat_catalogue/RESULTS.md",
        "Search the next parent class symbolically rather than enumerating attachment trees."
    ], HERE, file.name)

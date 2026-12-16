import runpy

from batch import HERE, onehot


if __name__ == "__main__":
    path = HERE / "audit.json"
    audit = onehot.read(path)
    assert audit["status"] == "PASS" and len(audit["cases"]) == 8
    assert audit["result_sha256"] == onehot.sha(HERE / "result.json")
    for name, case in audit["cases"].items():
        expected = "UNSATISFIABLE" if name.startswith("path_") else "UNRUN"
        assert case["eyes"]["status"] == expected
    assert audit["retained_edge_proof"]["status"] == "UNRESOLVED"
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N986", [
        "N987", "Binary-time PaInleSS scan of all eight remaining three-parent layouts", "UNRESOLVED",
        "Full1036 exposed, E2raw[3:118)/115/all30H1, cap38/83cards/arbitrary deck. "
        "Exact N984 encoder, 8pinned PASS, 4chain blind PASS, actual four native UNSAT "
        "42.47–68.26s seven active workers. Tail edge and three forks blind UNKNOWN actual unrun. "
        "20 CNFs regenerated, models checked, physical forward/reverse audit PASS. "
        "Retained N984 edge-H DRAT Linux360.60s TIMEOUT. No certified new exclusion or plaintext. "
        "AuditSHA256=" + onehot.sha(path),
        "experiments/three_slot_binary_catalogue/RESULTS.md",
        "Check direct LRAT proof on the fastest actual path and avoid confusing blind timeout with infeasibility."
    ], HERE, path.name)

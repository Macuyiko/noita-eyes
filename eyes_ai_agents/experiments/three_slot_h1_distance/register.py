import runpy

from distance import HERE, original


if __name__ == "__main__":
    path = HERE / "audit.json"
    audit = original.read(path)
    assert audit["status"] == "PASS" and audit["result_sha256"] == original.sha(HERE / "result.json")
    assert [audit["cases"][str(i)]["status"] for i in range(5, 9)] == ["VERIFIED_UNSAT"] * 3 + ["UNKNOWN_OUTER"]
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N989", [
        "N990", "At least eight H1 ties must fail in any single-parent fit", "OBSERVED",
        "Full1036 exposed, E2raw[3:118), arbitrary deck and unrestricted pools. Exact N986 optional-tie encoding "
        "budgets5/6/7 independently VERIFIED UNSAT with regenerated DIMACS/DRAT; budget8 outer UNKNOWN. "
        "N986 pinned threshold controls retained. At most22/30 ties, no tightness, specific bad tie, or plaintext. "
        "AuditSHA256=" + original.sha(path),
        "experiments/three_slot_h1_distance/RESULTS.md",
        "Prefer discriminants that distinguish more flexible physical models from the historical mechanism."
    ], HERE, path.name)

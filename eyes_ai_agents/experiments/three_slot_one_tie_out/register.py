import runpy

from run import HERE, ROOT, read, sha


if __name__ == "__main__":
    audit = read(HERE / "audit.json")
    result = read(HERE / "result.json")
    assert audit["status"] == "PASS" and audit["tiny"] == 812
    assert audit["result_sha256"] == sha(HERE / "result.json")
    for tag in ("13", "14"):
        assert result["cases"][tag]["open"]["status"] == "VERIFIED_UNSAT"
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N984", [
        "N985", "One wrong H1 equality cannot rescue a single-parent three-slot recipe", "OBSERVED",
        "Full1036 exposed, E2raw[3:118), arbitrary entry deck, pool limits removed. "
        "N981 says only possible single deletions54↔89 or55↔90; each remaining29-tie case "
        "independently Glucose/DRAT VERIFIED UNSAT, byte-regenerated. "
        "Original known115-cell/30-tie control and812 literal tiny cases PASS. "
        "At least two H1 mismatches conditionally. AuditSHA256=" + sha(HERE / "audit.json"),
        "experiments/three_slot_one_tie_out/RESULTS.md",
        "Use independent bounded deletion selectors to test how far the fixed family lies from all 30 equalities."
    ], HERE, "audit.json")

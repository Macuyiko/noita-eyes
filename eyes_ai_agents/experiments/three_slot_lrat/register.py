import json
import runpy

from run import HERE, ROOT, read, sha


if __name__ == "__main__":
    path = HERE / "result.json"
    receipt = read(path)
    for relative, digest in receipt["hashes"].items():
        assert sha(ROOT / relative) == digest
    cases = receipt["cases"]
    assert cases["tiny_solve"]["exit"] == cases["tiny_check"]["exit"] == 20
    assert cases["tiny_wrong"]["exit"] == 1 and cases["tiny_sat"]["exit"] == cases["pinned"]["exit"] == 10
    assert "s VERIFIED" in (HERE / "tiny-check.log").read_text()
    assert "s VERIFIED" not in (HERE / "tiny-wrong.log").read_text()
    staged_file = HERE / "staged.json"
    staged = read(staged_file) if staged_file.exists() else None
    if staged is not None:
        assert cases["actual"]["exit"] is None
        for relative, digest in staged["hashes"].items():
            assert sha(ROOT / relative) == digest
    direct = receipt["status"] == "VERIFIED_UNSAT"
    proven = direct or (staged is not None and staged["status"] == "VERIFIED_UNSAT")
    if direct:
        assert cases["actual"]["exit"] == cases["proof"]["exit"] == 20
        assert "s VERIFIED" in (HERE / "proof.log").read_text()
    if proven and not direct:
        assert staged["exit"] == 20 and "s VERIFIED" in (HERE / "staged.log").read_text()
        exported = HERE / "path-tt-staged.lrat"
        recheck = HERE / "export_recheck.log"
        same = recheck.read_text(encoding="utf-8-sig")
        assert "s VERIFIED" in same and sha(exported) + "  /tmp/recheck.lrat" in same
        target = ROOT / "experiments/three_slot_binary_catalogue/path_TT_eyes.cnf"
        assert sha(target) + "  /tmp/recheck.cnf" in same
    evidence = HERE / "audit.json"
    evidence.write_text(json.dumps({"status": "PASS", "proven": proven,
                                    "original_sha256": sha(path),
                                    "staged_sha256": sha(staged_file) if staged else None,
                                    "export_recheck_sha256": sha(recheck) if proven and not direct else None},
                                   indent=2) + "\n", encoding="utf-8")
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N987", [
        "N988", "Direct LRAT certification of the full E2 three-parent tail-tail path",
        "OBSERVED" if proven else "UNRESOLVED",
        "Same exact N987 path_TT binary CNF, E2raw[3:118)/115/all30H1/cap38/arbitrary entry deck, full1036 exposed. "
        "CaDiCaL1.9.1 direct binary LRAT, immutable Linux image and pinned independent lrat-trim. "
        "Tiny real proof accepted, false proof rejected, native SAT and full pinned model every clause checked. "
        + ("Actual UNSAT and independently VERIFIED LRAT." if proven else "Actual exclusion remains unresolved.")
        + " No other topology, common reset or plaintext claim. AuditSHA256=" + sha(evidence),
        "experiments/three_slot_lrat/RESULTS.md",
        "Use the outcome to guide which three-parent branches deserve exact physical proof work."
    ], HERE, evidence.name)

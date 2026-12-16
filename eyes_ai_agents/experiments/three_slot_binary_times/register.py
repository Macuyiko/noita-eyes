import runpy

from pilot import HERE, ROOT, onehot


if __name__ == "__main__":
    audit = onehot.read(HERE / "audit.json")
    proof = onehot.read(HERE / "proof_linux.json")
    assert audit["status"] == "PASS"
    assert audit["result_sha256"] == onehot.sha(HERE / "result.json")
    assert audit["cases"]["blind"]["replay"] == {"cells": 115, "ties": 30}
    assert audit["cases"]["eyes"]["status"] == "UNSATISFIABLE"
    for file in ("proof.json", "proof_linux.json"):
        for p, digest in onehot.read(HERE / file)["hashes"].items():
            assert onehot.sha(ROOT / p) == digest
    verified = proof["status"] == "VERIFIED_UNSAT"
    marker = b"s VERIFIED" in (HERE / "proof_checker_linux.log").read_bytes()
    assert verified == marker
    registration = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    registration("N983", [
        "N984", "Binary-time PaInleSS fit and proof check for the three-parent head edge",
        "OBSERVED" if verified else "UNRESOLVED",
        "Full1036 exposed, E2raw3:118/all30H1/83cards arbitrary deck, only backbone[0,1,0]. "
        "Direct binary-time formula matches520 tiny projections, input CNFs regenerated and SAT clauses audited. "
        "PaInleSS16 planted115cells/30ties blind replay SAT46.39s, actual160k-vars UNSAT34.05s. "
        "Standalone Kissat UNSAT67.37s on exact CNF. Windows DRAT check stops near first0x1A; "
        + ("same binary proof Linux independently VERIFIED." if verified else "Linux check leaves proof unresolved.")
        + " No plaintext, common reset or other backbone result. AuditSHA256=" + onehot.sha(HERE / "audit.json"),
        "experiments/three_slot_binary_times/RESULTS.md",
        "Apply the binary-time representation to the other three-parent backbones with the same gates."
    ], HERE, "proof_linux.json")

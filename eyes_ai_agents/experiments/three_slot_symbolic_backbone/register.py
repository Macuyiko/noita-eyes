import runpy

from run import HERE, read, sha


if __name__ == "__main__":
    path = HERE / "audit.json"
    info = read(path)
    assert info["status"] == "PASS" and info["result_sha256"] == sha(HERE / "result.json")
    assert info["tiny_4"]["labelled_charts"] == 105
    assert info["cases"]["pinned"]["replay"] == {"cells": 115, "ties": 30, "parents": [0, 0, 1, 3]}
    for tag in ("blind", "eyes"):
        assert info["cases"][tag]["status"] == "UNKNOWN" and info["cases"][tag]["active_workers"] == 12
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N990", [
        "N991", "Symbolic four-parent three-slot model with all E2 repeat ties", "UNRESOLVED",
        "Full1036 exposed, E2raw[3:118)/115/all30H1/arbitrary 83-deck. "
        "Globally conditioned earlier-parent attachment choices cover up-to4, mirrored Binary/37-unnamed. "
        "Pinned unknown-chart recovery [0,0,1,3] physical forward/reverse PASS; "
        "independent tiny105-label-chart audit PASS. 12workers blind and actual fully searched/UNKNOWN105.65/105.62s. "
        "All CNFs regenerated/SAT clauses checked. No actual witness, exclusion or plaintext. AuditSHA256=" + sha(path),
        "experiments/three_slot_symbolic_backbone/RESULTS.md",
        "Use deductions shared by attachment layouts or seek independent construction evidence before scaling."
    ], HERE, path.name)

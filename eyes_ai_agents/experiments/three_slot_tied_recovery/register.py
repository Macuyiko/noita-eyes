import json
import runpy
from pathlib import Path

from check import HERE, read, sha


if __name__ == "__main__":
    cp = read(HERE / "audit.json")
    boolean = read(HERE / "audit_boolean.json")
    assert cp["status"] == boolean["status"] == "PASS"
    assert cp["result_sha256"] == sha(HERE / "result.json")
    assert boolean["result_sha256"] == sha(HERE / "boolean.json")
    assert cp["cases"]["h23"]["blind"]["ties"] == 63
    assert cp["cases"]["h23"]["eyes"]["status"] == "UNKNOWN"
    assert boolean["full"]["blind"]["workers_with_conflicts_and_decisions"] == 16
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    receipt = HERE / "audit_combined.json"
    receipt.write_text(json.dumps({name: sha(HERE / name) for name in
                                   ("audit.json", "audit_boolean.json")}, indent=2) + "\n")
    register("N977", [
        "N978", "Exact full-body N933 tie recovery on the N977 pooled three-slot recipe", "UNRESOLVED",
        "Full1036 exposed, raw3 bodies, independent decks, 27 spare/9head/4tail leaves plus parent. "
        "H1 E2 115cells/30ties pinned PASS, CP16 blind UNKNOWN60.71s, actual unrun. "
        "H23 E4/E5/W4 344cells/63ties pinned and blind CP16 replay PASS38.22s, actual UNKNOWN62.31s. "
        "PaInleSS16 direct Boolean next-use path H1 539170 clauses same plant UNKNOWN60.61s, "
        "16 active workers, pinned 539400 clauses independently checked and replayed, 468 tiny projections PASS. "
        "No actual tied witness, exclusion, common reset or plaintext. AuditSHA256=" + sha(receipt),
        "experiments/three_slot_tied_recovery/RESULTS.md",
        "Separate each actual cross-panel alignment to localize the hard coupled case, then retest the overlap."
    ], HERE, receipt.name)

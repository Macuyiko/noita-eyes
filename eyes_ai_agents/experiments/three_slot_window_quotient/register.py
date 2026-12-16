import runpy

from check_windows import HERE, read, sha


if __name__ == "__main__":
    audit_file = HERE / "audit.json"
    audit = read(audit_file)
    assert audit["status"] == "PASS"
    assert audit["result_sha256"] == sha(HERE / "result.json")
    assert audit["witnesses_sha256"] == sha(HERE / "witnesses.json")
    assert audit["cases"]["h2"]["eyes"]["ties"] == 31
    assert audit["cases"]["h3"]["eyes"]["ties"] == 32
    assert audit["cases"]["h23"]["eyes"]["status"] == "UNKNOWN"
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N978", [
        "N979", "Exact unnamed window alignment gives separate full H2 and H3 Eyes replays", "COMPATIBLE",
        "N977 fixed27/9/4+parent recipe, full1036 exposed/raw3 bodies and independent decks. "
        "Match internal consecutive-use arcs and input types; each partner independently renames within pools, "
        "1,118,480 word-pair audit PASS. Same projected source978001 pinned/blind all three gates PASS. "
        "Actual H2 227cells/31ties SAT13.74s, H3 233cells/32ties SAT22.98s, joint 344cells/63ties UNKNOWN76.53s. "
        "Two independently forward/reverse-verified full1009 witnesses. No joint fit, H1, common reset or plaintext. "
        "AuditSHA256=" + sha(audit_file),
        "experiments/three_slot_window_quotient/RESULTS.md",
        "Use the separate actual witness traces to guide a frozen joint fit, or seek independent shared-key evidence."
    ], HERE, audit_file.name)

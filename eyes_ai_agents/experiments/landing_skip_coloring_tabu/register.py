import runpy

from run import HERE, read, sha


audit = read(HERE/"audit.json")
assert audit["status"] == "PASS"
assert all(sha(HERE/path)==digest for path,digest in audit["hashes"].items())
assert [row["direct"] for row in audit["verified"]] == [6,28]
assert not any(row["eyes_run"] for row in audit["verified"])
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N965", [
    "N966", "Direct coloring and local repair on degree-matched nonsolvable controls", "OBSERVED",
    "Two full one-swap support controls K17/37 with all93 ties, checked globally. "
    "16x150k tabu each, best6/28 conflicts but at least1155/2745 color disagreements "
    "after any relabeling. No strict two-color exchange on32 blind starts. "
    "Both one-vertex repair controls replay; blind exact assumption repair hit30s after "
    "15/44 cores. Interrupt overrun corrected using conflict slices, no target search. "
    "No compatibility, exclusion or plaintext result for Eyes. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/landing_skip_coloring_tabu/RESULTS.md",
    "Use structure beyond minimizing conflict count to identify permutation maps."
], HERE, "audit.json")

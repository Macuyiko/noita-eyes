import runpy

from prepare import HERE, read, sha


audit = read(HERE/"audit.json")
assert audit["status"] == "PASS"
assert sum(audit["cut_counts"].values()) == 3204
assert all(trial["native"] == "UNKNOWN" for trial in audit["native"])
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N963", [
    "N964", "Fixed support coloring and collision-guided refit for arbitrary landing skip", "OBSERVED",
    "All1036/1009/all93. Both N963 Eyes tables at17 and37 have verified forced same-code "
    "conflicts; both N963 plant projections fail too; both true42 tables pass. Refit adds "
    "3204 independently checked clauses across four cases. Both Eyes degrees pass forced closure "
    "and every local matching on new tables. Native16Kissat Painless on true42 tables UNKNOWN "
    "after60s each; all workers searched, every known-witness CNF clause checked. No native Eyes "
    "run, complete Eyes witness, plaintext or alphabet exclusion. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/landing_skip_permutation_coloring/RESULTS.md",
    "Use stronger or smaller exact coloring or a constructive globally consistent decomposition."
], HERE, "audit.json")

import json
import runpy

from run import CORPUS, HERE, ROOT, eligible, intervals, sha


def read(path):
    return json.loads(path.read_bytes())


if __name__ == "__main__":
    result = read(HERE / "result.json")
    for p, digest in result["hashes"].items():
        assert sha(ROOT / p) == digest
    rows = read(CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    for name, cell in result["cases"].items():
        a, b = cell["scope"]
        text = rows["E2"] if name.startswith("E2_") else rows[name]
        possible = set(intervals(text[a:b], a))
        assert len(possible) == cell["cipher_returns"]
        used = set()
        for pair in cell["certificate"]:
            p = tuple(pair)
            assert p in possible
            current = eligible(p)
            assert used.isdisjoint(current)
            used.update(current)
        assert len(cell["certificate"]) == cell["minimum_repeat_arcs"]
        assert cell["max_distinct_inputs"] == b - a - len(cell["certificate"])
    proof = HERE.parent / "three_slot_symbolic_proof"
    anchor = HERE.parent / "three_slot_anchor_extension"
    cuts = HERE.parent / "three_slot_return_cuts"
    direct = read(proof / "result.json")
    assert direct["status"] == "UNRESOLVED" and direct["docker"]["ExitCode"] == 124
    ar = read(anchor / "audit.json")
    assert ar["status"] == "PASS" and ar["cases"]["eyes"]["status"] == "UNKNOWN"
    cut = read(cuts / "audit.json")
    assert cut["status"] == "PASS" and cut["cases"]["eyes"]["status"] == cut["cases"]["blind"]["status"] == "UNKNOWN"
    register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
    register("N991", [
        "N992", "Full symbolic four-parent LRAT attempt", "UNRESOLVED",
        "Exact audited N991 213192vars/2454227clause body/all30H1/83cards. CaDiCaL Linux local proof output "
        "260s cap, native124 with no verdict or checked proof. Pinned replay and checker controls inherited. No exclusion. "
        "ReceiptSHA256=" + sha(proof / "result.json"),
        "experiments/three_slot_symbolic_proof/RESULTS.md",
        "Constrain feasible physical card routes before searching the full symbolic state."
    ], proof, "result.json")
    register("N992", [
        "N993", "Physical two-sided extension from the 71-cell E2 anchor", "UNRESOLVED",
        "Full1036 exposed. E2 anchor raw[39:110)/all30H1/up-to-four parent/83cards. Exact anonymous card "
        "bijection fringe branching, known plant extends115 in49nodes; two negative fringe controls PASS. "
        "Blind planted SAT71/30; its chosen word reaches86 and node cap200000. Actual anchor UNKNOWN85.54s. "
        "No actual witness or exclusion. AuditSHA256=" + sha(anchor / "audit.json"),
        "experiments/three_slot_anchor_extension/RESULTS.md",
        "Use candidate anchors only with physical bridge support."
    ], anchor, "audit.json")
    register("N993", [
        "N994", "Direct lag-two and short-repeat clauses in the symbolic four-parent model", "UNRESOLVED",
        "Exact N991 prefix plus physically implied lag-two and short-return recurrences. Full1036 exposed, "
        "full E2/all30H1/up-to4. Literal tiny charts PASS, known full planted replay PASS. "
        "Both 12-worker blind and actual UNKNOWN at 85s; original and added clauses audited. "
        "No speedup, witness or exclusion. AuditSHA256=" + sha(cuts / "audit.json"),
        "experiments/three_slot_return_cuts/RESULTS.md",
        "Use the directed route to restrict repeat support to window endpoints."
    ], cuts, "audit.json")
    register("N994", [
        "N995", "Directed card route and endpoint recurrence theorem for three-slot trees", "OBSERVED",
        "Full1036 exposed, every body explicit raw3. Non-emitting moves form directed 83-slot tree, so a "
        "consecutive ciphertext return forces its unique route and recurrence of an endpoint input strictly inside. "
        "107520 literal traces/35488 returns/500 packing comparisons PASS. E2 raw[41:71) and[76:106) each "
        "5 returns, max noncrossing packing3, at most27 different input codes independently of H1. "
        "No chart or plaintext. ReceiptSHA256=" + sha(HERE / "result.json"),
        "experiments/three_slot_return_routes/RESULTS.md",
        "Condition chart searches on directed route reachability and path order."
    ], HERE, "result.json")

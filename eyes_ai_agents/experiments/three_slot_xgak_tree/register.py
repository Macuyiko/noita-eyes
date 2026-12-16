import runpy

from check import HERE,read,sha


audit = read(HERE/"audit.json")
assert audit["status"]=="PASS"
assert all(sha(HERE/path)==digest for path,digest in audit["hashes"].items())
assert audit["triple_oracles"]==137842 and len(audit["returns"])==5
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N973",[
    "N974","Three-slot XGAK rooted-tree classification and anchored return words","OBSERVED",
    "Transitive83 fixed-head forward/reverse unique universalnodoubles,<=3 moved=>K41 and "
    "rooted tree on41head-tail pairs+one spare slot. Lag2 requires one adjacent input repeat "
    "at child and specified parent head/tail; five actual returns exclude root-only star, "
    "one-attachment forces all five same input triple. All169 local3..10 patterns survive "
    "general and both near-star variants; five anchored17 windows each survive. Six full "
    "controls/audit137842 triples. Common reset+stutter means >=2 distinct inputs raw25:33. "
    "No joint Eyes fit or plaintext. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/three_slot_xgak_tree/RESULTS.md",
    "Use the forced three-input word as five anchors for a shared full-panel fit of the one-attachment mechanism."
],HERE,"audit.json")

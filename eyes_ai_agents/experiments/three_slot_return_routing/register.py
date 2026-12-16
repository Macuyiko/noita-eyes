import runpy

from proof import HERE,read,sha


audit = read(HERE/"audit.json")
assert audit["status"]=="PASS"
assert all(sha(HERE/path)==digest for path,digest in audit["hashes"].items())
assert [r["interval"] for r in audit["cases"]]==[[8,79],[26,79]]
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N974",[
    "N975","Exact full-panel next-use routing excludes both one-attachment XGAK orientations","OBSERVED",
    "N974 fullW3 raw3, two pinned and two blind complete41-input-cap controls replay. "
    "Direct next-use chains +5 shared slots CP-SAT16 gives both Eyes INFEASIBLE. "
    "Independent Boolean/Glucose/DRAT excludes head W3[8:79),tail[26:79) even with "
    "generic-cap removed. Both proper endpoint trims each verified physical fit. "
    "150 tiny exhaustive patterns and43818 word recurrences. No proposed PT ties "
    "or reset assumptions. Under N974 premises at least two attachments. "
    "No historical key/plaintext. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/three_slot_return_routing/RESULTS.md",
    "Generalize next-use routing to the ten two-attachment tree types."
],HERE,"audit.json")

import runpy

from proof import HERE,read,sha


audit = read(HERE/"audit.json")
assert audit["status"]=="PASS"
assert all(sha(HERE/path)==digest for path,digest in audit["hashes"].items())
assert len(audit["cases"])==10 and audit["tiny_profiles"]==230
assert all(x["interval"]==[3,124] for x in audit["cases"])
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N975",[
    "N976","All ten two-attachment XGAK tree types excluded on full W3","OBSERVED",
    "Full1036 explicit W3[3:124). Exact 4chain+3sibling+3disjoint types, all10 blind "
    "full physical controls recover. CP16 nine INFEASIBLE one UNKNOWN; new exact "
    "mirror resolves disjointHT. All10 Glucose/DRAT verified including "
    "bidirectional HH/HT, generic count omitted. Independent catalogue,230 tiny "
    "profiles, all proofs regenerated/rechecked. No reset/PTties. N974 family needs "
    "at least3 nonroot attachments. No historical plaintext. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/three_slot_two_attachments/RESULTS.md",
    "Only trees with at least three nonroot attachments remain under the stated assumptions."
],HERE,"audit.json")

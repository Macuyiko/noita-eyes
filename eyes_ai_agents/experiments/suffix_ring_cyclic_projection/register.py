import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
audit_bytes = (HERE / "audit.json").read_bytes()
audit = json.loads(audit_bytes)
spacing = (HERE / "spacing.json").read_bytes()
assert audit["status"] == "PASS" and audit["cases"][-1]["exact"] == [1,2,2]
assert [c["violated_dependencies"] for c in json.loads(spacing)["cases"]] == [23,17,18]
assert audit["result_sha256"] == hashlib.sha256((HERE / "result.json").read_bytes()).hexdigest()
register("N937", [
    "N938", "Cyclic order projection and shared spacing checks for N933", "OBSERVED",
    "Full1036 each, both exposed N927 plants and Eyes, same30/31/32 ties. Exact per-tie positive gap projection "
    "SAT all three; Eyes 3464 of6928 local orders forbidden. Arbitrary fill exact3/4/5 ties of93. "
    "Saved orders violate23/17/18 N935 branching-independent rank dependencies, excluding all spacings "
    "of those three orders. Both known generating rings pass. All clauses, local pattern counts and full "
    "replays audited. No complete witness, exclusion of whole family, prediction or plaintext. "
    "AuditSHA256=" + hashlib.sha256(audit_bytes).hexdigest() + " SpacingSHA256=" + hashlib.sha256(spacing).hexdigest(),
    "experiments/suffix_ring_cyclic_projection/RESULTS.md",
    "Equal-sum constraints on omission orientations could repair the local-order relaxation."
], HERE, "audit.json")

import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
evidence = (HERE/"audit.json").read_bytes()
audit = json.loads(evidence)
raw = (HERE/"result.json").read_bytes()
result = json.loads(raw)
assert audit["status"]=="PASS" and audit["result_sha256"]==hashlib.sha256(raw).hexdigest()
assert audit["checks"][-1]["caps"]==["COLLISIONS"]*4+["UNKNOWN"]
assert [c["control"]["actual_distinct_skips"] for c in result["cases"][:2]]==[2,3]
assert all(c["checks"][-1]["survivor"]==c["control"]["skip_ids"] for c in result["cases"][:2])
register("N944",[
    "N945","Certified lower bound of four tied landing skips on an arbitrary shared ring","OBSERVED",
    "Full1036 each, both exposed N942 plants and Eyes, 93 N933 ties. Globally unique literal mode, "
    "forced ordinary from repeated endpoints and immediate returns. Exact GF83 normalized chord equations "
    "and midpoint constraints; collision-certified complete search. Controls first survive with true mode sets "
    "at2 and3 skips, Eyes all0..3 excluded with1017 audited cap3 states; cap4 UNKNOWN at45s/4822 visited. "
    "Any book size, conditional on ties. No arbitrary-family exclusion, recovered Eyes key or plaintext. AuditSHA256="
    +hashlib.sha256(evidence).hexdigest(),
    "experiments/landing_skip_sparse_modes/RESULTS.md",
    "Sparse recovery works on both plants; the target needs at least four distinct tied skip modes."
],HERE,"audit.json")

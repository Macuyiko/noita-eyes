import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
proof = (HERE/"audit.json").read_bytes()
record = json.loads(proof)
assert record["status"]=="PASS"
assert record["result_sha256"]==hashlib.sha256((HERE/"result.json").read_bytes()).hexdigest()
assert [(r["cap"],r["status"],r["new"]) for r in record["checks"]]==[
    (6,"VERIFIED_UNSAT",39),(7,"UNKNOWN_TIME",131)]
register("N947",[
    "N948","Relative-mode collision clauses with certified six-skip landing exclusion","OBSERVED",
    "Full1036 each,93 assumed ties, arbitrary ring and unique book. Collision rows up to scaling require "
    "only relative two-sided skip mode; midpoint bits retained. 1348 initial rank clauses, preserve both "
    "planted2/3 vectors. Cap6 verified UNSAT with39 new certs/3836 clauses; cap7 UNKNOWN40s/131 new certs. "
    "Independent original-row, CNF and DRAT verification. Target needs at least7 tied distinct skips "
    "under the assumptions. No cap7+ exclusion/key/plaintext. AuditSHA256="+hashlib.sha256(proof).hexdigest(),
    "experiments/landing_skip_relative_modes/RESULTS.md",
    "Shared rescaling generalizes the collision clauses and closes the six-skip case."
],HERE,"audit.json")

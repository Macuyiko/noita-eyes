import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
data = (HERE/"audit.json").read_bytes()
audit = json.loads(data)
assert audit["status"]=="PASS"
assert audit["result_sha256"]==hashlib.sha256((HERE/"result.json").read_bytes()).hexdigest()
assert audit["target"][0]["excluded"]==[] and audit["target"][0]["new_units"]==[]
assert audit["target"][1]["excluded"]==[1,4,21,62,79,82]
assert len(audit["target"][1]["new_units"])==7
register("N956",[
    "N957","Anchored affine translation offsets and full-trace H2 mode constraints","OBSERVED",
    "Full1036 each,93 hypothesized ties; normalize17/36 ranks0/1 and target book +/-1. "
    "Enumerate82 nonzero shifts each in H1/H2-only, affine midpoint/rank and tied equality "
    "conditions plus full-trace doubling 2-CNF. H1 all82 survive and no new common units; "
    "H2 +/-1,+/-4,+/-21 excluded by checked implication paths,76 survive,7 new common ordinary units. "
    "Independent affine replay, both plant true vectors pass; no cap change or plaintext. "
    "AuditSHA256="+hashlib.sha256(data).hexdigest(),
    "experiments/landing_skip_anchor_displacements/RESULTS.md",
    "The anchored geometry constrains H2 translation offsets and seven tied modes."
],HERE,"audit.json")

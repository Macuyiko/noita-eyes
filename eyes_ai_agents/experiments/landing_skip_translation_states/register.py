import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


geometry,sat = HERE/"audit.json",HERE/"sat_audit.json"
a,b = json.loads(geometry.read_bytes()),json.loads(sat.read_bytes())
assert a["status"]==b["status"]=="PASS"
assert a["joint_sha256"]==sha(HERE/"joint.json") and b["result_sha256"]==sha(HERE/"sat.json")
assert a["cases"][-1]["excluded"]==[3,5,6,7]
assert b["new_proofs"]==59 and b["new_constraints"]==254
register("N949",[
    "N950","Joint translation obstruction for simultaneous skips in the three aligned windows","OBSERVED",
    "Full1036 each, N933 entry states and93 ties. Eq input and translated state propagate both directions. "
    "Each Eyes window alone has explicit +1 embedding, all3 pairs collision-certified with independent displacements. "
    "Both copies skipping implies translation, hence at most one window may have simultaneous pairs and then all "
    "its modes agree. Both plants no translation and no double skip. Repaired cap7 SAT with254 clauses "
    "UNKNOWN45s,59 new verified certs. Prior cap6 remains; no new count or cipher exclusion/plaintext. "
    "GeometryAuditSHA256="+sha(geometry)+" SATAuditSHA256="+sha(sat),
    "experiments/landing_skip_translation_states/RESULTS.md",
    "The three exact window incompatibilities constrain paired skip patterns independently of codebook size."
],HERE,"sat_audit.json")

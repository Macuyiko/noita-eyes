import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
audit_bytes = (HERE/"audit.json").read_bytes()
audit = json.loads(audit_bytes)
assert audit["status"]=="PASS"
assert audit["result_sha256"]==hashlib.sha256((HERE/"result.json").read_bytes()).hexdigest()
phases = audit["phases"]
assert [p["status"] for p in phases]==["UNKNOWN","UNKNOWN","NOT_RUN_CONTROL_GATE","OPTIMAL","OPTIMAL"]
assert [p["active_positions_agree"] for p in phases[3:]]==[71,75]
assert not any(p["differences_from_plant"] for p in phases[3:])
register("N939",[
    "N940","Exact affine omission-coordinate search and partial-input recovery check for N933","UNRESOLVED",
    "Full1036 each, all93 ties; reversible GF83 row transform, modular pivot ranks, true omission geometry. "
    "Both planted keys pinned and replayed. Unhinted16-worker control0/1 UNKNOWN after20s each in active search, "
    "target gated. Supplying first62 true omissions gives both complete correct correction vectors and "
    "active positions71/71 and75/75, native0.024/0.014s, zero reported branches. Remaining linear degrees9/13. "
    "Exposed diagnostic, no uniqueness/minimal information/key/target exclusion/plaintext. AuditSHA256="
    +hashlib.sha256(audit_bytes).hexdigest(),
    "experiments/suffix_ring_affine_omissions/RESULTS.md",
    "Fast completion on exposed partial corrections leaves their independent inference from ciphertext unresolved."
],HERE,"audit.json")

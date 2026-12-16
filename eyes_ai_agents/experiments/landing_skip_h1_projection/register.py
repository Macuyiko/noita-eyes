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
assert audit["retained"]==90 and audit["omitted"]==51
assert audit["branches"]==[
    {"polarity":-1,"status":"UNKNOWN_TIME","checked":637},
    {"polarity":1,"status":"VERIFIED_UNSAT","checked":1380}]
register("N958",[
    "N959","Translated-H1 mode projection and verified ordinary mode at E4[87] under cap eleven","OBSERVED",
    "Full1036 and93 ties, H1-only translation, omit51 H1-exclusive skip flags via necessary "
    "row-scale/clauses relaxation,90 counted. Exposed split E4[87]=(65,79,77),600/1335. "
    "Skip polarity verified UNSAT binary RUP with1380 checked rank/state certs; ordinary "
    "UNKNOWN100s/637. Independent projected formula and proof audit. No full cap11, key/plaintext. "
    "AuditSHA256="+hashlib.sha256(data).hexdigest(),
    "experiments/landing_skip_h1_projection/RESULTS.md",
    "If H1-only has an eleven-skip fit, E4[87] must use an ordinary jump."
],HERE,"audit.json")

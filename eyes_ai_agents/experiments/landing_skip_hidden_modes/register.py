import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
audit = (HERE/"audit.json").read_bytes()
receipt = json.loads(audit)
assert receipt["status"]=="PASS"
assert receipt["result_sha256"]==hashlib.sha256((HERE/"result.json").read_bytes()).hexdigest()
assert [(r[-1]["cap"],r[-1]["planted_ring"],r[-1]["planted_book"]) for r in receipt["controls"]]==[
    (2,True,True),(3,True,True)]
assert all(len(r)==4 and [v["cap"] for v in r]==[k]*4 and
    all(v["status"]=="VERIFIED_UNSAT" for v in r) for k,r in zip((8,9),receipt["target"],strict=True))
register("N953",[
    "N954","Landing-skip mode inference with complete control recovery and verified nine-skip exclusion","OBSERVED",
    "Full1036 each,93 N933 ties. Exposed two N942 controls recover exact normalized83 rings, books, "
    "all1009 emissions at2/3 skips without supplying modes/ranks/books; ciphertext-derived prior clauses. "
    "All4 Eyes translation cases DRAT-verified UNSAT at8 and9; only H1 branch adds214/505 rank certs. "
    "Any arbitrary ring and globally unique book needs>=10 distinct tied skips conditional on matches. "
    "No diagnostic cuts, cap10+ search, recovered Eyes key or plaintext. AuditSHA256="
    +hashlib.sha256(audit).hexdigest(),
    "experiments/landing_skip_hidden_modes/RESULTS.md",
    "Following full control recovery, the actual mode search excludes two further complete caps."
],HERE,"audit.json")

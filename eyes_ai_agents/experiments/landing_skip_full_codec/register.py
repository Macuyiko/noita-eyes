import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


p,q = HERE/"audit.json",HERE/"decompose_audit.json"
a,b = json.loads(p.read_bytes()),json.loads(q.read_bytes())
assert a["status"]==b["status"]=="PASS"
assert a["result_sha256"]==sha(HERE/"result.json")
assert b["result_sha256"]==sha(HERE/"decompose.json")
assert [r["status"] for r in a["outcomes"]]==["UNKNOWN","UNKNOWN","NOT_RUN_CONTROL_GATE","UNKNOWN","UNKNOWN"]
assert [r["key_matches"] for r in b["cases"]]==[83,83]
register("N952",[
    "N953","Full unknown-book landing-skip recovery gate and exact supplied-mode completion","UNRESOLVED",
    "Full1036/1009 emissions, same93 ties, no skip cap, arbitrary ranks and unknown doubling-independent book. "
    "Both pinned passes; 16-worker45s unhinted and25s tied-mode controls all UNKNOWN after active search, "
    "Eyes gated. Separate finite-field elimination and 2-SAT/backtracking with same supplied modes "
    "recovers both exact normalized rings/books/1009 inputs in0.039/0.002s. Active74/73, free2/0. "
    "No hidden-mode recovery, Eyes fit, exclusion or plaintext. SolverAuditSHA256="+sha(p)+" CompletionAuditSHA256="+sha(q),
    "experiments/landing_skip_full_codec/RESULTS.md",
    "The general solver times out even with modes; an explicit conditional reconstruction recovers both full keys."
],HERE,"decompose_audit.json")

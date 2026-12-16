import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


paths = [HERE/"audit.json",HERE/"extension_audit.json"]
a,b = [json.loads(p.read_bytes()) for p in paths]
assert a["status"]==b["status"]=="PASS"
assert a["result_sha256"]==sha(HERE/"result.json") and b["result_sha256"]==sha(HERE/"extension.json")
assert a["tested"]==[17496,234] and a["new"]==57
assert b["outcome"]=="VERIFIED_UNSAT" and b["checked"]==326
register("N959",[
    "N960","Long paired H3 returns close the eleven-skip landing case","OBSERVED",
    "Full1036 and93 hypothesized ties. H1 translated and E4[87] ordinary, H3 paired returns16..29/22..32: "
    "17496/234 masks audited,660/123 survive,57 new clauses incl2 units. Focused cap11 326 new rank "
    "certs and verified binary RUP. With previous cases all <=11 excluded, requires >=12 distinct "
    "tied skips on arbitrary shared ring/unique book, conditional. No12+ search, key or plaintext. "
    "LocalAuditSHA256="+sha(paths[0])+" ProofAuditSHA256="+sha(paths[1]),
    "experiments/landing_skip_long_returns/RESULTS.md",
    "The two longer H3 returns settle the final cap-eleven case."
],HERE,"extension_audit.json")

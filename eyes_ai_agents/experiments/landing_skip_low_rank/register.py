import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


rank_path,clause_path = HERE/"audit.json",HERE/"clauses_audit.json"
a,b = json.loads(rank_path.read_bytes()),json.loads(clause_path.read_bytes())
assert a["status"]==b["status"]=="PASS"
assert a["result_sha256"]==sha(HERE/"result.json") and b["result_sha256"]==sha(HERE/"clauses.json")
assert b["proof_sha256"]==sha(HERE/"cap5.drat") and b["clauses"]==2964
assert a["cases"][-1]["results"]==["EXCLUDED"]*5+["UNKNOWN"]
register("N946",[
    "N947","Low-dimensional rank updates and DRAT-verified five-skip exclusion","OBSERVED",
    "Full1036 each,93 N933 ties. Base GF83 row reduction once, signed residual rows and lifted original-row "
    "proofs, max11 Eyes coordinates vs70. 288 full/update checks. Both plants preserve true2/3 patterns. "
    "Explicit cap5 UNKNOWN at180s/59183 visited. Independent signed certificate CNF:1403 rank+70 table+1491 "
    "counter,821 vars, Glucose UNSAT0.502s, independently reconstructed clauses and verified DRAT with no new rank checks. "
    "Any unique codebook or ring needs at least6 distinct tied skips under all93 hypotheses; no6+ exclusion/key/plaintext. "
    "RankAuditSHA256="+sha(rank_path)+" ClauseAuditSHA256="+sha(clause_path),
    "experiments/landing_skip_low_rank/RESULTS.md",
    "The reusable original-row clauses close cap five after the explicit branch search stopped."
],HERE,"clauses_audit.json")

import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


log_path = HERE/"audit.json"
combined_path = HERE/"combined_audit.json"
audit = json.loads(combined_path.read_bytes())
logs = json.loads(log_path.read_bytes())
assert audit["status"]==logs["status"]=="PASS"
assert audit["combined_sha256"]==sha(HERE/"combined.json") and logs["result_sha256"]==sha(HERE/"result.json")
assert audit["cases"][-1]["results"]==["EXCLUDED"]*5
assert len(logs["cases"][-1]["excluded_modes"])==5
register("N945",[
    "N946","Chord-log mode constraints and certified lower bound of five tied landing skips","OBSERVED",
    "Full1036 each,2 exposed N942 plants and Eyes,93 N933 ties. Five independent Eyes loops, five nontrivial "
    "mode tables, five forced ordinary triples independently enumerated. All-zero projection survives. "
    "Exact additive rank and midpoint constraints plus tables exclude0..4 distinct skips; cap4 complete "
    "11555 states/11318 rank proofs+237 table rules,47.12s under120s guard with5160 cached proofs. "
    "Controls preserve true2/3 patterns. Arbitrary ring and unique-readout book, conditional ties; "
    "no result at5+ or plaintext. ModeAuditSHA256="+sha(log_path)+" CombinedAuditSHA256="+sha(combined_path),
    "experiments/landing_skip_chord_logs/RESULTS.md",
    "The two algebraic projections combine to close the four-skip case that was previously unresolved."
],HERE,"combined_audit.json")

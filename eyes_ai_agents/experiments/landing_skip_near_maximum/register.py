import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
evidence = (HERE/"audit.json").read_bytes()
audit = json.loads(evidence)
assert audit["status"]=="PASS"
assert audit["result_sha256"]==hashlib.sha256((HERE/"result.json").read_bytes()).hexdigest()
assert (audit["proof_books"],audit["scale_shapes"])==(400,20)
assert all(c["survivors"]==400 for c in audit["cases"])
register("N942",[
    "N943","Forty nonzero landing-skip codes: complete anchor-normalized inventory and rank propagation","OBSERVED",
    "Full1036 each, no plaintext ties. N942 antipodal 17/36 normalize +1/-1; 82 doubling indices split "
    "into two38-paths with19 selections each, 400 normalized choices, 20 shapes modulo scaling. "
    "All400 survive local domains and matching on Eyes and two anchored positives; only17/36 singleton in all. "
    "Full control replay and independently reconstructed inventory, 1200 finite supports. No complete ring "
    "witness, smaller-code result, exclusion or plaintext. AuditSHA256="+hashlib.sha256(evidence).hexdigest(),
    "experiments/landing_skip_near_maximum/RESULTS.md",
    "The complete 41-code scope has 20 algebraic shapes; local rank tests do not distinguish the target or controls."
],HERE,"audit.json")

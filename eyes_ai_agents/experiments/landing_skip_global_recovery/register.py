import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
data = (HERE/"audit.json").read_bytes()
neighborhood = (HERE/"local.json").read_bytes()
audit = json.loads(data)
assert audit["status"]=="PASS"
assert audit["result_sha256"]==hashlib.sha256((HERE/"result.json").read_bytes()).hexdigest()
assert [c["best"] for c in audit["cases"]]==[159,142,0,0]
assert [c["agreement"] for c in audit["cases"]]==[3,2,83,83]
assert [c["improvements"] for c in json.loads(neighborhood)["cases"]]==[0,1]
register("N943",[
    "N944","Fixed-book global landing-skip recovery and 24-moved-label perturbation controls","UNRESOLVED",
    "Both full N943 plants, exact count of invalid emissions, true book and two anchor ranks given. "
    "Random starts16 replicas and16,777,216 proposals each yield159/142 errors and3/2 correct positions. "
    "Exposed starts with24 moved labels recover both exact keys and all original inputs in2/5 rounds. "
    "All8416 saved native endpoints audited. Retrospective3240 swaps per failed key improve0/1. "
    "Full Eyes loaded for template checks only; no actual fit, exclusion or plaintext. AuditSHA256="
    +hashlib.sha256(data).hexdigest()+" LocalSHA256="+hashlib.sha256(neighborhood).hexdigest(),
    "experiments/landing_skip_global_recovery/RESULTS.md",
    "The objective repairs large near-key perturbations but gives no useful position recovery from the hidden-ring starts."
],HERE,"audit.json")

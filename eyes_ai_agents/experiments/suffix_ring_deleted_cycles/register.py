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
assert audit["reverse_sha256"]==hashlib.sha256((HERE/"reverse.json").read_bytes()).hexdigest()
assert audit["cases"][-1]["tied_triples_reachable_from_cycles"]==0
register("N940",[
    "N941","Deleted-label cycle and signed repeated-arc constraints for the N927 ring","OBSERVED",
    "Full1036 each,2 exposed plants plus Eyes, literal then 93 N933 ties. Fixed-deletion cycle counts13/17/8, "
    "Eyes 5 zero jumps and 3 longer cycles, no fixed nonzero jump. Zero target cycle triples in or reachable "
    "from ties even via shared unordered endpoints, versus7/6 reachable controls. Cross-deletion138 target "
    "arc comparisons, no signed self-opposition or midpoint bound. Both generating rings replay all conditions. "
    "108 exhaustive small systems and independent connectivity audit. No full family exclusion or plaintext. AuditSHA256="
    +hashlib.sha256(evidence).hexdigest(),
    "experiments/suffix_ring_deleted_cycles/RESULTS.md",
    "These closed paths stay separate from the tied target inputs. Stronger evidence must connect different arc endpoints."
],HERE,"audit.json")

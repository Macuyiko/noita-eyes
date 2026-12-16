import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


audit_path,probe_path = HERE/"audit.json",HERE/"probe.json"
audit,probe = (json.loads(p.read_bytes()) for p in (audit_path,probe_path))
assert audit["status"]==probe["status"]=="PASS"
assert audit["result_sha256"]==sha(HERE/"result.json")
assert [r["cap"] for r in audit["target"][0]]==[11,11,11]
assert len(audit["target"])==1
assert [r["status"] for r in audit["target"][0]]==["VERIFIED_UNSAT","UNKNOWN_TIME","VERIFIED_UNSAT"]
assert not any("book" in r["certificates"] for r in audit["target"][0])
register("N957",[
    "N958","Eleven-skip branch exclusions and projected codebook conflict refinement","OBSERVED",
    "Full1036,93 proposed ties; both exposed plants recover with hidden modes and full replay. "
    "Cap11 none/H2 independently verified binary RUP, H1 UNKNOWN75s/1335 certs, cap12 not run. "
    "New doubling criterion verified on known H3 proof; no selected book clause in actual refinement. "
    "H3 previously uncapped excluded. Global >=11 unchanged, no key/plaintext. "
    "AuditSHA256="+sha(audit_path)+" ProbeSHA256="+sha(probe_path),
    "experiments/landing_skip_book_conflicts/RESULTS.md",
    "At cap eleven only H1-only remains unresolved, and the targeted book criterion did not contribute cuts."
],HERE,"audit.json")

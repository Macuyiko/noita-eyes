import runpy

from run import HERE,read,sha


audit = read(HERE/"audit.json")
assert audit["status"]=="PASS"
assert all(sha(HERE/path)==digest for path,digest in audit["hashes"].items())
assert audit["distinct_states"]==835 and audit["middle_bounds"]==[2,19]
assert sum(b["codes"] for b in audit["books"])==148
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N970",[
    "N971","Common-root perfect isomorphism excludes arbitrary two-label landing skip","OBSERVED",
    "Full1036/1009 exposes835 previous-label states, all83 olders with2..19 middles, "
    "common root66,5 emits48/49. Unary repeats force uniform cycles on observed reachable "
    "states, prime83 leaves identity/full cycle, distinct ordinary phases forbid full cycle. "
    "Word length<=83, no PT ties. All148 N970 code maps audited length3 reachable "
    "counterexamples; 5900 tiny nonidentity universal failures, composite restricted positive. "
    "Conditional on N604 guarantee and shared two-label entry; N970 fits remain. "
    "No plaintext. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/landing_skip_reachable_isomorphism/RESULTS.md",
    "If requiring guaranteed isomorphism, pursue a different mechanism rather than a larger landing-skip key."
],HERE,"audit.json")

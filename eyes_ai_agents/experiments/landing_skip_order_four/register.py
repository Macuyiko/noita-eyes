import runpy

from run import HERE,read,sha


audit = read(HERE/"audit.json")
assert audit["status"]=="PASS"
assert [case["best"] for case in audit["minimum"]]==[0,2]
assert all(sha(HERE/path)==digest for path,digest in audit["hashes"].items())
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
register("N968",[
    "N969","Order-dividing-four shared skip table and transposition budget","OBSERVED",
    "Full1036/1009. Distinct unordered endpoint pair has one skip mode; return mode shared "
    "by older label. Two new full K17/21 controls replay all93, all states/inverses. "
    "Both all93 {25,45} branches pass partial-map closure; 1278 observed-mode sets audited, "
    "exact projected minima0/2. K37 needs >=18 transposition-bearing inputs and >=7 touched "
    "labels. Pure1/4 ceiling27; necessary mixed ceiling70. No complete Eyes book "
    "or plaintext. AuditSHA256="+sha(HERE/"audit.json"),
    "experiments/landing_skip_order_four/RESULTS.md",
    "Any full order-four completion must obey the shared modes and fixed-label/transposition budget."
],HERE,"audit.json")

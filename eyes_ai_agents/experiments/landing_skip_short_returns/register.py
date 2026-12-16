import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


primary,split = HERE/"audit.json",HERE/"split_audit.json"
a,b = json.loads(primary.read_bytes()),json.loads(split.read_bytes())
assert a["status"]==b["status"]=="PASS"
assert a["result_sha256"]==sha(HERE/"result.json") and b["result_sha256"]==sha(HERE/"split.json")
assert a["checks"]==[1024,0,5600]
assert [r["translated"] for r in b["cases"]]==[-1,0,1,2] and all(r["verified"] for r in b["cases"])
register("N951",[
    "N952","Short paired-return mode tables and four verified seven-skip exclusions","OBSERVED",
    "Full1036 each and93 hypothesized ties. Nine Eyes intervals length3..7, local GF83 collisions, "
    "displacement inequalities and nonzero doubling. H1 length3 nontranslated exactly two alternating "
    "skip masks, paired inputs u/-u; overlapping length7 same masks. Independent5600 target+1024 control "
    "local checks. Four translation cases cap7 all DRAT verified, new rank certs0/1/0/0. Any ring and "
    "globally unique book needs>=8 distinct tied skips, conditional. No8+ exclusion, key or plaintext. "
    "LocalAuditSHA256="+sha(primary)+" SplitAuditSHA256="+sha(split),
    "experiments/landing_skip_short_returns/RESULTS.md",
    "The short-return restrictions settle every translation case of the prior unresolved cap seven."
],HERE,"split_audit.json")

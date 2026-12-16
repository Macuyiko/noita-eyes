import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


p,q = HERE/"audit.json",HERE/"swap_audit.json"
a,b = json.loads(p.read_bytes()),json.loads(q.read_bytes())
assert a["status"]==b["status"]=="PASS"
assert a["result_sha256"]==sha(HERE/"result.json")
assert b["hashes"]["glyph.json"]==sha(HERE/"glyph.json")
assert a["cases"][-1]["sizes"]==[83] and a["cases"][-1]["maximum"]==4
assert b["chart_cases"][-1]=={"minimum":75,"passed":0}
register("N960",[
    "N961","Solvable landing-skip permutation collapse and one-swap glyph exclusion","OBSERVED",
    "Full1036,1009 lag-two edges connect83, literal (75,54) four successors. No ties needed. "
    "Transitive solvable prime-degree group embeds affine; explicit state collisions force translations "
    "for a globally unique book of>=2. Affine small audits and two-orbit control. One swapped translation "
    "has exact max41 and generates S83 with ordinary code. Full 2880 N934 charts force>=75 codes by "
    "four-exception older ranks, all excluded; both new full controls pass only true charts. "
    "Arbitrary ring remains open, no plaintext. AuditSHA256="+sha(p)+" SwapAuditSHA256="+sha(q),
    "experiments/landing_skip_solvable_updates/RESULTS.md",
    "A solvable landing-skip generalization collapses to translations; a viable nonsolvable one-swap variant fails the glyph charts."
],HERE,"swap_audit.json")

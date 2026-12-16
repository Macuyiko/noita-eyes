import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
data = (HERE/"audit.json").read_bytes()
audit = json.loads(data)
assert audit["status"]=="PASS"
assert audit["result_sha256"]==hashlib.sha256((HERE/"result.json").read_bytes()).hexdigest()
assert audit["maximum_sha256"]==hashlib.sha256((HERE/"maximum.json").read_bytes()).hexdigest()
assert audit["forced_antipodal_pair"]==[17,36]
assert audit["cases"][-1]==dict(unit_rejected=2880,min_forced=82,max_score=7)
register("N941",[
    "N942","Reversible landing-skip rule with shared doubling-independent codebook","OBSERVED",
    "Full1036 each with two new in-family positives and Eyes. All2880 N934 glyph orders rejected without ties "
    "by forced u/2u codes, min82 forced, pairwise max7/93. Both controls uniquely recover generating chart "
    "with exact full replay, all42 codes and 13/9 skips. For any ring, 17↔36 with two distinct middles each "
    "forces both u and -u. Maximum 41 nonzero independent doubling codes alternate and cannot include both, "
    "so any target solution uses at most40 nonzero+zero. Both exact claims audited. Smaller arbitrary "
    "codebook/ring unresolved; no plaintext. AuditSHA256="+hashlib.sha256(data).hexdigest(),
    "experiments/suffix_ring_landing_skip/RESULTS.md",
    "Opposite-endpoint evidence rejects the maximal codebook independently of the glyph-order exclusion."
],HERE,"audit.json")

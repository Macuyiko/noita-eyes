import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
audit_data = (HERE/"audit.json").read_bytes()
audit = json.loads(audit_data)
assert audit["status"]=="PASS" and audit["regenerated"]==32768
assert audit["result_sha256"]==hashlib.sha256((HERE/"result.json").read_bytes()).hexdigest()
assert [x["ge7"] for x in audit["cases"]]==[37,39,87,216]
register("N948",[
    "N949","Matched skip-count sensitivity across four landing-skip input generators","OBSERVED",
    "Full1036 shape/openings, exact5 zero events,93 ties/166 tied cells, N943 book inventory with ±1, "
    "fresh rings normalized17/36. Four8192 trial profiles, 41/37 uniform,37 rank-weighted,37 repeat-biased. "
    "Means2.016/2.027/2.047/2.043; >=7 counts37/39/87/216. All32768 regenerated and64576 inverse steps audited. "
    "No match to exact observed anchor triples or full isomorph structure; generator-specific frequencies only. "
    "No cipher p-value/exclusion/plaintext. AuditSHA256="+hashlib.sha256(audit_data).hexdigest(),
    "experiments/landing_skip_count_controls/RESULTS.md",
    "The bound is uncommon in all four generators and more attainable with repeated inputs."
],HERE,"audit.json")

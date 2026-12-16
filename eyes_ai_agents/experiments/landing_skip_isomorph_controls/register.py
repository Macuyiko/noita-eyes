import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
data = (HERE/"audit.json").read_bytes()
audit = json.loads(data)
assert audit["status"]=="PASS" and audit["regenerated"]==32768
assert audit["result_sha256"]==hashlib.sha256((HERE/"result.json").read_bytes()).hexdigest()
assert audit["drift_sha256"]==hashlib.sha256((HERE/"drift.json").read_bytes()).hexdigest()
assert all(c["all_three"]==0 for c in audit["counts"])
assert [(r["translation"],r["minimum"]) for r in audit["drift"][-4:]]==[(-1,6),(0,2),(1,6),(2,4)]
register("N950",[
    "N951","Fixed-placement landing-skip isomorph controls and exact cross-parity drift intervals","OBSERVED",
    "Full1036 each, regenerate32768 N949 trials; zero triple full isomorph, single539/520/472. "
    "Exposed selected windows, no cipher p-value. Six matched cross-parity repeat pairs Eyes H1/H3. "
    "Nontranslation forces asymmetric skip on each parity within every interval; H1 offsets8/11 force "
    "E2[49]/[84] and E2[50]/[85]. None/H1/H2/H3 translation cases minima6/2/6/4 in Boolean relaxation, "
    "disjoint supports and witnesses audited. No stronger global skip bound, cap7 rerun, key or plaintext. "
    "AuditSHA256="+hashlib.sha256(data).hexdigest(),
    "experiments/landing_skip_isomorph_controls/RESULTS.md",
    "Cross-parity repeats force specific asymmetric skips, independent of book size."
],HERE,"audit.json")

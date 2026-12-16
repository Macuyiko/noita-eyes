import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]
data = (HERE/"audit.json").read_bytes()
audit = json.loads(data)
assert audit["status"]=="PASS" and audit["proof"]=="VERIFIED_UNSAT" and audit["lower_bound"]==11
assert audit["windows_sha256"]==hashlib.sha256((HERE/"windows.json").read_bytes()).hexdigest()
register("N955",[
    "N956","Verified binary transcode of H1 cap-ten proof raises tied landing-skip bound to eleven","OBSERVED",
    "Same N955 audited7733-clause formula and proof, no solver rerun. 2,327,786 ordered proof records/"
    "52,002,610 literals byte-format conversion independently decoded. Pinned Windows reader hit first0x1A; "
    "two rb opens and getc portability flag, valid/truncated preflight. Deletion-aware RUP-only run verified "
    "115.9s,973089 core lemmas,0 RAT. Together N955 other three cases, any unique book/shared ring needs>=11 "
    "tied distinct skips under93 hypotheses. No11+ search/key/plaintext. AuditSHA256="+hashlib.sha256(data).hexdigest(),
    "experiments/landing_skip_binary_proof/RESULTS.md",
    "The archived H1 proof now certifies the remaining cap-ten case."
],HERE,"audit.json")

import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent/"suffix_ring_tempering/register.py"))["register"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


paths = [HERE/p for p in ("audit.json","chords_audit.json","h1_audit.json")]
a,b,c = [json.loads(p.read_bytes()) for p in paths]
assert a["status"]==b["status"]==c["status"]=="PASS"
assert [t["status"] for t in a["target"][0]]==["VERIFIED_UNSAT","UNKNOWN_TIME","VERIFIED_UNSAT","VERIFIED_UNSAT"]
assert b["cases"][-1][-1]["contradiction"]==[[175,-175],[-175,422,-422,175]]
assert b["H1_new"]==[[-135],[-134],[-43]]
assert c["analysis"]["status"]=="UNSAT_CANDIDATE"
assert b"s TIMEOUT" in (HERE/"h1_plain.log").read_bytes()
register("N954",[
    "N955","Full-trace translated chord contradiction and branch-conditioned landing rank proofs","OBSERVED",
    "Full1036 each and93 hypothesized ties, two exact hidden-mode planted recoveries. Separate translated "
    "full-trace chord projection excludes H3 at any skip cap: 17->79 -4d ordinary,43->3 -2d ordinary "
    "(skip collides71/22). Independent implication audit. Cap10 none/H2/H3 DRAT verified. H1 initial "
    "UNKNOWN65s/982 certs; three new ordinary units then raw UNSAT60.692s/248 certs, formula checked, "
    "45s original and180s plain proof verifier timeouts, uncertified. No new global cap or plaintext. "
    "AuditSHA256="+"/".join(sha(p) for p in paths)+" PlainLogSHA256="+sha(HERE/"h1_plain.log"),
    "experiments/landing_skip_conditioned_rank/RESULTS.md",
    "The unrestricted H3 translation branch is impossible; H1 cap ten still lacks a verified proof."
],HERE,"chords_audit.json")

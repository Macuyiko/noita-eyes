import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
audit_bytes = (HERE / "audit.json").read_bytes()
quotient_bytes = (HERE / "quotient.json").read_bytes()
audit = json.loads(audit_bytes)
quotient = json.loads(quotient_bytes)["cases"]
assert audit["status"] == "PASS"
assert [r["status"] for r in audit["phases"]] == ["UNKNOWN", "UNKNOWN", "NOT_RUN_CONTROL_GATE"]
assert [r["physical_same_rhs"] for r in quotient[:2]] == [1,1]
assert quotient[2]["active_placements_upper_bound_with_known_rhs"] == 15
assert audit["result_sha256"] == hashlib.sha256((HERE / "result.json").read_bytes()).hexdigest()
register("N938", [
    "N939", "Exact arc-orientation propagation and conditional rank recovery for N933", "UNRESOLVED",
    "Full1036 each, same 93 ties, 16-worker exact CP-SAT with verified modular, wrap, sparse collision and "
    "forbidden cyclic order channels. Both known keys physically replay and pinned SAT. Both unpinned controls "
    "UNKNOWN after 25s and active search, target gated. Independently with true omission differences, one "
    "active generating placement each. Target70 active rank68, homogeneous groups68+2, at most15 placements "
    "per known consistent difference vector after rotation, 13! inactive completions per valid placement. "
    "No full key, exclusion or plaintext. AuditSHA256=" + hashlib.sha256(audit_bytes).hexdigest() +
    " QuotientSHA256=" + hashlib.sha256(quotient_bytes).hexdigest(),
    "experiments/suffix_ring_arc_channels/RESULTS.md",
    "A candidate omission vector now permits fast conditional recovery, while additional constraints are needed to distinguish the inactive-label placements."
], HERE, "audit.json")

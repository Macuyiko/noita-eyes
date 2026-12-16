import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
result = HERE / "result.json"
evidence = (HERE / "audit.json").read_bytes()
audit = json.loads(evidence)
assert audit["status"] == "PASS"
assert audit["result_sha256"] == hashlib.sha256(result.read_bytes()).hexdigest()
observed = "/".join(row["status"] for row in audit["cases"])
register("N936", [
    "N937", "Painless on N933 joint inside-window ring ties with planted recovery gate", "UNRESOLVED",
    "N931 exact deleted-rank CNF, N933 30/31/32 ties, rank0 rotation only. "
    "Both exposed 1036-cell planted controls checked against exact CNFs with known ranks before unpinned runs. "
    "N825 Painless binary,16 Kissat/HordeSat workers,60s per eligible case. Results " + observed +
    ". Full actual corpus loaded, no new proof or plaintext. AuditSHA256=" + hashlib.sha256(evidence).hexdigest(),
    "experiments/suffix_ring_painless/RESULTS.md",
    "Use the planted recovery gate to interpret this configuration. UNKNOWN cannot establish an exclusion."
], HERE, "audit.json")

import json
import runpy

from run import HERE, sha


audit = HERE / "audit.json"
receipt = json.loads(audit.read_bytes())
assert receipt["status"] == "PASS"
assert receipt["result_sha256"] == sha(HERE / "result.json")
assert [case["workers"] for case in receipt["hard_cases"]] == [1, 16]
register = runpy.run_path(str(HERE.parent / "suffix_ring_tempering/register.py"))["register"]
register("N961", [
    "N962", "Paired Painless worker comparison on archived H1 ten-skip CNF", "OBSERVED",
    "Same existing verified UNSAT 7733-clause CNF, exposed full1036, 1 vs 16 N825 "
    "Kissat workers local HordeSat fixed 60s native. Both clause-checked SAT smoke and "
    "N954 planted cap2 UNSAT controls pass. Hard both UNSAT 12.566s/5.205s elapsed; "
    "all 16 workers positive conflicts and decisions. Single pair, no new proof, "
    "cipher exclusion or key-recovery claim. AuditSHA256=" + sha(audit),
    "experiments/painless_worker_comparison/RESULTS.md",
    "Use parallel Painless for suitable fixed CNFs after a relevant recovery gate."
], HERE, "audit.json")

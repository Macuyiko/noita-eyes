# Independent audit scheduling, no search change

The completed calibration audit called check.audit_candidate on all8plants
using checker SHA256c074a02db065c28b46862ce51b23ed001ce6b718be13e6594e45d41ce2efba0e.
audit_live.py attaches exact source/result/model/code/artifact bindings to those
completed checks and runs the identical checker on each newly completed target/
control case. It saves independent_audit.json per case. It never runs a fit.

At campaign completion it rehashes every reused binding, then calls the original
checker main with only audit_candidate replaced by the validated receipt loader.
The original main still checks mode admission, control comparisons, experiment
bindings, and three deliberately damaged summaries. audit_reuse_receipt.json
binds the final audit and all reused per-case audits. This avoids reexecuting
already-passed full profile audits, and permits auditing while GPU fits continue.
It is not an independent cryptographic signature or proof of all rejected moves.
No producer, model, key selection, fitting budget or evaluation rule changed.

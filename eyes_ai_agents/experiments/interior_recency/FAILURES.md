# Preserved pre-fit environment introspection error

A one-line `python -c` library introspection command exited1after PowerShell
quoting stripped the intended string around `serial`, producing
`NameError: name 'serial' is not defined`. It had printed OR-Tools9.15.6755 and
the CpModelProto helper type. No model solve, fit, source acquisition, result
or key existed. The supported text-format proto hash API was then inspected
in the already cached N24 implementation, avoiding serialization assumptions.
No fitting protocol, seed, budget, model or gate was changed.

A later read-only `uv run --no-project python -X utf8 -B .../summarize.py`
attempt failed to acquire uv's cache lock with AccessDenied while the original
full-size batch was live. The original live batch was polled, not restarted.
The same read-only summary succeeded after the required escalated retry.
No original worker, input, native budget, outcome or source file changed.

Audit-scope correction: the original checker reports two artifact negatives,
but its corpus-deletion check only asserted that the length differs; it did
not invoke a rejecting validation function. Its broken-slot check did invoke
the physical validator. `guard_inputs.py` now separately exercises actual
missing-cell and suffix-contamination rejection. The original audit stays
byte-preserved; the supplemental checks do not repair a failed recovery gate.

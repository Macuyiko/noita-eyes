# Pre-solver source-fixture repair, separately declared

Original PLAN.md coverage precondition failed: source0 omits24, source1 covers
all83. No native model was constructed/solved. Preserve run.py/inputs.json as
the original stage; its planned native cases remain UNRUN, not recovered.
This is an invalid coverage fixture, not a cipher or solver failure.

Reopen the same feasibility question with a guaranteed-coverage fixture on the
EXACT frozen keys in inputs.json. Do not choose new seeds, keys or draw samples
until coverage. At each position, if some as-yet-unseen output is available,
emit it using the lowest input code; otherwise take the first move of a shortest
state path to an available unseen output. Once all83labels are covered, use
the original frozen iid inputs at their original coordinates. Across panels
reset0; the global coverage set persists. At most the coverage prefix changes.
Guarantee is construction, not output-rejection sampling/key selection. Verify
it independently. Save covered_inputs.json with original keys/codes/hashes.

The cipher family and exact1036target/control inputs are unchanged. This source
is not iid or hardness-matched; its artificial coverage prefix is explicit.
The source keys remain withheld from inference. Budget source0/source1 then
gated actual/control120s each/16workers/seed786/no hints/restarts. If recovery
fails, no target/control fitting and no longer unchanged runs. All original
limits and key-audit/prediction boundaries in PLAN.md remain. Report both
stages honestly; successful repaired-fixture recovery does not retroactively
turn the original coverage failure into a success.

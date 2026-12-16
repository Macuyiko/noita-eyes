# Position guards add little propagation on the five reference steps

Adding 2,989 variables and 32,086 clauses to the N902 control formula
forced eight extra negative head literals across two of 88 paired probes.
Six came with 16 correct starting slots revealed and two with 64. Neither
arm forced more starting deck bits than the other. Both flagged the same
20 damaged probes. This falls short of the declared threshold for a
substantial recovery run.

The guards track positions where a panel might differ from its reference.
A destination is guaranteed equal when both updates copy it from the same
previous slot and that slot was guaranteed equal. At a guaranteed equal
slot, the two selectors for the shared ciphertext card agree. We retained
the five reference steps that N902 already proves legal, with 36
panel-step comparisons. The earlier first-hit clauses remain present in
both arms. Longer virtual paths might behave differently.

The comparison used Glucose 4 unit propagation on the exposed 899000
source. Its eight random reveal orders used seed 917000 and nested slot
counts of 0, 8, 16, 32, 48, and 64, with a paired two-value swap at each
nonempty level. Recorded arm times including load were 3.153 and 3.687
seconds. Repeated and nested probes share information, so these are counts
of paired observations rather than independent samples. Both 180-second
budgets were sufficient. Neither arm searched for a complete key.

The checker independently replayed the 36 pairs of deck steps, compared
position flags, evaluated the planted assignment against all 3,479,242
clauses, and exhaustively checked the guard implication on 72,000 small
paired-deck updates. Forced literals on correct reveals agreed with the
planted assignment. Formula, source, code, key, input and probe hashes
are recorded in result.json. All 1,036 target cells were loaded and hashed
without fitting. The corpus was previously exposed and coordinates are
zero-based and header-inclusive, with half-open intervals.

Run with `uv.exe run --no-project --with python-sat==1.9.dev22 python -B`
and the experiment's run.py path, then execute check.py. The saved output
is a propagation comparison on one known-key source. Cipher recovery and
the behavior of longer reference paths remain open.

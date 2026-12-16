# N209: whole-assignment cycle oracle fails recovery

**All four fresh original/global views fail the recovery gate**, even with the
TRUE initial top and TRUE reserve cycle lengths supplied. This excludes no
mechanism and authorizes no actual Eyes fit. The puzzle remains unsolved.

The unchanged N188 model is common83reset / first raw IV swap / no IV rotation /
non-top body emit-swap then arbitrary82reserve permutation / support<=30.
Supplying the initial top and cycle lengths is extra mechanical key information,
not a Noita observation. Unknown q assigns all82 tokens bijectively to the
canonical reserve's cycle slots; unknown S is the30-position active mask.
There is no anchor forcing a token into an unestablished cycle.

The method alternates an exact full82x82 minimum-cost token assignment at fixed
S with an exact best30-position mask at fixed q. Each view receives8random-mask
restarts x50iterations, including after any zero error, with fixed seeds and no
suffix-based selection. It uses all679 prefix body occurrences, retaining
multiplicity. This differs from N208's unique-event/single-image-swap descent;
the comparison is not a controlled causal speed/quality measurement.

| View | Prefix errors / 679 | Required prefix support | Frozen suffix admission / 348 |
|---|---:|---:|---:|
| source0 | 75 | 58 | 239 |
| global0 | 75 | 58 | 239 |
| control0 | 159 | 79 | 132 |
| source1 | 133 | 72 | 166 |
| global1 | 133 | 72 | 166 |
| control1 | 157 | 79 | 131 |

The selected masks all have30positions; "required support" counts every position
needed by the selected ordering to explain its observed prefix. It exceeds30,
so none of these selected states is a valid cap30 prefix witness. The supplied
generator keys have zero prefix errors and348/348suffix admission. After key
selection, inferred G agrees with the supplied G on23/82edges in source0 and
7/82in source1. This descriptive agreement is not a uniqueness/meaning test;
cycle coordinate gauges can change q without changing G.

Source0's true cycle lengths are [1,1,4,5,15,56], source1's [1,1,2,5,20,53].
Related globals use transported token order, giving identical indexed fitting
inputs and identical optimization states. They are invariance cases, not
independent successes/failures. The controls preserve IV and perpanelprefix/
suffixtoken counts by shuffling those token splits and inverting ownership;
they do not preserve all raw motifs or all-head statistics. No Noita significance
or language claim follows from their worse scores.

All six views finish all400assignments,2,400total, in1.527435fit seconds
(.234..289seconds per view), without reaching the120second restart-entry safety
condition. No retry, extra seeds, changed mask budget, suffix-refit or recovery
gate relaxation. The gate required FINISHED, zero prefix errors and ALL348
suffix cells admitted by the frozen selected q/S in every source/global view.
It fails. Native assignment speed does not solve the joint q/S inference problem.

Independent verification uses occurrence-count tensors and modular cycle offsets
instead of the producer's repeated-power matrix product. Every recorded cost
matrix, assignment, histogram, mask tie, error, descent step, seed, selection,
global transport and suffix is checked. Integer Bellman-Ford dual potentials
certify optimality of all2,400chosen fixed-mask assignments; exact subproblem
solutions do not prove that alternating minimization finds a joint optimum.
The checker imports no producer, fitter or SciPy. It verifies pinned SciPy's
assignment binary hash without importing that library.

Fresh physical keys independently replay2,054original body cells. Selected
orderings decode/replay6,162full source/control body cells with recorded
off-mask violations; this is NOT valid cap30 replay.32tiny assignment matrices
are exhausted,48cost/histogram fixtures are checked literally, and160iterations
in16tiny traces receive the same independent dual/mask/selection audit.
Four damaged assignment/mask/error/suffix receipts are rejected.

**Preflight ordering limitation:** before full fits, the producer checked32
matrix oracles,48literal cost/histogram fixtures, generated the16tiny traces,
and asserted their descent. Their complete per-iteration optimality/mask/
selection audit first ran AFTER the full fits, falling short of the frozen
preflight ordering. The post-fit audit passes, but is not relabelled preflight.
The failed source outcome is preserved, no fits were repeated, and no actual
fit/gate exception is admitted. Producer and checker both terminate exit0.

Only the lengths/hash are read from sole actual corpus data/corpus.json:
SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All1036cells remain intact. Synthetic fitting uses679body prefix cells+9IV;
348suffix cells are outside the fitter and key selection. Body t=fullpos-1;
coordinates zero-based/header-inclusive/half-open. Actual data previously
exposed. Input/key/table/cost/state/job/code/dependency hashes are bound in the
JSON artifacts; NumPy2.5.4 / SciPy1.18.1 exact binaries are pinned. No native
SAT calls, actual token score, target/control rank, plaintext or language fit.

Commands:

```text
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -X utf8 -B experiments/iv_cycle_assignment/run.py
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -X utf8 -B experiments/iv_cycle_assignment/check.py
uv run --no-project python -X utf8 -B verify.py
```

Audit status PASS_ORACLE_CYCLE_ASSIGNMENT_AUDIT. All previous failures and
exclusion scopes remain unchanged. A joint ordering/support method is the next
unresolved inference question; the supplied cycle partition would still need
to be inferred or independently justified before any actual use.

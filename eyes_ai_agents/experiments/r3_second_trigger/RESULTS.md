# The Eyes require a second early trigger in the common-reset R3 model

At widths 27 and 37, a common-reset R3 cipher with structurally forbidden
doubles must trigger in at least two distinct columns by raw position 11.
This holds for an arbitrary starting deck and any fixed trigger permutation
whose head-zero card lands outside the read window. It uses no language,
word boundaries or plaintext equality assumptions.

| Read window width | Feasible first events from N1157 | First events that can reach a legal second event | Feasible two-event prefixes | Latest second-event position |
|---:|---:|---:|---:|---:|
| 27 | 443 | 360 | 8,510 | 11 |
| 37 | 171 | 139 | 4,058 | 11 |

Counts include the normal stride. A second-event descriptor can contain one
trigger label in each of the two cohorts, so it counts a column even when
several panels trigger there. A prefix with only one event can also reach
raw 11, but always fails by raw 12. In both widths, raw 7 labels 46 and 74
can no longer be the first trigger. At width 27, raw 7 label 29 is ruled out
as well. All 42 normal strides retain some prefixes.

After the first event, panels that triggered share one new frame. The other
panels continue from the common initial frame. Until the next trigger column,
the label-to-slot constraints in both frames follow exact rotations. Two
valid frame assignments define an actual trigger permutation connecting
them, with the emitted first trigger label constrained to land outside the
read window. This makes the two-event projection exact through the emission
of the second trigger. Outputs thereafter add new constraints on the very
same permutation and were outside this test. The retained cases are prefixes.

An independent matching implementation reconstructed all 614 first branches
and all 12,568 second-event descriptors. Exhaustion of 69,120 miniature
physical deck/trigger keys reproduced the exact feasible sets, and the two
full-size synthetic controls retained their true first and second events.
The [audit receipt](audit.json) pins the complete run record. Run `run.py`
and `audit.py` with `uv run --no-project python -B` from this directory.

All 1,036 previously exposed ciphertext cells were loaded. Raw position zero
is external by model premise, and raw positions are zero-based and include
it. See the [frozen plan](PLAN.md). No key or plaintext is recovered.

# N2146. Exactly two input differences across the West insertion

Zero-based raw E5[33:99) against W4[34:67) followed by W4[68:101).
The extra W4[67] is read but unscored. Difference means unequal input
indices in an aligned column. All data exposed, alignment hypothesized.
Common arbitrary circle of 83, previous output hidden on every read,
any 82 visible indices, deterministic input turns in {0,1,-1,16,-16}.
The lower bound allows arbitrary entry states. N2144 covers zero changes.

## One change, unlimited separation

For each of 66 possible changed columns, one 33-cell stretch is intact.
N2144 proves this intact stretch locks by offset 2 (first half) or 3
(second half). That proof allowed free entries and masked E5[81].
The other stretch is split in two at the mismatch. Both pieces can remain
separated for their entire length. No seven-cell restriction.

clip_unbound.c enumerates the initial phase D up to reflection (0..41),
the insertion turn, and the difference between two turns at the mismatch.
At every matched column, right rank minus left rank is the current phase
plus a skip error. Enumerate each possible initial nonzero length per run
and branch on signs. A weighted union-find tracks relative ranks mod 83,
rejecting inconsistent cycles or overlapping labels within a component.
Different components are free to overlap. A sign reversal pins the step
between successive East labels to the old sign. Two equal consecutive
nonzero signs force the earlier turn to be h+1 (N2141), so the East
rank plus one for positive sign, or plus zero for negative sign, equals
the next East origin. For any two such known origins within twelve cells
in a run, the difference must be a sum of the intervening turns. Longer
distances are left unrestricted. These are all necessary conditions.

The exhaustive run reached 124383053 sign search nodes. No location hit
the 30 million node or 2000 candidate guard. The complete result equals
the earlier 23 projected N2145 candidates, each rejected by the same
14/20 rank collision, checked again by the driver. The independent
seven-cell comparison also agrees. Six physical plants with known phase
triples recover the planted signs through 8,13,16,24,28,32 separated
reads. No independent proof logs for the N2144 solver dependency.

## Two changes attained with a common reset

The projection first tried exact translations within each equal-input
run. A CP-SAT fit of the two panel prefixes used build(1,67,'W4',21)
in clip_double.py. The stored circle starts both at rank 0 at raw 1.
Raw 0 is initially hidden. Every input turns by +1 except index 0,
which turns by -16. W4 raw 21 alone triggers in the two prefixes through
the last aligned cell. The insertion turns by +1. The aligned inputs
differ only at E5/W4 raw 36/37 and 59/60. These locations are fitted,
not inferred as unique.

The identical circle and rule also achieve two with no hidden card, using
all 83 slots. This is sharp even for arbitrary deterministic input turns
on an ordinary wheel since N2145's translation proof excludes at most one
change regardless of the jump sizes. The ordinary variant does not enforce
no doubles. The witnesses use 48 and 49 different indices respectively
in the passages including W4[67], 82 and 83 over the complete bodies.
Replay of all panels is a consistency check with freely decoded inputs.
No global alphabet bound, distant ties, or natural-language claim.

Reproduce from the repository root in PowerShell.

    uv.exe run --no-project --with ziglang python -m ziglang cc -O3 -march=native experiments/clip_unbound.c -o "$env:TEMP\clip_unbound.exe"
    uv.exe run --no-project --with numpy python -B experiments/clip_unbound.py
    uv.exe run --no-project --with numpy python -B experiments/clip_double.py

See clip_unbound.json and clip_double.json for hashes and diagnostics,
and clip_pair.key.json for the witness.

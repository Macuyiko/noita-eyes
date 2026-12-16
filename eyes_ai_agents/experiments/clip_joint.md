# N2142. The two stutters jointly need seven input differences

Same scope as N2141 (clip_stutter.md). One shared arbitrary circle, common
origin at raw 1, raw 0 hidden, S[h] in {0,+/-1,+/-16} mod 83 for h in
0..81. Equal inputs mean the same index. E1/W1 [1,50), E4/E5 [1,43),
raw zero based header inclusive. All exposed. No alphabet cap or other ties.

Suppose six input differences suffice. By N2141 they must consist of

* E1/W1 one by 25, one in [32,47)
* E4/E5 one by 21, one in [27,30), one in [34,39), one in [40,43).

Write D for right minus left origin, e for right minus left physical read
offset. At equal inputs e is 0 or +/-1. Equal inputs preserve D and e=0
locks through further equal inputs. A common output needs D+e=0.

Useful fact even immediately after an input difference. If both just emitted
X, the current origins differ by +1, and equal inputs now give e=+1,
the two outputs are X-1 and X+1 in circle positions. Indeed for the right
read alone to skip the hidden X, the right hidden offset must be smaller
than the left one. They differ by one without wrapping, so the input index
is the smaller offset. Reflect for -1. The reverse transition (different
outputs with e=+1 to a common output with e=-1) likewise puts the common
output between the preceding two, by the same straddling argument.

## The shared neighbor bottleneck

E1/W1 at 28 give 63 and 52, then at 29 both give 81. Both cells use equal
inputs across copies. D=0 makes 63 and 52 neighbors. D=+/-1 requires a
sign flip (zero would lock), placing 81 between them. So 63 needs a
neighbor from {52,81}.

In E4/E5 positions 30..33 use equal inputs. At 31 both give 63, then
58 and 79 at 32. D cannot be zero as the two states would be identical.
Reflect the entire circle if needed to take D=+1. This is a symmetry
(rank negation, origin o maps to -o-82, h maps to 81-h, turns negated).
At 32, e=+1 would surround 63 with 58 and 79, using both slots. Thus
e=0, forcing rank(79)=rank(58)+1, and locking until the next input change.
The common 54 at 35 breaks that lock, so the change must be at 34 or 35.

From 36 through 39 inputs agree. The new D is +/-1 because at 35 both
give 54, at 36 they differ and at 38 they match. At 36 e cannot be zero
or the match at 38 would be impossible. Hence 79 and 5 surround 54.
D=-1 would put 54 immediately before 79, a place already occupied by 58.
So D=+1 again, all the way to the last change at 40, 41 or 42.

## Exhaust the residual local problem

clip_joint.py uses only raw 29 as hidden and [30,43) as reads. Fix the
first left origin to zero by translation. The right origin is one ahead,
remaining so after every turn before the final change. Allow either 34 or
35 to differ, and split on the final change. All remaining inputs agree.
Ranks of observed labels are arbitrary distinct residues. Each physical read
subtracts one from its offset iff the hidden offset is smaller. Turns are
chosen from the five values, with identical indices requiring identical turns
across all reads. No other rank or endpoint constraints. All three cases
are CP-SAT infeasible. Six blind planted controls pass. No proof logs.
The N2141 shared key replays with seven differences, proving attainability.

Run uv.exe run --no-project --with ortools python -B experiments/clip_joint.py
for controls, exclusions and upper bound. See clip_joint.json for hashes.
Exploratory solver caps and restricted phase trials do not enter the proof.
This is a conditional minimum, with no claim the real inputs minimize edits.

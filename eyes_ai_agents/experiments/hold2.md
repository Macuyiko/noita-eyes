# N2247. Two rotation increments with one spare

## Model and scope

Common reset at raw 1 on all nine panels, zero-based header-inclusive
[1,end), 1027 cells. Same swap as N2246, 37 arbitrary input positions
on an 82-slot ring and two distinct shifts. Each enabled input is
assigned one fixed shift. Exactly the 60 repeat-supported equality
occurrences from branch_phase.weak(D) are imposed. These are hypotheses.
All data exposed. No language test, withheld predictions or exact
target solve. The exact model is evaluated on synthetic controls only.

## Exact representation and gate

Translate indices to make the common first input 0, with starting
phase 0. After the first output the hidden card is known, and slot
zero holds the original hidden card. Name each physical slot by its
occupant then. From raw 2 forward the token trace can be computed
from ciphertext alone by handing each emitted token to the old spare.
X maps these 82 names bijectively to positions. With cumulative phase
r, input y and token c, enforce X[c] = r+y modulo 82. The next phase
adds the shift indexed by the shared class bit for y. Common ciphertext
prefixes share variables by unique decoding. The unknown initial
spare is recovered as the name placed at zero. The 37 enabled positions
need not all be used. Recovered keys are physically replayed.

Two random 37-input plants with (2,3) and (17,18) use the observed
lengths, shared prefix tree and 60 ties. Six CP-SAT workers per run,
presolve off. All pinned runs replay. Blind and correct-pair-plus-spare
runs all UNKNOWN at 35s each after branching. At 25s per diagnostic
with the correct pair and spare, class choices on W1 and E2 alone
gave two UNKNOWNs. Revealing those choices on W1,E2,E4,W4 or on all
panels recovered the real deck and every input in both plants. Remaining
ciphertext was included during fitting. This is assisted recovery.
No exact-target claims. The plants do not recreate every CT repetition.
In particular the biggest component connecting token names under
the ties has 41 and 35 names on plants but 20 on target. This may
make recovery easier on plants.

## Independent necessary test

Normalize the 3321 distinct unordered pairs by multiplying both shifts,
all positions and all inputs by the same unit modulo 82. The arbitrary
read alphabet permits this. There are 85 orbits. Let shifts be a and
a+d. For each tied endpoint t introduce a count n of second-class
choices before t. Its input is X[c] - a*(t-1) - d*n modulo 82.
Between consecutive endpoints separated by g the count increment
is the earlier class bit plus any integer from 0 to g-1. Equalities
require equal residues and equal class bits. Anchor the first named
position to zero by translation in this relaxation. Only tied tokens
are placed, injectively. No common 37-head restriction or consistency
of incidental input collisions here. This cannot prove a key exists.

Early pilot with explicit residue variables timed out on the first
plant. After eliminating these variables eight generated checks
admitted their own normalized shifts. Target budgets 1, 7, 50 seconds
for outstanding cases, three workers per case. Counts were 4 pass,
1 impossible and 80 unknown, then 75 more pass and finally 5 more
pass. A separate prefix-enhanced pilot (hold2_fast) failed the first
plant timeout and supplied no exclusions. The only rejection (0,41)
also follows without any ties. Two possible phases give 37 inputs
access to at most 74 active slots, but all 82 are visited. Even with
unlimited alphabet the ties at E2[39], E2[74], W1[34] require three
distinct tokens (16,70,26) within a two-slot orbit.

## Reproduction

Use uv run --no-project --with ortools python -B from the root.
Run experiments/hold2.py with each seed 22471 and 22472 followed by
pinned blind pair. Run hold2_diag.py with each seed followed by
schedule four two. Run hold2_project.py, hold2_retry.py, hold2_final.py
and hold2_audit.py under experiments in sequence. Parallel timeouts
may differ. hold2_audit.json records exact hashes, including generated
keys (deck bytes, shifts, then class codes with 2 for disabled).

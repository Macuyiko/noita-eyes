# N2149. Single-trigger affine wheel and the West insertion

Zero-based raw E5[21:99) and W4[21:101), same arbitrary deck at raw 21.
Equal inputs assumed for E5[33:99) and W4[34:67)+[68:101) only. No
60-tie requirement. The common entry follows from common raw 1 reset
and identical observed raw [1:21), or may be assumed directly. No claim
of reaching it through those earlier cells. All passages previously seen.
E5[99] is a retrospective extension outside this fit.

## Model and test

A deck maps input indices to circle ranks by an invertible affine map
G over integers modulo 83. Output the card at G(h), then replace G by
G composed on the right with L_h. One exceptional index selects a fixed
affine shuffle and every other index selects a second fixed affine shuffle.
No card hidden. No assumption that the insertion is the exceptional index.

For used input set U, count the distinct second inputs in U that could
produce a ciphertext double. These are U intersect {inverse(L_h)(h) for
h in U}. The count is monotone as more heads are added. It measures
possible doubles, not observed repeats or a probability. A zero count
guarantees no doubles for every input sequence from U.

Use all 28 N2148 West-only slope pairs. The 37-label component's ranks
are checked algebraically with 5 at 0 and 6 at 1. No other card positions
from the fitted layouts are imported. Write R,T for the West relative to
East rank maps before and after the insertion. Rename input positions by
the deck just before W4[67], making that deck identity. This conjugation
preserves the model and double count. The insertion input is the rank of
21. Its shuffle C equals T composed with inverse(R). For every choice of
the other shuffle F and trigger index this fixes the entire rule. From
raw 21 to entry there are 13 versus 12 updates. Thus slope(R) must be
slope(F) times (slope(C)/slope(F))**d for some d in [-12,13].
This leaves 57851 combinations of layout and F before 83 trigger choices.

Search inverse decks backward from W4[66] to [34]. Obtain the inverse
East entry by composing that inverse West deck with R. Reverse both
approaches to raw 21 and require identical states. Walk W4[68:101)
forward. A trigger forces a card rank and propagates through the two
West maps. Unknown ordinary reads can be deferred. The compiled first
pass stops at the first possible schedule per parameter combination.
There are no caps reached at bounds 4 or 5. At 4 no combination survives.
At 5 the 11 survivors are rerun exhaustively with clip_all.c. Deferred
reads reject nine, and one fails to pack the free components. Remaining
tree components use all 83 possible roots with exact disjointness and
the input test. The 32 known-key controls exercise trigger and ordinary
insertions with pinned ranks and the actual other shuffle.

## Replay and falsification

At bound 5 the minimum passage input count is exactly 37. The stored
witness starts G(x)=10x+54, ordinary L(x)=63x+48 and trigger index 75
selects L(x)=16x+52. The six possible doubling pairs end in five distinct
indices. Each of the 724 placements at 37 inputs was replayed physically.
These are normalized placements on the used labels, ignoring permutations
of unused cards. All require a new input 74 for the actual E5[99]=72.
Even without limiting the alphabet, adding that cell to the remaining
schedule breaks the bound 5 before assigning free components. Consequently
any solution including the extra cell needs at least six possible second
inputs for doubles. No existence claim at six. Freer classes, different
alignments, or simply avoiding problematic input pairs remain viable.

## Reproduction

Run in PowerShell from the repository root.

    uv.exe run --no-project --with ziglang python -m ziglang cc -O3 -march=native experiments/clip_insert.c -o "$env:TEMP\clip_insert.exe"
    uv.exe run --no-project --with ziglang python -m ziglang cc -O3 -march=native experiments/clip_all.c -o "$env:TEMP\clip_all.exe"
    uv.exe run --no-project python -B experiments/clip_soft.py
    uv.exe run --no-project python -B experiments/clip_finish.py

Hashes, results and witness in clip_soft.json, clip_finish.json and
clip_finish.key.json. No independent proof logs.

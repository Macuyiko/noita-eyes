# Can all local returns identify an update before plaintext recovery?

Separate classification question (not a new plaintext fit). The relative
pattern of any plaintext passage is independent of its entry deck. N1049
compared a few lag totals; use a cross-book predictive distribution over
the whole chronological return sequence. At a cell encode 0 for no equal
label in the last 24, else the nearest distance 1..24. Predict it from the
last two such codes, using recursively smoothed tables (zero-order add 1;
each conditional table adds 32 pseudo-observations from its suffix).
Train solely on continuously encrypted Holmes, ignoring its first 26 cells.
Use body positions 26 onward per panel, the first 24 returns/history being
context, not observations to score. Compare first seven panels; W4/E5
are reserve with no re-ranking of training winners. Ties by catalog order.

Fixed rules: ordinary strides 27,31,37,41 crossed with Mongean,
reciprocal-after-rotation, tail-reversal-after-rotation (reverse 41..82),
or anchored faro-after-rotation (0 fixed, interleave 1..41 with 42..82).
All have head 0 as trigger, heads 1..26 a-z. An additional background
profile at each stride pools eight seeded random trigger permutations with
0 outside the image of the 27 readable positions. Random-seed default
order fixed by the driver. No numeric eye rank, key, offset, or word ties
are fitted. Positive generator uses fresh Grimm positions, nine passages
of the exact target lengths with exact opening-tree prefix splices (copy
two chars across both groups and reproduce 5/9/20/24 copies); no word-list
conditioning. Long-lag context can cross a splice. Include the two wholly
natural exact-tree fixtures as separate checks, not in the success gate.

Test twelve seed sets per rule and 48 new random-map negatives at the same
strides, each given the identical search. For every row record rank of the
true rule, winning stride and rule, marginal-only ablation, runner-up gap,
background comparison and frozen-winner reserve rank. Strong acceptance:
winner beats the second listed rule and best background by >=3 natural-log
score units each on training and beats best background on reserve. No
significance claim from overlapping observations. Before scoring Eyes:
require top-one correct on >=75% overall and >=6/12 in every rule, and at
most 2/48 strong false accepts on random maps. If that passes, score Eyes
and all 32 N770 copy-preserving Euler controls on the same frozen split;
report only a retrospective candidate, gated also by the above margins.
If it fails, keep target sealed, report whether stride was learnable even
if trigger identity was not. One exact grid run; 120 s native cap, no
post-hoc catalog reductions. Check numeric implementation with literal
deck replays and independent scoring of candidate probabilities.

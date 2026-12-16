# N2259. Joint survival under edits and a local update comparison

All coordinates raw zero-based header-inclusive. Common reset raw 1.
All panels previously exposed, no held-out prediction. Five N2258 windows,
154 comparisons over 207 cells, 60 weak plaintext equalities. These are
hypotheses. Differences count unequal comparisons, not independent edits.

## Exact result for the rotating single spare

N2258 gives >=11. Enumerate covers of its 42 stored weak-policy clauses,
plus one required difference in each H3 offset interval [19,22), [23,26)
from N2248. Indeed, the paired slot displacement is identical at columns
68 and 86 (E4 coordinates) via 69, and also 95 via 70. It differs at 90.
Steps 86,90,94 are tied. Thus both gaps must change displacement. This
holds for any fixed rotation per input. The recursive minimum cover audit
finds 18560 size-11 covers. Only 56 respect transitivity on shared cells,
and 32 pass the complete N2258 one- and two-run checks. CP-SAT separately
enumerated all 56 using a single enumeration worker, reaching OPTIMAL.

Now impose one position variable per physical slot and one unrestricted
translation per unbroken equal-input run. Every run edge x to y requires
X[y]-X[x]=translation mod 82. Gaussian reduction modulo 2 and 41 forces
distinct slots to coincide in every one of the 32 cases. The independent
audit instead uses a spanning forest and cycle equations and verifies a
specific forced collision in each case. Thus >=12 unequal comparisons,
without claiming 12 is attainable. No cap, no particular rotation table.
Unrestricted here refers to translation parameters, not the held input
equalities. This argument does not apply to a noncommuting inner wheel.

## Synthetic sensitivity, not a likelihood or a search-adjusted p-value

Compile hold2_surv_sim.c and hold2_surv_alt.c with Zig cc -O3 -UNDEBUG
and run from root after generating the mask files. The Python drivers
hold2_surv, hold2_surv_masks, hold2_surv_rank, hold2_surv_sim use ortools;
hold2_surv_audit independently checks the exact result. Input, source,
mask, output and deterministic seed-bearing code hashes in audit JSON.
No fitted input keys. After a first comparison at 11,15,20 an exploratory
12 arm was added once the 11 exclusion was known.

For each count, sample 4096 masks uniformly with replacement over feasible
comparison masks under transitivity and weak ties, using suffix counts on
76 connected components. Use a minimum-label partition for each local
mask. Separately test the 32 near-miss masks at 11 (arm 0). Shared raw
histories respect the opening branch positions. Fill four synthetic
prefixes through the last tested comparison. Use 37 randomly placed
heads, balanced classes, uniform draws or minimum of four uniform draws
for skew. The largest partition keeps the original letter; the others
get distinct replacements. Mode 0 preserves class, mode 1 allows changes.
Common initial deck is identity by relabeling. Both mechanisms receive
the same random draws. No natural language, no conditioning on actual
repeat locations beyond protecting the 60 input ties. No contribution
from other panels. All unedited templates reproduce all five isomorphs.
Mode 0 cannot account for the original West drift on the rotating model.

Each log row gives skew, arm (0 special, 1/2/3/4 = 11/15/20/12), mode,
draws to obtain 100000 accepted opening histories, all five survive,
survive with >=60 repeated aligned columns, clean reaches >=60, survive
given a clean >=60 (count), survive with every repeated column also tied,
last criterion plus >=60. Repeated means the CT pair occurs more than
once within that alignment. A joint survivor requires exact bijections
in every window. These are fixed synthetic locations, without rescanning
for the original alignments. The >=60 proxy is weaker than reproducing
the specific repeat pattern. Surviving synthetic examples need not
realize the actual token graph.

At 12 unrestricted replacements (mode 1, class changes allowed) the
uniform/skew joint counts were 2/1 for independent rotations, 108/119
for the local alternative. With >=60 support these become 0/0 and 1/3;
with the additional repeated-column equality requirement both give 0/0.
This is pressure on random edits, not a full exclusion or model ranking.

## Locality

Express the active deck in current read coordinates. On one substitution
the two selected indices each exchange with the spare. Different global
advances leave at most one aligned card, the former spare. The new spares
also differ. The alternate inner rule swaps positions 0 and d for class
one only (d cycles through 1..41 across trials), then advances both by
one. The hidden-card exchange is still done first. Only the two selected
indices, the spare and the fixed swap endpoints can disagree. A common
suffix applies identical permutations of positions on both sides, so
these total disagreement bounds persist. At least 77 of 82 possible
active positions agree in the local variant. This is a count, not a
plaintext probability. The states need not merge. No real key for the
alternative has been demonstrated.

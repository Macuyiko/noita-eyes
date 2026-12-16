# The frozen E2 chart replays all nine complete panels with independent entry decks

all_panels.json contains one 41-move chart on 83 cards, nine starting
permutations and all 1,036 input codes. The chart and the E2 word/deck
are exactly the N1000 witness. Every full panel starts at raw 0. The
standalone audit checks the chart is connected, issues forward and
reverse reads at every observed symbol, and recovers all nine starting
permutations. The E2 raw[41:71) and [76:106) inputs match at all 30
cells. In this witness the E4/E5 H2 inputs match at 1 of 31 and the
E4/W4 H3 inputs at 2 of 32. Coordinates are zero-based, header-inclusive,
half-open. All corpus cells were previously exposed.

For each new panel, the search uses a packing of disjoint slot sets from
the frozen chart. Assign all occurrences of each ciphertext label to
one set, retaining chronological order within it. Each local word can
be replayed independently. Combining their input streams and injective
card maps yields a physical replay of the original panel in order. This
is a search restriction on each fitted word. The chart itself remains
connected. A two-move maximum per component can cover at most 61 slots;
an enumerated candidate-set cover passes a blind planted panel and E1.
Larger fixed packings and local reassignment of labels found the other
panels. W3 required a larger search budget, including six-move groups.
Native partition runs used parallel seeded processes. OR-Tools progress
logs accompany the smaller cover and physical packing stages.

A separate equal-budget comparison tested 8 target panels plus four
matched versions of each (E2 stays fixed). Each version preserves its
length, complete label histogram and exact counts of equal-label pairs
at lags 1 to 4. Longer return structure and cross-panel correspondence
are free to change. The same 8 search streams, 20,000 proposals each,
ran on every paired instance. The number of complete fits was 7/8
for target, and 6, 6, 7, 7 of 8 for the matched sets. All returned
fits checked in both directions. This measures ease of fitting under
this algorithm, independently per panel. It is not a language test or
a likelihood estimate. The separately extended W3 budget is excluded
from the equal-budget comparison.

An additional reference-word search recovered 44 full E4 replays and
tried to freeze their corresponding word intervals for H2/H3 on the
two partner panels, retaining the reference's slot grouping. A same-
panel positive control recovered its pinned inputs. No complete
partner fit was obtained in three 30,000-proposal trials per anchor
and partner. The finite search leaves the joint policy unresolved.

No common initial deck, predictive reset rule, historical key or
plaintext meaning has been found. audit.json pins canonical input,
full witness and reconstruction code; receipt.json includes the matched
and pinned-word follow-ups.

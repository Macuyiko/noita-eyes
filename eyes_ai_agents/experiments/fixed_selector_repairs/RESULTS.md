# How many passage equalities can fixed selectors retain?

Use the first eight passage hypotheses from N1091 and the
fixed-selector model of N1096. The 83 observed eyes are
the complete output alphabet. Each eye identifies exactly
one selector and the reversible mechanism guarantees no
adjacent doubles. At least two eyes must identify every
selector, or at least three for an odd state count.

We test partitions with 37 selectors and at least two
eyes per selector, and with 26 selectors and at least
three eyes per selector. A proposed equality is retained
when both eye labels are in the same group. These tests
do not require a particular number of states, an output
chart, a language or a fully realizable state machine.

The raw records are 236 or 228 aligned pairs for the full
and first-cell-trimmed policies. A raw pair repeated across
windows or positions counts with multiplicity. Thirteen
pairs compare a label with itself in either policy and
must be retained. The counts are constraint-edit distances,
with no independence or statistical-significance claim.
The sole target is the full 1,036-cell corpus. The alignments
and corpus were previously exposed.

## Certified edit bounds

| Selector count and minimum group size | Entry policy | At least this many equality breaks | Verified partition with this many breaks |
|---|---|---:|---:|
| 37 and 2 | Full | 135 / 236 | 142 / 236 |
| 37 and 2 | Trimmed | 130 / 228 | 138 / 228 |
| 26 and 3 | Full | 53 / 236 | 128 / 236 |
| 26 and 3 | Trimmed | 50 / 228 | 125 / 228 |

The intervals bound the optimum. They do not identify
which particular plaintext assumptions are false.

For the main 37-selector certificate, charge each label a
nonnegative price and charge each group for its excess
size above two. The total price plus nine excess charges
upper-bounds retained nontrivial pairs if the price of
each possible group bounds its internal weight. Optimize
prices by adding violating groups to a linear program.
The final certificate uses rounded integer prices.

For each raw edge type a,b, force a and b into a group.
Represent any candidate group by a cut. Every supplied
flow proves the cut cost is at least the total raw edge
weight plus two excess charges. This proves the needed
price inequality for every set containing that edge.
Sets with no edge have zero weight. The audit validates
capacities, flow conservation and threshold on every
one of the 351 forcing networks, with no dependence on
the LP or flow solver's verdict. For the 26-selector
bounds, the audit uses a weaker assignment-dual bound
on base triangles plus the heaviest possible residual
incident edges for the five excess labels.

## Which whole passages can be retained?

Exhaustively test all 256 subsets of the eight windows for
each policy and selector count. Join ciphertext labels
wherever a retained alignment ties them. Pack the resulting
components using the same minimum palette sizes. When a
palette needs two eyes, keep the nonsingleton groups separate
and pair singletons. For a three-eye palette, keep groups
of size at least three separate, pair groups of size two
with singletons first, and bundle any remaining singletons
in threes or remaining pairs in twos. Any leftover groups
can be joined to a palette.

At 37 selectors, **no two full alignments can be kept whole**.
After trimming, the maximum is two. The only two-window
choices are the E1/W1 stutter together with either the W1
self-repeat or the early W4/E5 flank. At 26 selectors with
minimum size three, at most two whole alignments can be kept
in either entry policy. These are exact partition statements.

## Search and checks

The initial search used sixteen CP-SAT workers and twelve
seconds per case. A planted equality graph with 37 groups
retained all 122 weighted ties. Target runs entered search
and returned feasible partitions with objective gaps.
The follow-up improves their assignments with swaps and
moves, using eight deterministic starts of 25,000 proposals
per case. It uses up to 16 price-separation rounds under
the fixed rule above. The audit recomputes raw constraints,
scores each saved partition and verifies the bounds.

All coordinates are zero-based, header-inclusive and
half-open. Code, input, proof and output hashes are recorded.
There is no hidden target split, ciphertext replay with a
physical cipher key, or plaintext recovery.

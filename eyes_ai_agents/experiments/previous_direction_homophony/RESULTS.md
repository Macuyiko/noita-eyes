# Two homophone tables driven by the previous eye

The Eyes can use at most **18 meanings** under all three alignment
hypotheses if every meaning is available after every preceding eye
and the encoder can always avoid doubles. Dropping the requirement
to avoid doubles raises the exact limit to **24** if every meaning
must still be available in both states. This gives a conditional
obstruction to a 27-meaning reading even if the absence of doubles
is incidental.

## State, ties and capacity

The previous raw eye chooses one of two tables. The selector reads
one of its three base-5 digits and tests membership in a fixed subset
of the five directions. Each table assigns one meaning to each of the
83 current eyes. Exchanging the two table names normalizes the subset
to exclude zero, leaving 15 nonempty subsets per axis and 45 settings.
Both first-symbol interpretations give the same predecessor at every
tied position, since none of these ties uses raw positions 0 or 1.

Use the 85 early ties, the 33 W4/E5 left-flank ties and the 60 late
triangle ties fixed in N1135. In each setting, a graph on 166 entries
joins state/eye pairs that must share a meaning. Every connected
component is assigned whole. At a given table, a meaning can always
avoid repeating its predecessor if it has either two distinct
available eyes or one eye that would have selected the other table
had it been the preceding symbol. The latter can never be the
preceding eye while the current table is active.

Represent a component by its contribution to each table. Zero
means absent, one means one eye that could be forbidden by repeating
it, and two means sufficient for no doubles. Contributions add and
are capped at two. A minimal bundle that reaches two on both sides
uses at most four components. Enumerating the 18 minimal bundle
profiles gives an exact integer packing of whole components. Any
leftovers can be assigned to an existing meaning. The experiment
replays an attaining chart for each corpus and checks every possible
preceding eye explicitly.

| Hypothesized equalities | Universal no doubles | Universal availability alone | No universal requirement |
|---|---:|---:|---:|
| Early only | 38 | 51 | 111 |
| Early and left flank | 29 | 38 | 94 |
| Early and late triangle | 23 | 31 | 97 |
| All 178 ties | **18** | **24** | **89** |

For availability alone, count all components already appearing in
both tables and add the smaller count of components exclusive to
either table. With neither universal requirement, every component
can have a distinct meaning. All capacities include table entries
unseen in the corpus. The attaining 18-meaning Eyes chart uses all
18 meanings. Its selector tests for digits 1, 3 or 4 in the last
coordinate of the preceding raw eye.

Removing one tie can increase any of these capacities by at most
one. Equivalently, adding one tie can merge at most two existing
meanings and preserve availability for the merged meaning. For
27 meanings, at least nine ties must fail with universal no doubles,
or at least three when only availability is required. These are
lower bounds on individual tie removal, with no identification of
which ties to remove.

## Recovery and transfer

At the true selector, both fresh physical controls admit all 27
meanings under the full alignment policy, with 25 and 24 appearing
in the particular excerpts. The best capacity setting ties the
generating selector in the first plant and identifies it uniquely
in the second using all the hypotheses. The early-only maximum
does not recover the second plant's selector. An attaining chart
is a compatibility witness and can differ from the planted chart.

The Eyes' unique early-maximizing partition implies 1 of 29
distinct left-flank equalities and 3 of 57 distinct late
equalities without fitting either flank. Both matched shuffles
imply more at their early-maximizing partitions, although their
joint capacities are lower, at 13 and 15. The measurements are
descriptive on already examined windows. The controls preserve
within-panel pair counts and selected copied paths. They do
not make these alignment hypotheses true.

The independent audit rebuilt the components and all bundle
profiles, checked the integer packings, and retained rational
upper certificates for all 900 capacities. It also verified every
full witness, both generating codebooks and the held-out closure
counts. The sole target is the full `data/corpus.json`. Raw
coordinates are zero-based, header-inclusive and half-open.
Hashes bind the sources, inputs, keys and results.

This leaves previous-eye states that use more than one direction,
longer histories, or message-specific tables outside the model.
The result also allows 27 or more meanings if a meaning can be
unavailable in one of the states.

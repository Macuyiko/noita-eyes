# Minimum exceptions for a 27-meaning two-table fit

With the 178 hypothesized plaintext ties imposed, **three exceptional
predecessor eyes are necessary and sufficient** to make 27 meanings
available in both tables within the tested neighborhood. This is the
decoder that selects a table from one direction of the preceding eye.
If the encoder must also avoid doubles for every possible input, even
three exceptions allow at most **21** meanings.

## Exact enumeration

Flip the table choice for zero, one, two or three distinct raw labels
relative to each of the 45 N1137 selectors. The flips act on predecessor
labels, not on a few chosen occurrences in the message. The tie
coordinates and shared chart rules are unchanged. None of the tied
positions uses a predecessor at raw 0, so the capacity is identical
in the two first-symbol treatments.

| Exact number of exceptions | Descriptions | Eyes, available in both tables | Eyes, universal no doubles | Matched shuffle, same two bounds |
|---:|---:|---:|---:|---:|
| 0 | 45 | 24 | 18 | 19 / 13 |
| 1 | 3,735 | 25 | 19 | 21 / 15 |
| 2 | 153,135 | 26 | 20 | 23 / 17 |
| 3 | 4,134,645 | **27** | **21** | 25 / 19 |

For each description, compute the tied state/eye components. To make
each meaning available in both tables, keep each component already
in both tables and pair the remaining one-table components. The
smaller exclusive pool bounds the number of pairs. To guarantee
no doubles, apply the eight profiles and 18 minimal bundle patterns
from N1137. Two rational upper certificates bound every possible
packing. Their global maxima on every tested radius are attained
by stored integer packings, so no search timeout is involved in
these bounds.

At radius three, **23 distinct selectors** reach 27 meanings up
to exchanging the table names. One picks table 1 when the preceding
eye's third digit is 2 or 3, with its choices reversed for raw labels
21, 40 and 54. Its chart replays the complete Eyes with all 27
meanings occurring, even when the first eye is external. For this
particular chart, there are 25 possible predecessor labels after
which some input would require a double. The observed stream never
makes such a request. The independently verified 21-meaning chart
can avoid doubles after every predecessor.

The preserved-path shuffle and the first N1137 physical plant
receive the same exhaustive enumeration. The plant has a
27-meaning generating chart within the radius-zero set. Its
maximum under matching constraints is 47 with universal no doubles
at radius zero and 48 at every larger radius. The plant is a
compatibility control. It does not identify the size of a generating
alphabet or recover its chart.

The independent audit rebuilt 12,874,680 component inventories with
a separate enumeration, verified 91 integer packing queries and
verified 24 full charts in both header treatments. All keys, inputs,
and census arrays are hash-pinned. The target is the full previously
inspected `data/corpus.json`. Coordinates are zero-based,
header-inclusive and half-open.

The 27-meaning witness was selected using all of the alignment
hypotheses. It establishes compatibility, with no plaintext or
independent prediction. This neighborhood says nothing about
selectors with four or more exceptions, arbitrary context, or
whether any of the proposed ties are true.

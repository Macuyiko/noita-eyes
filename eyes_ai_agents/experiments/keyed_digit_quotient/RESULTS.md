# Arbitrary symbol charts for a dropped-eye coordinate

Earlier tests N73 and N304 used the literal numerical chart. Here
a key may permute the 83 symbols before one eye direction is dropped.
The resulting bucket sizes are fixed by the domain 0..82. For the
leading eye there are eight buckets of four and seventeen of three.
Dropping the middle eye gives fifteen of five, three of two and
two singletons. Dropping the last eye gives sixteen of five and
one of three.

For the layer to preserve a registered symbol map f, two symbols
in its domain must belong to the same bucket if and only if their
images do. This assumes an invertible action on quotient labels
for each passage. The eight maps are two same-panel repeats,
the H3 and H5 maps, the E1/W1 stutter, the E4/E5 late map, and
the two W4/E5 flanks. All coordinates are listed in result.json.
Test both the complete maps and a separate policy trimming their
first cells. The windows overlap and are previously exposed.
Their interpretation as actions on a cipher layer is a hypothesis.

## Pair constraints and unrestricted search

Every simultaneous map transports an equality flag on an
unordered symbol pair to the flag on its image pair. Pairs
connected through such transports must all have the same flag.
Assert each flag in turn, close the induced equivalence relation
and reject it when a block capacity is exceeded. Also reject if
too many forced groups larger than half the maximum capacity
would require different blocks. The closed constraints forbid
1,502 pairs under the full maps and 1,355 under the trimmed
maps for each of the three dropped coordinates.

The exact SAT model also enforces transitivity and all prescribed
bucket sizes. The six unrestricted target searches reached the
60,000-conflict cap. None returned a verified partition or
contradiction. Three generated positive charts with the same
source domains and block sizes are accepted when the partition
is supplied. That verifies the encoding on known keys and does
not validate blind recovery.

## Necessary distance from the literal digit buckets

If the literal chart violates a map constraint, any compatible
recoding must change the bucket assignment of at least one of
the two source or two image symbols. If a forbidden pair starts
in the same bucket, at least one endpoint must move. Collect
these clauses, then pack disjoint groups of up to four existing
buckets with at most 16 labels per group. Within each chosen set,
solve the minimum hitting problem for all enclosed clauses.
Sum these independently unavoidable changes.

| Eye dropped | Full maps | First cell trimmed |
|---|---:|---:|
| Leading | at least 29 | at least 29 |
| Middle | at least 33 | at least 31 |
| Last | at least 33 | at least 32 |

These bounds count distinct symbols whose remaining digit
pair has to change, rather than aligned ciphertext cells. They
also hold if bucket names are optimized, because the constraints
depend on equality of bucket assignments. They are lower bounds,
not the exact minimum number of changes or a reconstructed chart.
The combined global hitting-set attempt was stopped while
verifying a large solver proof and contributes no result.

The independent audit reconstructs pair orbits by graph traversal,
checks each rejected orbit with separate equivalence closure,
and independently enumerates the subsets in every disjoint
repair certificate. It also checks the three supplied positive
partitions. The sole target is the canonical 1,036-symbol
corpus, with zero-based header-inclusive half-open coordinates.
There is no held-out prediction, language score, or claim about
the undefined community percentage. An unrestricted keyed
partition and the historical cipher remain open.

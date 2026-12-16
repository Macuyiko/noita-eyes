# Bucket-size obstruction for complete symbol permutations

Extend the N1083 question by requiring each selected partial map
to come from a full permutation of the 83-symbol alphabet that
preserves the keyed partition. A different full permutation is
allowed for each map. Their extension is a hypothesis about
the cipher, independent of whether the observed windows have
isomorphic repetition patterns. The key may assign symbols to
digit buckets arbitrarily, with the canonical bucket sizes fixed.

Any full permutation that acts on a partition sends each entire
bucket to one bucket of the same size. Consequently every
connected component of the union of observed map edges has
one bucket-size type. The capacity for a type is the given size
times its number of buckets. This condition follows from full
permutation extension, and is stronger than N1083's condition
that two sampled symbols share a bucket exactly when their
sampled images do.

| Dropped eye | Number of symbols available by bucket size | Full-map result |
|---|---|---|
| Leading | 32 in size 4, 51 in size 3 | Excluded by three maps |
| Middle | 75 in size 5, 6 in size 2, 2 in size 1 | Excluded by four maps |
| Last | 80 in size 5, 3 in size 3 | Unique size-3 bucket must be {1, 2, 35} |

For example, the E2 self-repeat, H3, and H5 maps connect 60
labels to each other, exceeding the largest capacity of 51 for
the leading drop. Adding the W4/E5 pre-insertion flank to the
E2 self-repeat, H3, and W1 self-repeat connects 77 labels,
exceeding 75 for the middle drop. These examples work when
the first aligned cell of every map is removed as well.
No smaller map subset suffices for the respective occupancy
exclusions. The full union has components of sizes 80, 2 and 1.
The smaller components are {1,2} and {35}, forcing all three
labels into the unique size-3 bucket in the last-drop case.
This is a necessary assignment only.

The search tested every nonempty subset of the eight previously
exposed maps, for both full and first-cell-trimmed policies
and each digit-drop inventory. After including all eight maps,
removing any single distinct unordered map edge still excludes
the leading and middle drops. The occupancy check retains
all three generated size-preserving controls. A separate audit
uses graph traversal and a forward capacity DP to verify all
subset and single-edge outcomes.

The weaker leading-drop question, with only sampled bucket
relations required, received a whole-bucket SAT screen. The
known generated chart passed; the two target runs were stopped
without a solver verdict. There are 145,438 full-map and
191,398 trimmed candidate buckets after the initial pair cuts.
The local signature filter removes none of them. These counts
give no verdict on assembling a complete compatible chart.

All inputs come from the canonical 1,036-symbol corpus and the
N1083 receipts identifying the eight aligned windows. Coordinates
are zero-based, header-inclusive and half-open. The fixed
size-type result uses the full 83-symbol alphabet. Extensions
through unseen extra symbols or unequal buckets in another
alphabet are outside it. There is no plaintext, held-out
prediction or historical chart claim.

# Complete 37-input landing-skip books for the Eyes

There are now **four complete, independently verified
37-input books** for the Eyes under the order-dividing-four
landing-skip model. Two use ordinary landings everywhere.
Two skip only at E2[101] and E4[59]. Every book replays
all 1,009 emissions of the nine panels and satisfies all 93
proposed equal-input ties. Each uses all 37 inputs in the
trace. The four books and their decoded input streams are
archived in [witnesses.json](witnesses.json).

For an input with permutation (f), and last two labels
(a,b) in order, the emitted label is (f(a)) unless
(f(a)=b), in which case it is (f(b)). Each permutation
has only fixed points, two-cycles and four-cycles. Each
panel starts from its supplied raw prefix, with the state
at raw indices 1 and 2. The first modeled emission is raw
index 3. Every recovered codebook was tested across all
251,822 input-state combinations for unique readout and
inverse recovery.

## Why these books do not identify plaintext

With the same ciphertext, ties, alphabet size and skip
pattern, the independently verified books disagree on
whether two positions encode the same input.

| Frozen mode | Positions | First book | Second book |
| --- | --- | --- | --- |
| All ordinary | E1[63], W1[89] | Different | Equal |
| Two skips | E1[11], E1[33] | Different | Equal |

Renaming the 37 input symbols cannot remove either
disagreement. This proves ambiguity of the decoded stream
under the tested model even with the observed mode fixed.
The codebooks were constructed from the exposed corpus
and have no independent connection to the original
encoding, a key phrase or any language.

## Construction and verification

Complete each two-edge path into a four-cycle, then complete
every remaining observed edge into a cycle. Directed edge
ownership and first-versus-opposite landing exclusions
hold across the whole collection. The two Eyes branches
start with one and three two-edge paths respectively;
their individual fourth-label domains range from 50 to
65. Greedy packing closes 343 and 337 cycles respectively.

The overlap graph colors into 37 inputs in both cases.
After reserving extra fixed points by matching, 1,660
and 1,684 map entries remained. Bounded disjoint-cycle
cover filled each input on the first seed. Recoloring one
group and filling it again produced the distinct decoded
streams. Both complete positive controls also passed
through the same 37-input construction and alternate-book
test. Their generating keys had 17 and 21 inputs;
the recovered 37-input books establish alternative fits.

The audit independently reconstructed and replayed every
full book, checked all inverses and fixed observed modes,
and verified the ambiguity coordinates from the raw trace.
Exact book, decoded stream and artifact hashes are recorded.
All 1,036 raw cells were previously exposed. Coordinates
are zero-based, header-inclusive and half-open. The result
establishes compatibility, with historical plaintext open.

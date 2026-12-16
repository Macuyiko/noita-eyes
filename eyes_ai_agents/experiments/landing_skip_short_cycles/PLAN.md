# Short-cycle landing-skip codebooks

Keep the same state rule and global unique decoding. First
derive the implications of restricting each code permutation
to cycles of length at most three. A nonreturn skip then
closes a three-cycle. Two distinct middles for one ordered
pair force an ordinary edge. Reciprocal forced edges must
share a two-cycle. Test and archive literal witnesses with
no proposed input equalities. Use exhaustive small state
enumeration to check the implications.

Next build a simple three-part book at 83 labels. Start with
three rows of 28 labels. For each input choose shifts
(u,v,-u-v) modulo 28 from row to next row, with u, v, u+v
distinct across inputs. Remove one fixed label of the first
row, replacing each affected three-cycle by its remaining
two-cycle. Select the lexicographically first 17 or 26
shift pairs from the fixed sequence (u,u) for 0 through 13
and (u,u+1) for 14 through 26, before Eyes
testing. Generate full-size controls with seeds 967017 and
967026 using the actual lengths and raw[0:3] initialization.
Honor the 93 proposed ties in these controls and replay all
states and inputs. Also use an unspliced 81-label positive
of three-cycles only to check the local implication.

Each nonreturn step of the three-part construction uses
different parts at its old and new labels. Search the graph
of all observed nonreturn older/output pairs for a four-clique.
Four labels pairwise linked exclude any such codebook,
regardless of any input ties. Check the same graph condition
and known partition on both controls. Do not claim an
exclusion for other short-cycle constructions. Use bounded
finite enumeration only. All actual corpus data were exposed
and there is no held-out prediction. Coordinates are zero-based,
header-inclusive and half-open. Record exact input and key hashes.

For all short-cycle books, also collect the assignments forced
by repeated ordered endpoint pairs. Merge literal duplicate
trigrams, codes forced by a repeated chord, and the two codes
forced to form any reciprocal two-cycle. Test the resulting
single-code components with and without the 93 input ties.
Enumerate ordinary and skip modes, require partial injectivity
and no cycle or path over three vertices, and close forced
three-cycles. Validate this local partial-map oracle against
full permutation enumeration on small alphabets. An empty
component excludes the model at that policy. Passing leaves
global codebook compatibility open.

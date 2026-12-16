# Sorted pair-rank charts with five auxiliary holes do not fit

All3146 charts in the registered numerical family fail the four corrected
word hypotheses. This rules out lexicographic/colexicographic packing of
the78 sorted nonauxiliary eye values into thirteen-card pairs, regardless
of which invariant five-eye auxiliary class is chosen. The broader keyed
pair representation and the common-pivot update rule are not excluded.

This is conditional on the selected isomorphs representing the same input
words. No plaintext, initial state or output chart has been recovered.
Unlike N635's small-group result, this test permits arbitrary initial
vertex permutations and arbitrary13-point relative actions. It does not
require a small vertex group or a common initial vertex order.

## Encoding family and complete auxiliary enumeration

Choose five of83 eye labels for an independently preserved auxiliary
class. Sort the remaining78 labels, assigning them to unordered pairs
of identities0..12 in either lexicographic or colexicographic order. Any
vertex renaming preserves the map-extension test, so initial vertex-key
permutations are included. Reversing numerical eye order gives the other
pair ordering up to vertex reversal; the independent audit checks this.

The raw maps use offsets1..length-1 within
E2[39:71]~E2[74:106], E4[57:90]~E5[58:91],
E4[68:102]~W4[71:105], E1[33:50]~W1[33:50]. No extra
overlapping map or Caboose is added. An invariant auxiliary class must
be a union of connected components of these observed partial maps.

The graph has one68-label component, one two-label component and13
singletons. Therefore the possible five-eye auxiliary sets are exactly
C(13,5)+C(13,3)=1573. Both pair orderings give3146 charts. Auxiliary
symbols need not be individually fixed: all permutations within the
chosen five-eye class are generously allowed. No five labels are selected
as established punctuation or markers.

## Exact matching test and rejection certificates

For a fixed chart, an observed pair edge{u,v}->{a,b} requires each of
u,v to map into{a,b}. Intersect those requirements at every vertex.
A bijective13-vertex assignment from these domains is both necessary
and sufficient: distinct endpoint images lying in a prescribed two-set
must be exactly that target pair. Thus matching proves extendibility,
and a Hall deficit proves failure without any hidden-state/key search.

Every target chart has an empty image domain for at least one vertex,
already on the first E2 self-map. All3146 rejection witnesses are saved
and independently checked. The full four-map hypotheses still delimit
the allowed auxiliary sets; merely noting that rejection witnesses use
the first map does not justify dropping the other hypotheses.

This negative applies to the specified sorted-hole lex/colex encoding.
It is not an exclusion of arbitrary pair-label permutations, other
numerical encodings, state-dependent readouts or non-pair ciphers. It
does not turn N635's prototype into a fit or invalidate its abstract
reversibility/isomorphism properties.

## Calibration and independent checks

Thirty-two four-vertex partial-map cases agree with all24 vertex
permutations each,768 oracle permutations total. Four fresh target-length
physical common-pivot sources use arbitrary initial states, five random
numerical auxiliary holes, alternating lex/colex charts, and copied
inputs at all four corrected windows. No coverage conditioning is used.

| Source | Chart order | Charts checked | Surviving charts |
|---|---|---:|---:|
|636000|lex|6216|1|
|636001|colex|2574|1|
|636002|lex|1254|1|
|636003|colex|196|1|

In each case the only survivor is the generating auxiliary set and pair
order. This is recovery within a very restricted chart family, not
initial-state/key or plaintext recovery. Returned relative permutations
replay, but neither full histories nor reserved panels are fitted.

audit.py imports no producer. It regenerates all4144 source outputs using
identity-to-position maps and numerical pair-rank formulas, verifies exact
input/key hashes, rebuilds auxiliary sets by a different subset procedure,
and verifies every target and control Hall/permutation certificate. It
checks10240 control charts,3146 target charts and all768 tiny vertex
permutations. No native solver, statistical score or significance test.

All1036 data/corpus.json symbols retained. All target data/windows exposed;
raw coordinates zero-based/header-inclusive/half-open. No language prior,
alphabet-size restriction or heldout prediction. Plans and exact source/
input/key/code hashes are retained in result.json. The100000-chart cap
does not bind. SHA256 values:

- result.json:
  `945884950779f24f1085b286328e74ee0226ea06b3ed848a2231b46f388c8307`.
- Independent audit.py:
  `375bdfef9b0801398408c40f8f79b8bb120f1cdcec13c9e3e5a4f4480adcee0c`.

A further pair-model attempt needs an independently justified different
label encoding or a substantially better unknown-chart inference method;
more deck-key fitting cannot repair this rejected numerical chart family.

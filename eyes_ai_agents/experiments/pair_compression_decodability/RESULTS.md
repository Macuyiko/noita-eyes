# Fourteen-card pair compression forces a12-symbol star exception

N840 is a construction theorem, with finite algebra checks and explicit
encryption collisions. It is not a recovered Eyes mechanism or an unconditional
exclusion of a14-card91-output cipher.

For the full-active14-card pair/pivot construction, **13 or more distinct input
symbols require an injective chart with91 possible output symbols** if arbitrary
finite messages are to be uniquely decryptable. In particular, a37-symbol
input alphabet cannot be compressed through a fixed91-pair-to83-label chart.

The only uniquely decryptable noninjective exception has exactly12 input
selectors, all sharing one fixed read position, with chart fibres that are
matchings. This explains the reversible examples in N839 and sharply restricts
how that compression could be used.

## Assumptions and boundary with actual observations

Fixed14 cards, pivot position0, a fixed input-selector set H of distinct
unordered pairs of the other13 positions. An input outputs the fixed chart
label of its two card identities, then cycles those positions through0 in
one of two orientations fixed for that input. No other outputs/state are sent;
no auxiliary actions or state-dependent chart. Reversibility here means
different arbitrary finite input messages have different ciphertext messages
given the key; it does not mean merely that each selected3-cycle has an inverse.

If this model has a common initial deck and produces83 distinct observed
symbols, all14 card positions must be active. With m active positions, including
the pivot, it can emit at mostC(m,2) distinct pairs, even before chart collisions.
C(13,2)=78<83. The common reset is a hypothesis, not a fact about Noita.

**The corpus establishes83 observed output symbols, not that only83 can ever
be output.** An injective91-symbol chart with eight unobserved symbols remains
open. No26-letter alphabet, Finnish language, plaintext equality or inferred
key ordering is assumed by the theorem.

## Why the active state group isA14

Every generator is a3-cycle through the pivot. Start with one generator's
three-point support, generatingA3, and add supports until all active positions
are included. Each new support overlaps the current one through the pivot.

If it adds one point, it overlaps in two points. Conjugating its3-cycle by the
current alternating group, and taking inverses, gives the3-cycles through the
new point and any old unordered pair, hence the next alternating group.
Alternating groups on m>=3 points act transitively on unordered pairs: A3 is
the direct three-point case, and at m>=4 a parity adjustment on two unused
points completes any prescribed pair image.

If a support adds two points b,c and shares old a, conjugation gives another
cycle (d b c) with old d!=a. With rightmost operation applied first:

```text
(a b c) (d b c)^-1 = (a b d).
```

This adds b by the previous case, then the original cycle adds c. The induction
generates exactly the alternating group on the active support. Choosing the
opposite orientation changes a generator to its inverse, leaving that group
unchanged. Inverse moves are reachable by repeating the same3-cycle twice.
With all14 positions active, the group isA14.

The checker verifies the four-point identity in1344 relabeled cases and exact
generated groups for all814 full-support graphs on2..5nonpivot vertices.
The general14-point conclusion follows from the induction, not extrapolation
of those small computations.

## Why a non-star selector set needs91 output labels

Two different underlying pairs either share one card or are disjoint. Suppose
two such pairs have the same chart label. If H contains two selectors of that
same intersection type, a card placement maps those selectors to the colliding
pairs. It prescribes at most four positions. The remaining positions permit
either parity, so such a placement is reachable from any initial deck underA14.
Two different input symbols now produce the same output in the same state.
Appending those alternatives to the same history gives two different complete
messages with identical ciphertext, not merely ambiguous online prefixes.

Thus if H contains both an incident and a disjoint selector pair, **every chart
collision is forbidden**. The pair chart must be injective on all91 pairs.
All91 are possible outputs underA14, not just those encountered in one corpus.

A graph on13 nonpivot vertices with no incident edge pair is a matching and
has at most6 edges. A graph whose edges are all pairwise incident is a star
or lies in a triangle: from ab,ac, any edge missing a must be bc; that prevents
any further edge outside that triangle. The largest such family has12 edges.
Consequently |H|>=13 forces both intersection types.

More strongly, full coverage of13 vertices cannot be a matching. If it contains
no disjoint selector pair, it must be the full12-edge star, since a triangle
cannot cover13 vertices. Any full-active non-star H therefore needs an injective
chart, including smaller non-star input sets.

For the star, colliding incident output pairs are still forbidden. Colliding
disjoint pairs are allowed: each chart fibre can be a matching, and the decoder
knows the current common-read card, selecting the unique incident pair in the
fibre. This condition is both necessary and sufficient for unique decoding.

The finite checks enumerate33866 selector graphs on2..6vertices for these graph
facts. They construct all4095 pairs of14-card output edges in parity-correct
placements, covering1092 incident and3003 disjoint pair types. They are support
checks for the elementary proof, not enumeration of all13-vertex selector keys.

## Explicit message collisions and sharp positive control

Concrete13- and37-symbol keys contain the full12-edge star plus other selectors.
For each key use two fixed83-label charts: lex pair rank modulo83 (disjoint
aliases), and a fixed incident-alias variant. A predeclared8192-history search
finds a reachable collision for all four key/chart combinations. The artifacts
give the shared64-input history and two different final inputs; both full
65-input messages encrypt to exactly the same65-symbol ciphertext. The checker
replays all four complete collisions independently using inverse positions.

In contrast, the12-symbol star with the proper matching-fibre chart has twelve
distinct available outputs in every state by the matching argument. All8192
sampled entries pass that positive check. These samples and ambiguity counts
are not statistical evidence about Noita. The auditor certifies the matching
property and selected complete counterexamples, not the entire sampling census.

## Consequences for the desired universal features

Suppose the compressed uniquely decryptable exception is used. It is a full
12-edge star with a noninjective matching-fibre chart.

If any input cycles the common-read position from the old pivot (the reverse
orientation), choose that input followed by a different one. Put one aliased
pair at the first read positions, the second disjoint aliased pair across the
pivot and the following other read position. The two outputs coincide. Spare
positions allow the required reachable parity. The code verifies this for
all4095 star orientation masks with at least one reverse operation, using
even entry templates. Reachability follows fromA14; no explicit prefix history
is claimed for every mask. It is a genuine universal no-doubles counterexample,
not a claim that the finite Eyes input must contain that particular word.

If all inputs instead cycle0<-common<-other<-0, there are universally no
adjacent ciphertext doubles for matching fibres, as in N839. But identical
three-input words can traverse edge paths ab,bc,cd. Choose disjoint aliased
ab,cd to get equality pattern010, or disjoint differently labeled ab,cd to
get012. Such different-color disjoint pairs exist: any pair has66 disjoint
pairs, while a matching fibre contains at most six other pairs. The middle
edge intersects both, so its color differs from each. Reachable parity is again
available. With a reverse operation the analogous two-input examples yield
patterns00 and01. Therefore the compressed reversible star is not universally
perfectly isomorphic, for any choice of the fixed orientations.

If one additionally requires universal no-doubles by design, the compressed
exception reduces to the all-forward fixed-read rule already rejected by
N839's actual adjacency-capacity certificates. This conditionally rejects
the compressed14-card family under that design requirement. **Only the finite
absence of doubles is observed in Noita; its universality is not established.**
The injective91-output general pair construction is not rejected here.

## Provenance and validation

Independent audit PASS:814 exact small groups using opposite generator
orientation/right composition,33866 selector graphs,4095 even edge embeddings,
four full-message collisions, all4095 reverse-containing orientation cases,
1344 algebra identities, chart/control facts and hashes. No solver, timeout,
plaintext/language fit, recovery or held-out prediction is involved.

data/corpus.json is loaded in full1036 cells solely for the observed-alphabet
premise, SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Its raw coordinates remain zero-based/header-inclusive/half-open; no puzzle
window is fitted. Source inputs are local operation IDs, not recovered letters.
All model/source structure was exposed, and no historical-cipher identification
or solved-puzzle claim is made. Exact code/input/chart/certificate hashes are
retained in result.json/audit.json.

```text
uv.exe run --no-project python -B experiments/pair_compression_decodability/run.py
uv.exe run --no-project python -B experiments/pair_compression_decodability/check.py
```

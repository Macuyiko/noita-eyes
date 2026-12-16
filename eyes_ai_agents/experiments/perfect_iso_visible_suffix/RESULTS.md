# Identical Eyes suffixes can hide distinct predictive states

If E1 and W1 use the same inputs across raw [36:50),
their last 13 input-output pairs at raw index 50 are
identical while their predictive states remain distinct
in any finite reversible cipher. This uses no perfect
isomorphism or common panel reset.

| Cell or range | E1 | W1 |
| --- | --- | --- |
| Raw index 36 | 26 | 20 |
| Raw [37:50) | 14 21 70 47 44 48 42 19 48 13 47 19 49 | Same |

At raw 36 the same input produces different outputs.
The states before that input are therefore distinct.
The same reversible updates keep the two states distinct
through all 14 inputs. Quotienting a finite machine by
indistinguishable future behavior preserves invertibility,
because the inverse of each update is a positive power of
the same update. The same argument applies to predictive
states. A model that retains only the last 13 input-output
pairs would identify these states and is excluded.

For a reverse-decodable machine there is a second form.
Suppose the input at raw 36 is the same, and, at any
destination state, the emitted output uniquely determines
the preceding input. Equal terminal states and the
identical 13 outputs would then give the same sequence
of preceding states by backward decoding, including the
state immediately after index 36. Inverting the common
input at 36 makes the prior state equal, contradicting
its differing output. This form needs only the single
raw-36 tie, and excludes output-only suffix state of
length 13 or less.

## Three states with an identical 14-cell history

Under the N604 common-orbit perfect-isomorphism guarantee,
the E1/W1 stutter map is the visible action of a left
relabelling. The raw pairs from the stutter show

    51 -> 26 -> 20

so the identity, that action, and its square are distinct.
All three fix every label in W1[37:51). The extra label at
raw 50 is 44, already fixed by the stutter at raw 41.
The underlying left action is free on the minimal
predictive states. Applying the same input word from
the three translated starting states therefore gives
**three distinct predictive states sharing all 14 outputs
and their corresponding inputs**. This length-14
certificate requires the stutter hypothesis and global
isomorphism. It does not assume that E1[50] and W1[50]
have the same input.

| Proposed equal-word policy | Longest suffix certified by the partial maps | States certified for that suffix |
| --- | ---: | ---: |
| H3 and H5, either entry | 1 | 3 |
| Three main windows, full entry | 1 | 3 |
| Three main windows, trimmed entry | 1 | 2 |
| Three main windows plus stutter, either entry | 14 | 3 |

The words witnessing the 14-cell result use the stutter
map alone. The partial-map search checked all 24,752
distinct suffix-label-set and length cases per policy
and entry, for lengths one through 32. A longer
certificate may exist using information beyond the
available partial maps. The H3/H5-only certificates
have weaker alignment premises.

The independent audit reconstructed the six partial map
sets from raw coordinates, replayed all reported words
and matched every direct suffix against the corpus.
An S4 deck control has six states sharing one visible
suffix, while the prime one-register translation
control has trivial point stabilizers. A separate
reverse-decodable control reproduces the common
suffix with equal terminal state when the first
divergent inputs differ. The controls and direct
small-machine check exercised both proof directions.

All 1,036 cells and window locations were exposed.
Coordinates are zero-based, header-inclusive and
half-open. Exact input and audit hashes are archived.
The conditional bounds identify hidden state, with the
historical key and plaintext still open.

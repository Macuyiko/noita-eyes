# Last cheap coupling check and branch disposition

Source scope rechecked against experiments/holdswap_source/RESULTS.md (N137).
The original community proposal names per-plaintext holds, but does not fully
specify the tested layout, output positions, rotation and reset. Those rules
were supplied locally. N323/N324 survival is not independent construction
evidence for that completed model. Further key fitting is not justified merely
because these necessary screens pass.

One hand-derived shared-input invariant can be checked without a solver.
For output pattern X,Y,X at steps s,s+1,s+2, with X distinct from Y, let p
be the first input code. X enters hold H[p] at s. To reappear at s+2, it MUST
be released at s+1 by another input p. It then rotates to (p-1)modL, so the
input at s+2 must be (p-1)modL. Therefore the three codes are p,p,p-1modL.

If outputs were X,Y,X,Y, the overlapping second triple would require the
codes at s+1 and s+2 to be equal. That would give p=(p-1)modL, impossible
when L>1. This applies to all tested83-card sizes, independent of initial deck,
plaintext mapping and reset. It couples two cards, unlike N324's projections,
but introduces no larger search or post-hoc change of the model.

Before the actual motif census, a direct mutable-array replay enumerated all
939four-code words for degrees3..9 and every structurally valid m, with
identity-labelled initial decks. None outputs XYXY. Arbitrary initial label
permutations cannot change equality patterns, so identity is sufficient for
this mechanical check. The proof above supplies the degree83necessity.

Full sole corpus census: ZERO XYXY windows, across all1036cells with panels
kept separate. Raw positions zero-based/header-inclusive/half-open. h1removal
cannot introduce such a window. This is retrospective and was selected for a
specific candidate model; no likelihood, rarity or positive model support is
claimed. There is no observed motif contradiction to add to N324, and no new
key or plaintext. No controls/statistical search/fitting were run.

The routine census command used the literal condition row[s]==row[s+2] and
row[s+1]==row[s+3], for every s in range(len(row)-3), each of nine panels.
It loaded data/corpus.json unchanged, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
This small exploratory proof/census is not a new baseline or broad exclusion.

Decision: park the explicit hold-array branch. Its remaining sizes are still
UNKNOWN. Neither the source lookup, the relaxed matchings nor this absent
forbidden motif earns a key-solver expansion. Reopen for a concrete construction
link or a separately justified method, not another locally invented completion.
This is a work-allocation decision; the overall puzzle remains unsolved.

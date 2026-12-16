# Reciprocal positional updates and the repeat constraints

The nonlinear update recovers both planted prose keys. It gives no
reserve-score lift for the Eyes. When the early and both late alignment
groups are imposed as equal plaintext, its exact maximum is **14
meanings** in both treatments of raw 0, the same joint bound as the
affine rule in N1135.

## Reversible deck rule

Read a card at the raw rank x, then assign to new slot r the card at
old slot lambda*inv0(r)+u*x+w modulo 83. Here inv0 is the field
reciprocal with zero fixed. A nonzero lambda makes this a permutation.
A static inner homophone chart gives card identities their meanings.
The encoder finds the rank of the chosen card in the current deck.
Every panel resets to the same order. The inversion pole is fixed at
numeric zero. All 564,898 choices of nonzero lambda and free u,w are
covered at that pole.

The fast scan embeds the order in 84 projective positions by adding
infinity. Projective inversion exchanges zero and infinity, so one
swap restores the finite-only convention. Representing the deck
as a permutation of labels composed with a projective transform lets
each step update a 2×2 matrix and swap two entries in the label map.
The audit also directly updates all 83 slots at every step. This
reproduces the full ranking and capacity arrays for both Eyes framings.

## Recovery and guarded transfer

All raw positions before 30 are used to update the deck and omitted
from score calculations. Rank on repeated nonidentical bigrams in the
first seven panels, giving identical prefix transitions one count.
Then measure transfer on W4/E5 for the frozen shortlist. Positive
controls use different rank keys and an 83-card prose homophone chart,
choosing valid homophones to avoid a repeated raw rank.

| Case | Winning training score | Frozen reserve transfer |
|---|---:|---:|
| Prose plant, retained lengths | 105 | 83 |
| Prose plant, external lengths | 108 | 49 |
| Eyes, raw 0 retained | 60 | 14 |
| Four protected-path controls, retained | maximum 55 | maximum 16 |
| Eyes, raw 0 external | 60 | 14 |
| Four protected-path controls, external | maximum 54 | maximum 16 |

Both planted keys ranked first uniquely and decoded all 466 reserved
card identities. The Eyes select the same input-independent update
(67,0,44) in both framings. Its identical scores are related by a global
renaming after omitting one tick, so they are one result.

## Static homophonic meaning capacity

The 85 early ties, 33 W4/E5 left-flank ties and 60 late-triangle ties
are the same hypotheses as N1135. One card identity must have one
meaning. Consequently every connected component of tied identities
can supply at most one meaning. The upper bound includes unused
identities. No ties are imposed across the transition between flanks.

| Ties imposed | Raw 0 retained | Raw 0 external |
|---|---:|---:|
| Early group only | 38 | 38 |
| Early + W4/E5 left flank | 25 | 24 |
| Early + late triangle | 21 | 22 |
| All three groups | 14 | 14 |

Two extra controls share the hypothesized plaintext alignments and
use 27-meaning static charts. In each, the true key is the only
setting with capacity at least 27 when either late group is added to
the early one. That level of recovery does not transfer to the Eyes.
Since deleting one pairwise equality can raise capacity by at most
one, at least 13 of the 178 ties must fail for a 27-meaning message
under this model. The tie count and the assumed alphabet are
conditional. Nothing here decides which ties are genuine.

Coordinates are zero-based, header-inclusive and half-open. The sole
target is the previously inspected full corpus including its explicit
1027-cell view. The audit also replays every shortlisted score and
all four plants with physical decks. It records source, data,
dependency, key and result hashes. The result does not extend to an
unknown pole, a different raw chart or update, state-dependent
meanings, or arbitrary alignments.

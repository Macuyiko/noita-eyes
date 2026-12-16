# Input-selected front or back deck moves

Each input selects a fixed interior slot in an 83-card deck.
It then sends the read card to the front or back according
to that input. This construction is reversible for a fixed
input and forbids doubles because endpoints cannot be read.

For a repeated card, its prior move determines its endpoint.
If previously sent to the front, the current rank counts
intervening distinct cards whose last move went to the front.
If sent to the back, the rank is 82 minus the corresponding
back count. The initial order drops out of this calculation.

Both raw0 framings, both Caboose gap choices and both tie
policies are infeasible. The result also holds in a relaxation
where unrelated events with the same read rank may choose
different endpoints. Assumed equal inputs still require the
same rank and endpoint. The relaxed CP runs took less than
0.02 seconds each. The exact repeat model took less than
nine seconds per case. A hinted full-size physical plant
passed the exact model and an unhinted plant passed the
relaxation. The initial-deck variables were unnecessary for
the exclusion.

The projection needed a module-name correction before it
ran. A separate compact-core attempt reached its one-second
limit on a trimmed case and yielded no short audited core.
That attempt does not change the completed feasibility
results. A second implementation rebuilds the original
tie edges and ranks independently using Z3.

The exclusion is conditional on the proposed plaintext
equalities and the interior-head front/back construction.
All 1,036 corpus cells were previously exposed.

# Four repeat ranks give a solver-free contradiction

The two W1 ties fail even if ranks 0 and 82 are allowed.
No other repeat-rank constraints are needed.

Let F[t] be 1 for a move to front. For each repeated eye
at t, let L[t] contain the last move of each distinct
intervening eye since its previous occurrence. Its rank
is sum(F[j] for j in L[t]) plus (82-|L[t]|)*(1-F[prev]).
This formula applies at the endpoints as well.

The two equal-rank pairs have intervening-set sizes 27/44
and 25/43. Each pair's sizes sum to less than 82, so a
front-origin rank and a back-origin rank have disjoint
ranges. Equal rank therefore implies F[24]=F[20]=A and
F[27]=F[26]=B. The two equalities require
sum(L[90])-sum(L[60]) = 17*(1-A) and
sum(L[91])-sum(L[61]) = 18*(1-B), where sums count front moves.

Subtracting the first equation from the second cancels
every term except F[27]-F[60]+F[90]. The first tied input
has the same move at raw60 and raw90, leaving B. Hence
B = 18*(1-B)-17*(1-A), which has no binary solution.

The separate audit derives all four previous occurrences,
intervening sets and the cancellation directly from W1,
then enumerates the four possible residuals. No solver is
needed for the certificate. This rules out endpoint-only
moves conditional on two rank equalities and one same-end
move. It does not require a common reset, alphabet cap,
global no-double guarantee or a shared rank-to-end table
elsewhere. The entire corpus was previously exposed.

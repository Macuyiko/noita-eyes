# N47 capacity completion is necessary, not geometric key recovery

The frozen model is unchanged from N46 class 2. This note explains the added
necessary condition and independent checker, not a revised N46 outcome.

## Every initial token occupies one of exactly two 41-position orbits

The stride-2 reserve update preserves coordinate parity. A permutation q of all
82 initial reserve tokens has exactly 41 even and 41 odd positions. Selecting
token b at observed times t requires q_b+2t mod82 to lie in the active selector
set. Translation is injective on its residue set O_b, so that token requires
at least r_b=|O_b| active positions in its assigned parity. Multiplicity adds
no extra cardinality requirement. Empty sets have richness zero but their
tokens still occupy a reserve slot.

After a concrete partial assignment, e tokens already use even slots, o odd;
the current required union has E even positions and O odd. The remaining
tokens must fill 41-e even and 41-o odd slots. Any full key supplies capacities
a,b with a+b<=26, E<=a, O<=b. A remaining token is even-eligible iff r_b<=a and
odd-eligible iff r_b<=b. A token eligible nowhere makes completion impossible.

Subject to that eligibility check, tokens with r_b>b are forced even; tokens
with r_b>a are forced odd. The remaining tokens are eligible for either bin.
The two forced sets are disjoint. If their counts do not exceed the respective
free slots, the flexible tokens can always fill the remaining slots exactly,
since the free-slot sum equals the number of remaining tokens. This proves
the frozen predicate is sufficient for PARITY-only completion and necessary
for every geometric full key. It is not sufficient for translated-pattern
membership, injective placements within an orbit, language or historical use.

Assigned tokens need no further richness eligibility check: their actual
translated patterns already lie in the current union. Their occupied slots
and their required union positions must both remain in the state.

## Independent order-statistic reduction

The producer enumerates capacity pairs a,b in fixed increasing order and tests
literal richness counts. The checker can independently reduce these counts
to thresholds. Sort the remaining richnesses decreasingly. Requiring
count(r>a)<=free_odd is equivalent to a being at least the zero-based
free_odd-th richness, or zero if that index is past the list. Likewise b must
exceed the free_even-th richness. Include E and O to obtain lower bounds A,B.
At least one capacity must also be at least the maximum remaining richness M.

The only candidates for the lexicographically first feasible pair are therefore
(A,max(B,M)) and (max(A,M),B). Discard pairs beyond per-orbit capacity or the
total cap, then take the smaller surviving pair. If neither survives, no pair
works. The checker derives the number of producer pair checks from the chosen
pair's lexicographic rank, rather than repeating the producer's eligibility
loop. Exhaustive reverse pair AND token-parity assignments on the frozen tiny
fixtures independently test both formulas, including impossible artificial
states and zero-richness tokens.

## Search soundness, invariance and accounting

The eight geometric rows, first-row gauge, order, total selector cap and hard
position-test budget remain exactly as separately preregistered. At each legal
partial union, the extra predicate may remove only states that cannot complete
even their all-token parity allocation. It cannot remove a full true key.
It can remove N46's PARTICULAR all-even, full-capacity witnesses because their
unassigned nonempty odd-orbit tokens cannot get any active selector position.
Other placements remain searchable; that observation alone excludes no top.

The search state (depth,used,union) still determines all future requirements:
the remaining richness list is the fixed full list minus its first depth rows.
Only completely failed states may be memoized. UNKNOWN interruption never
proves a parent state. Every attempted position, even immediately pruned,
consumes one of the frozen 500,000 tests before execution; root consumes one.

Capacity counters refer to predicate calls made DURING search, including root
and calls that prune. A SAT result also serializes its final capacity witness
by one direct recalculation outside those search counters, as do independent
witness checks. These are proof/serialization work, not additional selected
position tests, target fits or full-key inference.

Renaming raw labels preserves ownership/time sets when ALL rows and their
selected order are transported. The first token's coordinate gauge can exchange
the two orbits, but the unlabeled capacity search is symmetric under that
exchange. No unsupported default label-tie-selection invariance is claimed.

## Completion boundary

SAT means only subset geometry plus parity capacity survived. UNSAT must be
complete and independently checked for every initial top before this class is
excluded. Budget exhaustion is UNKNOWN. Any combined fixed-stride exclusion
also needs unchanged N46/N45 other-class proofs and exact source bindings.

Fresh positive subset calibration tests soundness and finite-budget admission;
it is not unknown full-key, language or character recovery. Failed gates forbid
target/control searches without excluding a model. Even a verified exclusion
of all fixed strides would not recover the historical cipher or meaningful
nine-panel text. Those overall deliverables remain required.

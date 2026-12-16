# N2199 — How many card trajectories must change?

All nine full panels, 1036 raw zero-based header-inclusive reads from data/corpus.json. All previously exposed. No prediction split. No proposed plaintext matches in the main result.

## Model and conclusion

Start every panel with the same arbitrary permutation of 83 cards. An ordinary input reads a fixed slot then moves every card from j to j-1 mod 83. Among ordinary readable slots at most one ordered pair has the form (x,x-1). Any alphabet size. Exceptional steps can occur arbitrarily often and need not use the same permutation.

Mark a card in a panel if an exceptional step there either emits that card or sends it somewhere other than the ordinary destination. Count a card at most once per panel. Positions or labels unused in a panel cannot help reduce this cost.

At least **69** distinct card-panel pairs must be marked. This is a lower bound, with no claim that 69 suffices. If an event changes m destinations, charge at most m+1, or m if the emitted card is one of those changed. Thus a swap involving the emitted card followed by the ordinary rotation requires at least 35 events. An arbitrary swap plus rotation needs at least 23. With at most one update per panel, at least one must change 7 or more destinations, or 8 if every update moves its emitted card relative to ordinary. This is conditional on the ordinary-slot restriction. It does not cover a rotation with many allowed doubles that happen never to occur, or an arbitrary ordinary permutation with shorter cycles.

## Counting proof

For a fixed label c, remove the panels where it is marked. All remaining occurrences at times t read r(c)-t from a common initial rank r. Work modulo 83. A pair of retained times t,t+1 forces the first read to be x. Two distinct such starting residues for one label are impossible. If there is no such pair, retain the label as an unconstrained placement for the first bound.

1. For each label, enumerate all subsets of the panels containing it. Let b(c) be the minimum deletions needed to leave no consecutive residues. The sum is 69. This already proves 69 if ordinary doubles are universally forbidden.
2. To improve on b(c), a retained label must use a pair. It fixes r(c)-x=t, and every retained read at time j contributes the slot offset t-j relative to x. All 102 positive-saving options have weights b(c) minus actual deletions. A chosen set must have distinct labels, distinct t, and its combined offsets may only be adjacent at 0 and 82. In particular offsets 0 and 1 are forbidden together. A maximum-weight clique has weight 9, giving the weaker bound 60. once_bound checks all 511 nonempty subsets of panels, and once_trade independently optimizes the nine-panel options with RC2 after removing duplicates.
3. once_palette enumerates every nonempty compatible set of positive savings (36,818 sets). Fix one as the complete set of labels that save. For each other label ask whether any retained pattern costing at most b(c) fits any unoccupied rank with compatible offsets. The options include lower-cost patterns too, a safe relaxation. If none fit, that label costs at least one extra. For a disjoint pair of labels with no jointly feasible choices at their baselines, charge one extra between them. For remaining shortfalls, use exhaustive placement on up to 16 still uncharged labels, charging one more if those placements fail. Each charge is on disjoint labels and computed anew for each set. In all cases these costs absorb the entire proposed saving. The empty set already costs at least 69. No search timeout or statistical assumptions enter this proof.

## Earlier timing follow-up

With N2198's once-per-panel special slot and 47 W1/E2 links, 1409 timing pairs pass the N2198 difference filter and escape its late-timing contradiction. once_early tests W1/E2 in full with independent extrapolated post-event decks, and all other panels through their first event only. Non-header members of E3/E4/W4/E5 cannot trigger at 1..9 since at least three then trigger together and the four N2198 contradictions use only positions from 11 onward. At most 37 readable slots, at most one ordinary double pair. 1206 relaxed fits, 203 infeasible at 10000 conflicts each, no unknown. Each fit is checked against the relaxed positions. The 1206 are not physical shared-shuffle keys. Early escape remains open.

once_cost separately tests one event per panel using only necessary conditions on stationary reads and trigger slots, no ties. At 200000 conflicts each, budgets 2 and 3 changed cards per event infeasible, 4..6 unknown, 7..12 relaxed fits. The counting bound above supersedes the smaller budgets.

## Reproduction

Run uv run --no-project --with python-sat python -B experiments/NAME.py for once_early (arguments 1409 10000), once_cost, once_bound, once_palette, once_trade and once_audit. Inputs include N2198 once_rank.json. once_audit records input digests, recovers all 17 prior W1/E2 schedules with the extra panels disabled, verifies enumeration coverage, and checks both bounds against 30 deterministic synthetic traces with known changed cards. The plants are full length with a single event or none per panel, random common root and cyclic changes of 2..10 non-trigger positions. They test correctness of the bound, not comparative likelihood. JSON next to scripts records inputs, key hashes and results. The main counting proof uses Python alone.


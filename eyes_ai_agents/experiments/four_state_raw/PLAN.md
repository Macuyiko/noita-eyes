# Four-state reversible decoder, full raw corpus, no word ties

Model: four states,37 input codes, common state0 reset, output before update,
injective37-entry readout at each state, and one state permutation per input.
All1036 raw symbols, including first cells, are ordinary emissions. No cribs,
language, clock, headers, code identities or isomorph/input equalities imposed.
Additional hypothesis: adjacent equal outputs are forbidden for every pair
of valid inputs, not just the actual text. This is a model prior, not a fact
inferred from the observed absence. N762 excludes<=3states under this prior;
four is the first open boundary, not an inferred actual state count.

Reduced decoder: available[s,c],next[s,c]. Every state has exactly37available
labels and exactly37incoming (state,label) edges. An edge s,c->t implies c
unavailable at t. Thus no adjacent c,c can occur. The regular bipartite entry/
exit multigraph has37perfect matchings, which construct37full input-state
permutations with locally injective outputs. This is exact feasibility, not
an alphabet-naming relaxation. Do not pad a returned key with arbitrary edges:
padding could violate universal avoidance. Require regularity from the outset.

Construct two known-key sources with seeds785000/785001. Sample37derangements
of four states; pair the148readout cells into74pairs whose entry states are
distinct and disjoint from their exit states. Random compatible pair rewiring
mixes input identities. Split9pairs, assign83distinct output labels to83groups.
The resulting full37-code machines guarantee no-doubles and have reversible
updates. Generate full target-shape texts using iid inputs without rejection;
save supplied keys. These are mechanical recovery fixtures, not hardness-
matched or plaintext-pattern-matched controls. No key hints in inference.

Budget: each source then actual then frozen N759control0, CP-SAT16workers,
120seconds/case,seed785, full progress logs, no restarts/hints. Gate target and
negative-control runs on both source recovery successes. If either fails, stop
new searches and report failed recovery; do not extend unchanged timeouts.
Control0 preserves raw histograms, bigrams, openings, copied paths, repeated
4grams and H3 anchor. Equal budget, no significance claim from one control.
Record whether presolve ended/search began, branches/conflicts and exact hashes.

SAT requires explicit37input edge-coloring plus independent complete forward
decoding and reverse replay, full readout injectivity/permutation validation,
and exhaustive universal adjacent-avoidance check on4*37*37input pairs. A
compatible key is not historical recovery or readable plaintext. Native UNSAT
is uncertified until independently proved; UNKNOWN excludes nothing. No holdout
is available: all target data exposed, full-corpus feasibility only. Input
source keys withheld from fitting; recovery means any full compatible key.

Coordinates zero-based/header-inclusive/half-open. Sole target data/corpus.json;
synthetic/control inputs named separately. Old workspace unused. Independent
checker must import neither producer nor OR-Tools and verify all claimed keys,
input identity/control invariants and native receipts before reporting results.

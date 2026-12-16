# Shared passive-swap budget on exact one-card prefix projections

Fixed Naugam p83/D33/rightS8/K41/common reset, raw first symbol external.
Full sole1036 corpus supplies1027 payload cells. No PT equality hypotheses,
language, numerical key order, or resync condition. Known output uniquely
selects the card to move +D; exactly one OTHER card moves -D before rotation.
Each distinct ciphertext-prefix edge therefore has exactly one passive move.

New inference: for every card and initial slot, compute the minimum passive
move count across the ENTIRE shared prefix tree, not independent panels.
For K41 and maximum9 sibling outputs, untracked-card untouched choices have
enough distinct heads; at most one sibling can touch the tracked card as its
partner (that head is unique). Include this capacity rule exactly in the
one-card dynamic program. Sum the83 card-cost rows through a minimum-cost
perfect matching onto83 distinct initial slots. The resulting bound cannot
exceed the number of unique tree edges in any full physical solution.
It is a relaxation: different cards can choose incompatible physical swaps.

Questions: does this budget exclude D33/S8/K41 for the full target? Does its
minimum-cost assignment estimate a planted key substantially better than
uniform permutations? Falsifier of this proposed cheap recovery route:
large budget slack and estimates outside the demonstrated near-key basin.
Do not follow it with a full solver merely because a matching exists.

Controls: reuse both exposed N827 source fixtures and their known physical
keys. Apply identical DP, matching, and evaluation. Verify true per-card
passive counts dominate minima and sum to one per tree edge. Compare the
single deterministic matching estimate to128 independently seeded uniform
keys per source using Cayley distance and complete physical forbidden-head
count. These are information baselines, not ciphertext nulls or blind tests.
No seed/weight/temperature sweep. Unit costs on all unique edges only.
Source0 retains its1027 external-first payload; source1 retains its1036
included-first payload. Both use the same physical parameters; only their
already-frozen tree lengths differ. The target uses1027 external-first cells.

Before target: tiny exhaustive tracked-state/head assignments on at most
four-card trees must agree with the weighted DP. Independently certify each
matching by dual feasibility, equality on assigned edges, and equal primal/
dual objective. Require exact full physical replay before any key claim.

Evaluation: no held-out claim in this diagnostic. Reused sources, target and
their full topology were exposed. Use all available rows; a returned matching
is not a cipher witness. Budget120 seconds per dataset,300 external overall;
stop if oracle disagreement. Record hashes, coordinates, costs, truth and
random baseline diagnostics. No solver-family exclusion from an inconclusive
or weak bound. No actual key search follows unless a planted key is recovered
or estimates enter the already demonstrated <=16-transposition repair regime.

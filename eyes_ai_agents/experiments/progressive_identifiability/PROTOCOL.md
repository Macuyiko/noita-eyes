# N135: supplied-support identifiability diagnostic

Frozen 2026-11-04 before diagnostic search. This is ORACLE information analysis,
not a blind recovery attempt and not a rescue of N134. Eight N134 datasets and
their true normalized support sets/keys were previously exposed to preparation
and audit. No actual Eyes values are fitted, no plaintext letters supplied.

Model: c_m[t]=C[(p_m[t]+beta_m+t) mod n], arbitrary q=C^-1 permutation,
q[0]=0, beta[0]=0. Supply ONLY exact S as an oracle to the search. All p in S.
For a panel m, label c, let A[m,c]=intersection over occurrences t of (S+t).
Then q[c]-beta[m] must belong to A[m,c]. Empty occurrence sets give all residues.
Prefixes are unchanged688 cells, all first symbols ordinary, index0 resets.

Question: does supplying S alone determine q and beta, or does uncertainty
survive even that advantage? Exhaustive finite-domain search with arc
consistency for these binary difference constraints, singleton AllDifferent,
and full bipartite perfect-matching feasibility. Branch minimum non-singleton
beta domain, tie panel index, residues ascending. When all bases fixed, find
one perfect q matching; forbid each selected edge in turn to find a second.
Stop upon two distinct keys, proving ambiguity. If the whole tree closes with
one key, certify uniqueness within this exact supplied-S model. UNKNOWN on
budget is neither uniqueness nor ambiguity nor exclusion. A missing known
true key is an implementation failure. No support/key truth is used to order
branches or select matching edges.

Budget per dataset:10000 search nodes,5000000 matching-edge visits, no budget
increase/retries. All eight original/conjugate datasets same budget. Preparation
and tiny oracles do not consume those budgets. Native Python only; no SAT,
language models, foreign framework or external requests. Prefix only in search;
freeze at most two witnesses before suffix evaluation. Exact historical key
identification and meaningful text are not established by an oracle success.

Recovery/preflight:32 n=5 two-panel cases, first16 valid planted support2,
others arbitrary data/support2. Compare exact solution multiplicity truncated
at2 with exhaustive gauged q/base enumeration. Also0-node and0-edge budgets
must yield UNKNOWN, not an exclusion. Include a deliberately ambiguous tiny
case. Independent physical replay checks all retained keys, prefix membership,
full original/conjugate source consistency, and suffix code accuracy; same
suffix348 as N134. Global raw renamings preserve every repeat; they are exact
equivalences, NOT statistical negative controls. No actual fit or inference
about which S the Eyes uses. Record complete tree outcomes/counts or exact
stopping reason, source/support/code hashes, coordinates and frozen budgets.

Corpus hash6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
full1036shape preserved. Coordinates zero-based header-inclusive half-open;
prefix[0:floor(2*n/3)), suffix[cut:n). All actual data previously exposed.

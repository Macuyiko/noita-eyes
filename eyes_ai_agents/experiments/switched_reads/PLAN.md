# N385. Minimum exceptional reads under the legacy equality policy

The preceding turn supplied a model, with no empirical test yet. In the proposed
reversible deck, an arbitrary state gate exchanges two read slots and updates
remain fixed per input. Over an equal-input run the relative card bijection
stays fixed. Every pair of aligned observations that violates functionality or
injectivity requires at least one of the two reads to sample different slots.

Use the exact N384 policies on the sole full corpus with raw[0] external.
Enumerate maximal runs of equal policy classes at every offset, including
within-panel offsets. Enumerate covers of each run's conflict graph, stopping
at 100,000 recursion nodes per run with UNKNOWN on a cap. Report minimum
exceptional positions and every minimum cover. Check using weighted bipartite
matching on the observed card pairs as an independent minimum-count oracle.
The minimum is exact for the local partial-bijection relaxation. Distinct
policy classes may denote the same input symbol, so an occurrence or class
count cannot exclude a switch involving two symbols. No gate or key fitting.

Check a planted reversible switched-read word and the known N384 contradiction.
Use a whole-corpus bijective label renaming as an invariance check, with the same
enumeration budget. All corpus cells are exposed and coordinates are raw,
zero-based and half-open. No statistical inference or forecast is intended.

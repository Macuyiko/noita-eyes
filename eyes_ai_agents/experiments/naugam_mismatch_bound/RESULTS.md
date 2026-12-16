# A lower bound on differing plaintext inputs without a known starting deck

For Naugam's common-reset mechanism, E1 and W1 require at least 5 different head choices in their first 37 aligned cells and at least 19 in their first 99. With raw cell 0 external and a common reset at raw 1, the lower bounds become 4 and 18. No plaintext, root slots, offsets, alphabet size or isomorph-word equalities were supplied. The calculation concerns position-by-position differences, with no insertion or deletion. All nine panels (1036 cells) were loaded. Each of the 36 pair comparisons explicitly ends at the shorter panel's length. Zero-based, header-inclusive, half-open coordinates. Data were previously exposed.

| E1/W1 interval from shared reset at raw 0 | Literal CT differences | Minimum input differences proved |
|---|---:|---:|
| [0,25) | 1 | 1 |
| [0,29) | 5 | 3 |
| [0,33) | 5 | 3 |
| [0,37) | 9 | 5 |
| [0,50) | 9 | 5 |
| [0,99) | 55 | 19 |

All 36 ordinary-entry bounds are 19 through 27. E2/E3 require at least 27 in their first 118 aligned cells. Bounds apply with a public first input if it performs the same swap rule from the same root. They do not apply to independent unknown starting decks. Each minimum reported is a necessary lower bound, with attainability undetermined for the Eyes.

## Counting how much one input difference can change

Make a graph on the 83 card labels. At each aligned read connect the two outputs. Ignore loops. Compute the sizes of the resulting components of size at least two. These are observable. To prove the bound, imagine a second, initially empty graph on the same labels with this invariant: the cards at corresponding slots in the two decks always belong to the same component. A common starting deck satisfies it. Equal heads apply identical position permutations, so preserve it and their output pair already lies in one component.

For unequal heads, call the emitted labels a and b and their respective passive swap partners u and v. Join a to b, a to u, and b to v. All four labels now lie in one component. Each deck's swap preserves component membership at every slot, and the common rotation preserves the invariant. The observable graph is therefore contained in the components of this auxiliary graph at the end. Each mismatch can create just one connected event joining at most four old components. One synthetic example at D33, S8 and K41 attains three independent observable joins from a single difference.

A final connected group of size n needs at least ceil((n-1)/3) mismatch events to build. Unseen joins could pool multiple observed components, so summing these costs independently would be invalid. The exact cheapest possible pooling cost for observed sizes s is the sum of ceil((s-1)/3), less floor(number of sizes congruent to 2 modulo 3 divided by 2).

To see this, let w=ceil((s-1)/3) and e=3w-(s-1). Pooling k components saves floor((1+sum(e-1))/3) events. Only e=2 contributes positively. If there are h such components, savings are at most floor(h/2), including h=0 and h=1. Pooling them in pairs attains that upper bound in this counting relaxation. Extra singleton vertices cannot reduce the cost. This proof even allows arbitrary fixed head-selected swap partners and a shared post-shuffle.

The first 37 E1/W1 cells produce component sizes 2,2,2,3,3,3. Six separate components would cost six events, and pooling saves at most one. Thus even if the two passages later agree for thirteen consecutive outputs, four more head differences beyond their first cell are necessary somewhere before raw 37.

## Further checks

The companion run-segmentation DP permits a new arbitrary label bijection between equal-input runs. In the fixed-offset model the emitted cards occupy matching slots immediately after a step exactly when their heads matched, so either neighboring mismatch excludes that same label pair from a run's bijection. On the actual data this endpoint check alone did not strengthen the DP's counts. The E1/W1 DP lower bound is 8 over 99 cells, already dominated by the connected-component result. Its stored example masks only satisfy relaxed constraints. No physical word is inferred.

The codes check 2000 synthetic physical pairs and 500 short oracle inputs comparing the DP with exhaustive masks and maps. An independent checker uses scalar card positions, tests all 14580 selected five-card physical cases, recomputes all 36 forests by graph traversal, and compares the pooling formula with exhaustive partitions in 200 fixtures. This is a deterministic necessary condition and uses no training or language fit. Synthetic keys, hashes, per-pair counts and raw forest witnesses are in audit.json and check.json.

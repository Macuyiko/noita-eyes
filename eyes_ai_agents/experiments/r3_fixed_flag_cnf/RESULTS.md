# Boolean synthesis separates root and trigger-map uncertainty in R3

The Boolean solver did not find a key from the training flags alone.
With the two generating starting decks supplied, it recovered **both
exact trigger maps in under five seconds**. Each frozen map reproduced
all 232 reserved heads. This result isolates the effect of supplying the
root chart on these particular controls.

The two arbitrary-map controls and the seven-panel split come from N1176.
Each fit sees 795 ciphertext cells and their generating flags, and has the
true width, ordinary stride and head-zero landing. The contents and flags
of W4 and E5 are absent from each formula. All 1,036 target symbols were
loaded from the previously exposed corpus, with no Eyes fitting performed.

| Case | Boolean variables | Clauses | Both permutations unknown | Root supplied, map unknown |
|---|---:|---:|---|---|
| Width 27, stride 29 | 146,942 | 1,563,881 | `UNKNOWN` at 90.246 s | Exact map and 232/232, 3.941 s |
| Width 37, stride 37 | 171,140 | 1,956,431 | `UNKNOWN` at 91.078 s | Exact map and 232/232, 4.884 s |

The transport encoding gives a card's slot a selector and a binary word.
Each allowed source slot selects one row of the shared map and requires
the descendant card's slot bits to agree with that row. A single root
permutation gives the initial card positions. The root and trigger map
are all-different, and the same holds in each frame. The constraints
include only card positions observed in a subtree and their ancestor
positions. Both unpinned runs used 16 CryptoMiniSat workers and reached
conflict search. Neither timeout excludes a key.

The root-supplied runs used byte-identical formulas. They added assumptions
only for the root slots. Their map selection still used exclusively the
seven fitting panels. The supplied root and supplied map sanity runs also
replayed all the generating heads. Those sanity runs validate the encoding
and do not count as recovery of either permutation.

## Partial root information

We ranked root labels with multiple allowed slots by training trigger-read
count, then by ordinary read count, then by label. The true locations were
consulted only after selecting the labels. These are additional assumptions
on top of the sound training domains, which already have nine singleton
root slots at width 27 and six at width 37.

| Supplied additional root positions | Width 27 | Width 37 |
|---|---|---|
| 24 | `UNKNOWN` at 40.571 s | `UNKNOWN` at 40.638 s |
| 48 | Both exact permutations, 232/232, 17.014 s | Both exact permutations, 232/232, 16.658 s |

All four partial runs entered conflict search. The 24-position cases each
reported more than 56,000 conflicts before stopping. In the 48-position
cases, neither the remaining root positions nor the trigger map were
supplied. The exact keys independently replay all fitted heads and both
reserved panels. This measures one ranked subset at each size. It leaves
other clue choices and the minimum sufficient information unresolved.

The [independent audit](audit.json) checked 10,560,936 clauses across the
six SAT assignments and replayed every key. It compared miniature projected
key sets to literal exhaustive enumeration of 34,560 physical root/map pairs,
including eight incompatible fixtures. The unpinned runs recorded 141,572
and 118,826 conflicts. Both used the native 90-second cap and neither
produced a key. No trigger schedule or starting-deck information is
established for the Eyes.

Run `launch.py`, `root_only.py`, `partial_root.py`, then `audit.py` from this
directory with `uv run --no-project --with pycryptosat==5.18.0 python -B`.
The [main plan](PLAN.md), [root plan](ROOT_PLAN.md) and [partial plan](PARTIAL_PLAN.md)
fix the scopes. The [unadvised run](result.json), [root-only run](root_only.json)
and [partial run](partial_root.json) pin formula, log, model and input hashes.

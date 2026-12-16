# Whole card histories tighten adjacent head relations

Requiring each card to follow an entire path through the adjacent
head-pair constraints removed 2,639 more pairs and 28 individual
head values on the Eyes. No head became fixed, and the shared initial
deck retained the same 6,880 possible card-slot assignments. This
misses the practical threshold set before the run.

| Dataset | Extra pair exclusions | Remaining head values | Rounds to fixed point |
|---|---:|---:|---:|
| N913 uniform | 1,400 | 42,791 | 4 |
| N913 biased | 174 | 42,800 | 2 |
| Eyes | 2,639 | 42,731 | 4 |

The test uses all 1,036 cells of each dataset at D=33, right S=8,
K=41, with an unrestricted first input and a common starting deck.
It starts from N921's card-slot domains and N922's head-pair
relations. For each card it tracks the position and head jointly
through the full panel and checks the observed emission flags.
Each round intersects the supported pairs and initial positions
from all cards. Different cards can still satisfy these conditions
using different complete head sequences, so a surviving pair
does not establish a physical deck trajectory.

The native calculation agreed with exhaustive enumeration in
300 small cases. A position-set implementation independently
checked 30 target deletion reasons, using the first 12 pairs in
each round or all pairs when fewer were removed. That audit
replayed every recorded domain change and checked all 6,162
planted adjacent pairs across the six control rounds. It did not
recompute every target deletion independently.

The run preserves full exposed datasets, source key and native
binary hashes, and raw zero-based header-inclusive positions.
No complete model solution or exclusion follows. Shared history
between different cards remains unresolved.

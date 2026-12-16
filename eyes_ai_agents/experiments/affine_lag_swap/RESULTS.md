# Affine wheel with a lagged swap

All 36 tested sign-rule and lag combinations fail all three
policies. The physical-position fixture passed on every combination.
Independent backward replay verified all 108 modular proofs.

A stronger certificate excludes arbitrary affine multipliers and
translations for these four lags. In E1 and W1, use the three
aligned raw positions below. The first two read the same distinct
ancestral slots in both panels. The third reads different ancestral
slots. All three assumed equalities hold in each policy.

| Lag | Raw reads | Shared ancestral labels | Final ancestral labels |
| --- | --- | --- | --- |
| 1 | 30, 31, 33 | 21, 19 | 63, 25 |
| 2 | 30, 31, 33 | 21, 19 | 15, 25 |
| 3 | 37, 39, 46 | 15, 32 | 80, 1 |
| 4 | 37, 39, 46 | 78, 14 | 82, 11 |

The lagged swaps determine the ancestral labels independently
of affine motion. Starting at the first listed read, the two
histories have equal emissions and equal phases until the final
listed read, exclusive. Thus the affine updates in that interval
are the same and can be cancelled from the read-slot equalities.
The two common ancestors give agreement of the two cumulative
affine maps at two distinct reset positions. Over the field modulo
83 this forces the maps to agree everywhere. The third read would
then require a permutation to send two distinct positions to one.

This excludes the four tested lags with common reset, external
raw 0, symbol-and-phase read slots, and affine updates chosen
from the emitted eye and phase. It also applies if the update
depends on time, since the aligned reads have equal depths.
A position-permutation group with a nontrivial two-point
stabilizer is beyond this certificate. All 1036 exposed cells
were loaded. Coordinates are zero-based and header-inclusive.
No key or prediction was tested. Input and code hashes are
in result.json and two_points.json.

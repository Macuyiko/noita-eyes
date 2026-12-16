# N2169?N2170. A shared schedule for the four-card loop

All nine previously exposed panels in data/corpus.json, raw zero-based
header inclusive [start,end), starts 0 and 1. No language or numeric
ordering. A binary geometry is an index in four_card_loop.json, as
in N2167. Common initial layout, two fixed shuffle permutations, one
readable slot per input, one fixed class per slot. Each emitted card
lands outside the readable set.

## N2169. Coordinate repair and controls

In fixed_triple.py and fixed_spread.py the reordered control reads old
position 49+(i-49+32)%48 at new position i in raw [49,97), giving
block order 5,3,4. The old code used this same function on tie endpoints
when transporting them from old to new. It takes the inverse (+16),
now asserted by comparing the labels at every endpoint. Earlier control
evidence withdrawn. loop_control_repair.py reran all 20 controls with
the correct transport at their original budgets. All still UNSAT.
Original target and planted runs did not use this transformation.

The same issue was corrected in the four-card pilot before its full
scan. Sample 24 geometries (seed 2169) passing both N2167 starts.
All 48 original cases pass, just 1/48 correctly transported block
controls passes. The permutation breaks time differences within
repeated pairs. E.g. the W1 ties at 34/64 and 51/81 move to 34/80
and 67/49. Do not treat this contrast as evidence of a true key.

Stronger control fixes every tied cell and raw [0,49), shuffling
the remaining positions within each panel conditional on no doubles.
Six draws (seeds 2170..2175) x 48 all pass. Six-card pilot adding
16 and 42 also passes all 48 original and 48 first-draw cases.
These are dependent cases. The controls test sensitivity, not
independent validation. Budgets 5000 conflicts and 50000 on caps,
identical for targets and controls. 48 physical generated instances
with hidden K37 keys all pass the projection, selecting their four
most frequent labels at tied endpoints. This checks compatibility,
not recovery of the original key or equivalent planted tie density.

## N2170. Joint four-card screen

Among the 60 repeat-supported ties, assign a potential to each
ciphertext label with directed increment i-j for an input tie at
i and j. A spanning forest on the seven components (sizes 6,4,7,7,
2,2,2) leaves just the 40/21 chord with nonzero residual up to
orientation and repeated copies, for the tree using the other three
edges of N2167. The mismatch is 19. This describes ordinary clock
consistency only.

Track all sightings of labels 40,21,26,67. The root positions must
differ. A single binary choice moves all four cards at each tick.
Identical ciphertext prefixes through a tick imply identical choices
by deterministic decryption. Each tracked emission must lie at a
readable head of its chosen class. Enforce equal classes on all 60
ties, and equal heads between tracked cells of each tie component.
Untracked emissions are otherwise free. SAT keys replay the projected
constraints. The physical locations of 79 other labels are untested.
A failed projection excludes the full model conditional on the ties.
No independent UNSAT proof checking.

| Start | Earlier N2167 failures | Additional failures | Projection passes | Total |
| --- | ---: | ---: | ---: | ---: |
| 0 | 123 | 32 | 3207 | 3362 |
| 1 | 127 | 82 | 3153 | 3362 |

All 262 target caps at 5000 resolved at 50000. Among additional
failures, 30 and 75 respectively still fail with only the nine
direct four-card ties. Every additional failure passes with no
ties at all. The loop gives an efficient conditional rejection
but little support for model identification.

Run via uv run --no-project --with python-sat python -B experiments/NAME.py
in order joint_loop, joint_local, joint_all, joint_hard, joint_ablate.
Adjacent JSON carries hashes, results, keys or replay hashes. Run
fixed_triple and fixed_spread directly to reproduce repaired N2166.

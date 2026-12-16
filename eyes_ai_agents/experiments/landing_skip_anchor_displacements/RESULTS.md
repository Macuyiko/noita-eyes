# The 17↔36 anchor rules out six H2 translation offsets

Normalize labels 17 and 36 to ranks 0 and 1. The observed
two-way chord forces both +1 and -1 into the codebook. Under
the skip-on-landing rule and the 93 proposed input matches,
an H2-only translation cannot have displacement **±1, ±4,
or ±21** modulo 83. The result has no skip cap.

| Translated window | Displacements checked | Ruled out | Survive the relaxation |
| --- | ---: | ---: | ---: |
| H1 only | 82 | 0 | 82 |
| H2 only | 82 | 6 | 76 |

Each fixed displacement leaves only the two anchor ranks
individually fixed. However, it can force particular chord
relations even when both endpoint ranks are unknown. The test
rejects a hypothesized skip if the midpoint equation would
force a distinct rank collision. It also rejects choices
requiring two decoded inputs to differ by a factor of two,
or where a proposed equal-input tie forces a nonzero rank
difference. Constant inputs must be in the same book as
the two anchor codes. The six exclusions each have two
opposing implication paths in the resulting 2-CNF.

The surviving H2 offsets share 18 forced ordinary tied modes.
Seven were permitted by the previously saved cap-free
Boolean constraints for the branch. The 14 common H1 units
were already implied there. Both normalized plant keys and
books pass their nontranslated controls.

The independent checker rederived every affine system, rebuilt
the Boolean clauses and checked the six implication proofs.
Its initial backward elimination used stale pivot rows.
Correcting the checker reproduced the primary results without
rerunning or changing the search.

All data are exposed and use the complete 1,036-cell traces.
Coordinates are zero-based, header-inclusive, half-open.
The surviving offsets are not ring witnesses. The certified
global lower bound of 11 skips is unchanged. No Eyes key,
book or plaintext was recovered. See the JSON receipts for
exact input, code, formula and proof hashes.

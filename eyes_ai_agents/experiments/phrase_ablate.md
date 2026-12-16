# N2219. Which template assumptions matter?

Retrospective sensitivity analysis, full W1 E2 E1 bodies from raw 1 to end. Zero-based header-inclusive coordinates. No new ciphertext. These hypotheses were chosen with the returns already visible. Retaining those returns by construction does not supply independent evidence of equal plaintext. Nothing here identifies any of the other six panels.

## Same single-cell information

Take N2213's 317 reads. Count the equality links needed to connect each token class by a tree, not all pairwise edges. Each read has a fixed input slot followed by an input-selected fixed permutation, from a common reset.

| Input template | Classes before allowing accidental matches | Links | Forced cells |
|---|---:|---:|---:|
| N2213 full | 87 | 230 | 141 |
| Untie the first W1 X and E2 Y from their later copies | 100 | 217 | 141 |
| Shared opening plus matched returns only | 171 | 146 | 141 |

For the last row, start with the shared first 24 body inputs. Whenever the full template contains two copies of the same substring and both copies repeat a card between their endpoints, identify corresponding inputs throughout those two intervals. Close under transitivity. Discard all other links. The 171 classes may share slots and do not imply an alphabet of that size. The only post-opening return intervals crossing into X or Y are W1[54,60) with [84,90), and E2[57,63) with [92,98). Neither reaches the first X or Y.

Fix each template and hide each cell in turn. All three produce exactly N2214's 72 prefix and 69 return determinations. The old second keys for the other 176 cells still apply by relaxation. This comparison concerns individual outputs only. A less restrictive template can also allow additional joint changes and more possible values per cell.

## A single lost link changes the shuffle conclusion

Keep every full-template tie except split E1[51] and E1[79] together away from the W1/E2 counterparts. This removes one connecting link. The forced set is still identical and the return-only template is respected. E1[50] and W1[50] can now use precisely the same permutation. N2215's proof requires a common read at 51.

Take a saved N2213 key. At E1 raw 50 and 78 let h be its current read slot, and j the next. Slot h occurs only there. Make h apply the permutation of W1 raw 50. Read the required next card from its new slot x, if unused. Give x the permutation restoring the original two-step product. Reject any guard violation. Out of 95 saved keys, 13 pass this particular construction. Three use exactly 37 slots, ten use 38. The original 36-slot keys extended to 37 are indices 29, 38 and 79. Both changed reads in each tape use the same new slot. Independent forward card tracking checks all 317 outputs, shared reset, no adjacent identical inputs, permutation bijections, and every possible no-double landing. These are deliberately flexible constructions, not two-shuffle fits.

## Two-shuffle test

Separately assume two shared moves A and B, ordinary A for the opening 24, and structural no doubles. Use N2215's necessary tests. All schedules with up to three marked template tokens fail (41728 full, 73227 split, 529544 return-only). The same marked token can account for several uses of B. The 202 full four-token schedules use B 9 to 16 times. Comparing token counts alone is misleading.

For exactly four actual uses on the return-only template, any remaining possibility must mark four singleton tokens. Of 6438740 choices from 113 singletons, only 2017465 touch at least one of the ten W1 or E1 singleton positions before raw 33. Without such a change, equal input at 33 would have to emit the same card. The rest were tested exhaustively. 8028 schedules pass necessary closure. Every one puts exactly one use in W1[60,64). Only 144 use B at E1 raw 50. These are counts of candidates, not probabilities or physical solutions.

If A is an 83-cycle, normalize it to +1. Between B steps a card's slot minus elapsed time stays constant. Relative coordinates imposed by equal reads cause a guard conflict for 4840 candidates, leaving 3188. With a nonzero cut and an extra adjacent packet exchange on B, the extra offsets are contained in {0,a,b}. N2218's relaxed propagation rejects all 10587348 combinations of these schedules and offset sets. Thus the packet exclusion survives losing 84 links for at most four actual exceptional reads. This is a different budget from four marked tokens. Five or more actual uses remain open in the weaker model.

## Reproduction

Compile phrase_ablate.cpp and phrase_offset.cpp with g++ -O3 -march=native -fopenmp -static to the matching exe names in tmp. Run python -B experiments/NAME.py for phrase_ablate, phrase_repair, phrase_four, phrase_wheel and phrase_weak in that order. JSONs contain hashes, templates, keys or schedule details. The binary filter retains 16 generated examples per template and agrees with sampled Python folds. The wheel and packet filters each check 64 generated examples at known parameters. These are consistency checks only.

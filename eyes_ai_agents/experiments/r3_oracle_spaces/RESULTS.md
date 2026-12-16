# Known-space calibration and exact tests of output-space markers

All experiments use the R3 mechanism, with one permutation after a read from slot zero and a fixed rotation otherwise, an arbitrary shared initial deck and a common reset before raw 1. No ciphertext isomorphism is treated as a repeated plaintext word. All raw indices are zero-based, header-inclusive and half-open.

## What known spaces reveal

Use 32 fresh planted width-37 samples, eight per surviving trigger family, all at stride 37, with the locally available word generator and random initial decks. The slot order is fixed to space, English a-z, and digits for these controls. Training reveals only which positions were spaces, on one to seven panels, from the first seven in engine order. The final two panels and their space positions are withheld for recovery. Once the training space positions are given, all slot trajectories are known and each ciphertext label demands membership in a set of initial slots. A perfect matching chooses a common deck. An optional generic English single-letter frequency cost is additive over those label-slot assignments.

| Panels with known spaces | Median deck slots determined by the constraints | Exact deck by frequency cost | Both held-out panels exactly decoded |
|---|---:|---:|---:|
| 1 | 17 | 0 / 32 | 0 / 32 |
| 2 | 32 | 0 / 32 | 0 / 32 |
| 3 | 49.5 | 4 / 32 | 4 / 32 |
| 5 | 80 | 23 / 32 | 23 / 32 |
| 7 | 83 | 26 / 32 | 27 / 32 |

At seven panels an unweighted matching recovers the true deck and decodes both held-out panels in 24 cases. All 384 sampled single-position changes to the supplied training mask are incompatible with any starting deck. Decoder replay and exhaustive tiny assignment tests check the calibration. The controls do not supply space positions, English, or a slot ordering for the Eyes.

## Tests on the Eyes

Test 158 explicit nonconstant space-marker rules. These include each singleton output label, the pair 0 and 27, and every distinct split selecting a subset of directions of one canonical base-five digit, counting both choices of which side means space. This is a deterministic verification over the previously exposed corpus. For all 188 unresolved settings from N1061, try every rule at the maximal window. All 29,704 combinations cause an empty initial-slot domain, the deepest at flattened body index 157. Testing the maximum also covers any narrower windows. Independent code reproduces the exact first failure on 64 selected cases and the deepest case.

In a separate conditional relaxation, grant any fixed division of output symbols into space and non-space, rather than a chosen direction rule. At 28 body cells per panel, the shared prefix search excludes 13 of the 188 settings, nine tail reversals, two Mongean and two inversion. All 13 reclose with the branch order reversed. The other 175 reach the node cap. Four physical controls generated under arbitrary static output classifications return verified prefix fits. The additional 13 exclusions require an output label to always have the same space status. The general R3 settings can still map a label to both space and letter at different times.

The replay auditor initially used a frequency table with only 37 entries when auditing wider target masks. Padding the out-of-alphabet cost corrected the checker, and rerunning the width-37 controls gave identical results. The finite target scanner used no frequency score. Receipt hashes pin the code, inputs and outputs. No plaintext or historical key was recovered for the Eyes.

# Ordinary GAK coverage map

Scope is a deck of 83 unique cards, one fixed position permutation per input, then emit the top card. Each input has a distinct source head so decoding is deterministic. Universal prevention of doubles restricts heads to positions 1 through 82. An alphabet of size K selects K such positions. No letter names are required.

## Specify a construction

| Coordinate | First choices |
|---|---|
| Initial deck | In order, explicit fixed order, seeded shuffle, arbitrary unknown order as a mathematical bound |
| Between panels | Reset to the initial deck, continue from the final deck, derive a new deck from the initial deck, freshly shuffle an ordered deck from the continuing RNG stream |
| Operation for head h | Swap h with top, then apply a permutation R_h of the 82 lower positions. Try identity, one common R, a few shared R values, or one R per head. |
| Source of the lower permutations | Fixed named move, formula in h, seeded generation, unrestricted unknown table as a bound |
| Read heads | All non-top positions, a fixed interval, a scattered shared subset, or measure the minimum number required without specifying a subset |
| RNG wiring for seeded components | Generator, seed interval, shuffle routine, draw order for components and panels, any inter-panel draws, panel order |
| First cell | Encrypted from reset, or external with body reset. A header that selects a deck needs its own explicit rule. |

The swap decomposition covers every position permutation that brings h to the top. Undoing the swap leaves a permutation fixing the top. Coordinate choices can overlap. A reset to the same seed can generate the same deck each time. Count equivalent constructions once.

## Evidence and scheduling

Attach the exact width, framing, reset, ciphertext coverage, weak alignment policy, tested parameter range, plant result and verdict to each marked box. Keep exact exclusions, compatible fits, completed finite scans, capped runs and unexamined boxes distinct. A weak alignment score is a measurement unless equality was explicitly required. Both framings use raw zero-based coordinates.

| Slice | Current evidence |
|---|---|
| Pure top swap, no lower motion, common start | Only the top and K heads can ever contribute cards. All 83 labels occur in both framings, requiring K at least 82. The argument includes every seeded common deck. |
| Same operation, separate starts | W4 contains 68 labels in both framings, requiring K at least 67 even if every panel gets an arbitrary deck. This is a lower bound. |
| Top swap with fixed lower rotation | N138 maps the 82-card reserve-rotation construction at a 26-head cap. Compare conventions and width before extending coverage. |
| Affine whole-deck base before top swap | N09 and N207 cover different reset and width conditions. Operation order matters. |
| Seeded shared deck and two anonymous seeded updates | N1356 covers 64 seeds under universal no doubles and both framings. Its two updates are shared whole-deck moves with separate reads, a neighboring XGAK model. |

## Seeded lower-deck updates tested on the exposed corpus

| Update and reset | Evidence |
|---|---|
| Separate seeded lower permutation per head, shared seeded deck | N1349 covered 64 seconds. Seven-panel minimum width 81 or 82, depending on framing. |
| One shared rotation, seeded common deck | N1350 covered all 82 strides on 1,024 decks. All nine panels required at least 81 heads. N1352 covered two historical weeks using the E4/E5 offset score, with a maximum of 10/40. |
| One shared rotation, different panel starts | N1353 covered fresh shuffles and cumulative single swaps in the same two weeks. Best E4/E5 offset score 10/40 for both. |
| Shared arbitrary seeded lower permutation | N1354 covered three draw schedules in the two weeks. The best combined score on the two passages was 11/61. |
| Two rotation steps selected by unnamed heads | N1360 covered all stride pairs and every class assignment on 1,024 common starting decks. Relaxed upper bound 18/61. |
| Arbitrarily many rotation or reflection classes | The ring-group experiment covered the two weeks with a common seeded starting deck. Relaxed bounds 34/61 for rotations and 35/61 with reflections. A freely chosen relative state after each mismatch makes the bounds generous. |

Different scores and seed ranges address different questions. A fitted key attains its reported score. A relaxation can bound agreement without constructing a single globally consistent update table.

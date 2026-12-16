# Single-field semilinear actions through 256 points

All finite-field actions of the form x -> a*x^(p^e) + b fail the three full passage correspondences H3, H5 and H1 on every field with at most 256 elements. Here p is the characteristic, a is nonzero, and a, b and e may differ between the three maps. The chart injects all 83 observed labels into field elements. Unused field elements are allowed and the maps may carry an observed code to an unused value. An equal-input interpretation that implies one relative action throughout each passage is conditional.

Fields smaller than 83 have insufficient room. Prime fields have identity field automorphism, so the preceding integral metabelian obstruction applies. The six remaining prime powers in range are 121, 125, 128, 169, 243 and 256. The enumerator rejects all six with both the original maps and the inverses in exchanged generator order. H3 and H5 alone have explicit witnesses on each of those fields. Coordinates are zero-based, header-inclusive and half-open. H3 is E4[68:102) with W4[71:105), H5 is W1[29:57) with E2[34:62), and H1 is E2[39:71) with E2[74:106). All 1036 corpus cells were already exposed. This is a conditional fit with no prospective plaintext prediction.

## A boundary with arithmetic modulo 83

On the single chart in window_15_24.83, the maps for H3, H5 and the H1 fragment are respectively 4x+1, 56x+3 and 33x+16 modulo 83. This fits H3, H5 and E2[54:63) against E2[89:98). Relative to the previously isolated seven cells it accepts two further cells on the right. One adds the new map edge 77 -> 8. The other repeats 10 -> 5, already required by the seven cells. All 83 residues occur on the chart.

Starting from the seven cells, adding the left neighbor 49 -> 23 makes every modular-affine chart impossible. Adding the correspondence 60 -> 54 two positions beyond the seven-cell right endpoint also makes every such chart impossible, even when the two intervening cells are omitted. These two edges therefore give a precise boundary on either side of the core. Maximal contiguous extension containing the seven cells under arbitrary refitting is uniquely the nine-cell interval above. Monotonicity covers its supersets. The two implications apply to scalar affine arithmetic modulo 83. Only the full three-map exclusion was checked across all six extension fields.

## How the enumeration works

Normalize a nonloop edge in the largest H3/H5 component to 0 -> 1 by an affine change of chart. The first translation is then fixed to 1. Every choice of the first two Frobenius exponents, multipliers and remaining translation is covered. Simultaneous Frobenius conjugation fixes 0 and 1, so one representative of each pair of multipliers suffices, while the remaining translation is still exhaustively enumerated. For given first two maps a connected component propagates uniquely. Reject collisions and contradictions. Three edges of the full third map lie entirely within the 23-label component. For each third exponent, the first two such edges uniquely determine its multiplier and translation by field division. Propagate the rest and, if necessary, enumerate starting values for all disconnected components before completing the injection. Small-window tests with fewer than two such edges explicitly enumerate the remaining third-map parameters.

| Field size | First-two-map cases before Frobenius symmetry | Candidates reaching the full third-map check, forward order |
|---:|---:|---:|
| 121 | 6,969,600 | 17,268 |
| 125 | 17,298,000 | 37,737 |
| 128 | 101,161,088 | 283,647 |
| 169 | 19,079,424 | 45,388 |
| 243 | 355,776,300 | 745,450 |
| 256 | 1,065,369,600 | 2,331,040 |

Both orderings share the propagation implementation. Each field has its own synthetic chart and three semilinear maps; the search recovered a compatible chart in all six cases and each recovered witness was independently replayed. check.py reconstructs field multiplication by polynomial reduction and checks every byte of the lookup tables against the search inputs. It also verifies the prime-field chart and the exact cases covered. The stop rule for the plants was first compatible witness. No planted key uniqueness or cipher rarity follows.

The initial binary run used a separate polynomial and was superseded by the all-field enumeration. A first attempt to launch the seven-cell prime case lacked its input file; that process was stopped, input validation was added, and the successful logged runs use the regenerated input. result.json pins inputs, planted and fitted keys, executable source, and outputs. The chart and three relative actions describe local passages. They do not specify a common initial state, a per-letter update, or a plaintext for the nine full panels.

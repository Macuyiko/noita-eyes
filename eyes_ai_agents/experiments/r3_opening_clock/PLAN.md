# Cross-branch coincidences and exact R3 opening clock horizon

Use the full Eyes corpus. Compare only panel pairs in different groups:
E1/W1/E2, W2/E3/W3, and E4/W4/E5. In raw [3:25) and [37:59),
exclude the original shared body prefix separately for every pair.
Count literal matches at the same offset. The construction inference
is exploratory because the windows were suggested after seeing the data.

For the main control, circularly shift each cross-pair's second residual
slice without shuffling the symbols, preserving both slices and their
length. Couple the shifts by assigning three group phases and using
their difference for each pair. Enumerate all 22^2 assignments with one
group fixed. Compare additionally with the exact expectation under a
uniform phase for each pair, with no independence assumption. The
phase ensemble is a sensitivity check, not a significance test that
conditions on every opening feature.

Separately, test a shared R3 clock before the first trigger, from raw
1 onward. For widths 27 and 37, exhaust all normal rotation strides
that forbid a repeated output after a normal move, regardless of the
next head. Label domains are intersections of possible root slots
over all appearances, with arbitrary shared permutation. A perfect
matching is necessary and sufficient for an all-normal prefix. Use all
nine panels jointly as well as each of the three groups in isolation.
Report the largest all-normal horizon and store a matching or a
Hall-deficiency certificate at its boundary. No character alphabet,
actual trigger count or plaintext must be inferred.

Calibrate on full-shape arbitrary shared decks containing planted
all-normal openings and verify every returned witness or deficiency
using a second implementation. All Eyes windows are exposed.

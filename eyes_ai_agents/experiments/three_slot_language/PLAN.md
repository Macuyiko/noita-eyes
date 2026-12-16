# Test shared meanings on the full three-slot witness

Freeze N1003's complete chart, nine independently fitted entry decks,
all 1,036 codes and the 93 selected input ties. Reuse N1003's two leaf
families. On E1, W1, W2, E3 and W3, allow independent permutations inside
each interchangeable leaf family that preserve that panel's used-code
set. Fix E2, E4, E5 and W4 so that all 93 ties survive. Every selected
permutation must reproduce the original ciphertext with the correspondingly
permuted starting deck. A single homophonic code-to-character mapping
applies after those permutations. This tests a family of fitted code
words, with no claim that it contains the author's original words.

Reuse the pinned four English and Finnish Markov/KL model definitions,
with and without spaces. Fit on each panel's first two thirds and use
the remaining third only for frozen character and score evaluation.
Selection is by training score only. Calibrate on two known plaintext
plants per mode sampled from the withheld end of the cached language
texts. Use the same panel lengths, at most 37 input codes, the same
independent leaf gauges, and exact copies of the specified tied spans.
Require at least 90 percent frozen character recovery on both controls
of a mode before evaluating the target for that mode.

For each mode that passes, compare with four controls that independently
rename non-leaf, nonadjustable codes within each of the five free panels,
preserving the other four panels, the used-code sets, every within-panel
equality pattern, and all 93 selected ties. These are language-score
controls and need not represent physical alternative decks. Apply the
same eight restarts of 250,000 proposals, fixed move mix and temperature
schedule everywhere. Use six Numba threads across independent restarts.
Verify mutation scores, exact physical replay, and frozen decoding
independently. The target split is retrospective since the code words
were fitted using the whole ciphertext. No book is proposed as an
original source. The only analysis ciphertext is data/corpus.json.

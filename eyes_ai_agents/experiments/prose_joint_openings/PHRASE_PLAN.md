# A different attack: guess an interior phrase, not an opening or a deck

Given the R3 normal rotation, alphabet, separator and trigger permutation,
an entire proposed plaintext substring fixes its ciphertext repetition
pattern, even at an unknown position in the message. Proof: the entry
deck is a bijection on the outputs of the same substring encrypted from
identity. Each consistent observed label pins an entry slot. This is the
known-relative-frame observation, used here to retrieve *short cribs at
all offsets across books* rather than seek a complete source assignment
(N251/N277/N313) or rank only the opening (N1166/N1178).

Freeze both earlier actions/stride 37 and the 27-head alphabet; try both
on every panel, pooling identical phrase readings. Cache all length 12,
16, 24 and 32 continuous fragments of Holmes at all character offsets:
no guessed alignment, word-boundary assumption or LM shortlist. A proposed
crib must be the *only distinct candidate text* across both actions for
that window (many source offsets for identical text count once). Do not
count a fitted pattern as a recovered phrase. Emit raw exact/false/absent
counts by length, training/reserve and truth-in-index, and a frozen primary
reading per panel: longest singleton first, most repeated cells next,
lowest raw offset last. Overlaps are not replications. Truth is evaluation
only. All previously inspected data are retrospective.

Test an in-index calibration (one new set of nine independent Holmes
passages per action; seed 118331/2; independent initial deck each panel)
and the two new unspliced out-of-book controls in natural_scope.json. Use
an identical whole-corpus source index on each. A globally relabeled
control must preserve every candidate. A stronger wrong-source null uses
the same two actions and index with symbol order of each body reversed,
preserving histogram, no doubles if originally absent, and the pattern of
each reversed copy. Presentation split first seven vs reserved W4/E5,
never fit on either. Require >=5/7 correct primary training readings and
both reserve readings correct on *each* in-index calibration, and at least
one correct primary reading on *each* out-of-book reserve with zero false
reserve primaries, before using this method to propose any actual Eyes crib.
If source coverage is sparse, measure oracle coverage independently. Count
whole words or phrases as correct only at 100% exact character identity.
No controls regenerated after checking these thresholds. Budget 180 s per
native index and a single pass per book/action; no widening on failure.

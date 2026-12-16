# N2151. Binary gap classes without a numerical card chart

Raw zero-based starts E2 45, E2 80, W1 40, W1 70. One 83-card deck
per passage with arbitrary entry. Two shared arbitrary permutations
P0,P1 send OLD positions to NEW positions after reading an input at its
fixed head. A head always chooses the same permutation. No West insertion
assumption. The nine equal-input columns are a subset of the consequences
of the 60 repeat-supported ties, not observations. All data exposed.

    offset  0 1 2 3 4 5 6 7 8 9 10 11
    label   A B C . D C . A D . B  E
    gap           u     v     w

Letters are different ciphertext labels within each row. Dots have
arbitrary inputs. Each gap word uvw records only the three shuffle choices.

## A class constraint

If two copies differ at a single update between two reads of a repeated
label at shared heads, the rows must agree on that card's movement at the
update. The card starts and ends in the same slots in both copies and
the surrounding common permutations are invertible. This reasoning can
track several distinct labels at once.

Zero shared movements forces identical gap words, using C across u,
D across v, then B across w. With one shared movement, u cannot differ
alone relative to v, since C and A would both need agreement at u.
Likewise if only v differs, A and D would both need agreement at v.
Consequently u XOR v is constant across the four copies.

## Predicting a repeated input

Suppose there is exactly one shared movement x to y and at least three
distinct gap words. Both u and v vary. Two copies have the same u,v but
different w. C across u, D across v, and B across that w must each
use x to y. Hence the card at y moves to head 5 under the class read
at 4, and to head 8 under the class read at 7. Here head j means the
input index at offset j. The third use gives head 10 = y.

If every input pair must avoid a double, the class of head 10 must
differ from those at both 4 and 7. Otherwise 10 followed by 5 or 8
(named by offsets) could repeat the same card. Binary classes therefore
force 4 and 7 to choose the same permutation, so heads 5 and 8 coincide.
This ties E2 raw 50,53,85,88 and W1 raw 45,48,75,78 to one input.

Five physically replayed 37-head examples in gap_agree.json show the
limits. The four words 000,001,110,111 coexist with one shared movement
and universal no doubles. Two shared movements or just one unsafe ordered
pair allow the same words with different heads at 5 and 8. Two words
000,110 also allow different heads. Zero shared movements allows distinct
gap inputs all choosing the same classes. These examples use private
entries, not continuous keys for both panels.

## A necessary filter for candidate row pairs

Write a for the common class at 4 and 7, b for that at 5 and 8. The head
at 4 is f = inverse(Pa) inverse(Pb) x by tracking D to gap v. B must
occupy that very slot at time 7 since it reaches x by time 9 under the
same two moves. A is at head 7 then. Both cards must trace back to the
same respective positions just before u under both allowed (u,v) choices.
Test both parities, the classes at 0,1,2,4,5, all possible heads at 7,
necessary class consistency, no doubles and the return pattern. The
positive four-word key passes. The check relaxes all other head choices.

Of 20000 independent uniform pairs conditioned on exactly one shared
movement, 903 pass. This is filter selectivity under the stated conditions,
not a probability that the observed inputs have three gap patterns. Pair
samples do not impose global 37-head capacity. Neither class variation nor
the number of shared movements is established for the Eyes.

Run uv.exe run --no-project --with scipy python -B experiments/gap_agree.py
and uv.exe run --no-project python -B experiments/gap_agree_screen.py.
Both JSON files include hashes. The generator constructs feasible examples
and never uses unsuccessful construction attempts as exclusions.

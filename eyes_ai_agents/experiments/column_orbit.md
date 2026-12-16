# N2171. A four-copy clock has six unavoidable split columns

Retrospective. All data exposed. Raw zero-based inclusive of headers,
half-open ranges. For i in [32,57) use the four cells W1[i], E2[i+5],
W1[i+30], E2[i+40]. Call i intact if all four inputs coincide.

Assume common entry and a time-only shuffle repeated every five steps,
with fixed injective input positions. No guard and no bound below 83 on
the alphabet. For equal inputs at equal phase the later ciphertext
must be F^d of the earlier, where d is elapsed steps divided by five
and F is one permutation on labels. Indeed the prefix mapping positions
back to original cards is the product for complete periods followed
by that for the partial period. The partial product cancels.
Use just the 47 repeat-supported same-phase ties in H1,H5,W1S,H6.
Omit the 13 H3 links at lag three. No actual plaintext is known.

## A short failed prediction

W1[41] to E2[46] gives F(44)=13. W1[44] to W1[74] gives F^6(19)=13.
Both relations have second supports at 50 and 48 respectively. Thus
F^5(19)=44. If E2[41]=19 and W1[66] encode the same input, that
forces W1[66]=44. Its observed label is 33. This is the only direct
extra call from anchored phase differences among the 15 optional
columns. The endpoints of the failed call are outside the 47 ties.

At 46, W1[46] and W1[76] would give F^6(13)=21. But F(44)=13,
F^6(44)=46 and F^2(46)=72 imply F^7(13)=72, whereas F(21)=40.

## Exact bound and attainment

Ten columns are already tied. Any intact optional column contributes
powers 1,6,8 from its first card. Propagate integer offsets along edges.
The orbit length divides every cycle error. Distinct labels cannot
occupy equal offsets modulo their cycle length. In particular a collision
modulo the gcd of nonzero errors is fatal, as is literal offset equality.
Minimal failures of this test relative to the 47 anchors are

    36 | 46 | 32 55 | 33 37 | 33 49 | 33 53 | 38 52 | 52 54 | 54 55 | 32 38 54

Exhaustive hitting sets require six split columns. Six minimum sets,
all containing 33,36,46, attain 19 intact columns. Each was packed on
a single 83-cycle, which also proves sufficiency here for the unrestricted
permutation optimum. With the saved deck read at (head+floor(t/5)) mod
83, the replay checks all 1036 observations and the specified ties.
The arbitrary input positions on untied cells carry no language evidence.
The split count concerns columns, not number of edited letters.

## Masking and controls

For each of 12 columns without any anchored cells, drop the entire
column and maximize intact remaining columns. For every directed pair
give the donor label and require all maximizing subsets to agree through
a determined path of powers. The calls assume the tested input pair
matches. No search for extra calls from finite packing constraints.
Six calls over three distinct columns, zero correct. All 48 distinct
best subsets across these runs and the full run have physical decks.
The general-permutation necessary check gives the same optimum subsets
and these same calls. Selection of windows and anchors used exposed data.

99 controls independently permute the 12 unanchored cells in each copy,
preserving inventories, checking neighbors and retaining exactly the
same repeat-supported cell pairs. Same 83-cycle component search and
call rule. 50 score 19, 11 higher. Two correct out of 586 calls.
Control scores are modular component upper bounds without final deck
packing. 16 constructed dense clock examples (seed 2171) attain 25
and correctly call all attempted positions. They test propagation,
not blind recovery on similarly noisy plaintext.

Run Python -B experiments/column_orbit.py then column_powers.py
in the same directory. Adjacent JSON records hashes, witnesses and masks.

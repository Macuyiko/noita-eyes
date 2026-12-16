# Forced repetition in the 27-meaning two-table fits

Every 27-meaning selector from N1138 forces a run of at least
**23 consecutive identical meanings**, regardless of how its two
tables are completed. Across these selectors, one forced meaning
also covers at least **719 of the 1,018 scored cells**. Allowing
any one equality to fail and admitting newly compatible selectors
reduces those lower bounds to **14 consecutive cells** and **656
cells overall**.

## Exact test

Use the full observed corpus and N1138's 45 baseline selectors,
with zero through three exceptional predecessor labels. A chart
entry is identified by the selected table and the current eye.
Apply the 178 proposed equalities to these entries. Every pair in
the same connected component necessarily decodes to one meaning.
Completing a chart can merge components and cannot split one.
Count consecutive cells from one component within each panel, and
all cells belonging to the largest observed component. Score the
explicit raw [2:n) views of all nine panels, so both treatments
of the first eye have identical predecessor states in scope.

Removing one tie can raise the maximum number of meanings
available in both tables by at most one. The exact filter for the
one-deletion test can therefore discard every selector whose
original capacity is below 26. There are 1,539 distinct Eyes
selectors at 26 or above, up to exchanging the two table names.
The audit tests all 178 possible individual deletions for each.

| Equality policy | Admitted cases | Minimum longest run | Minimum largest component |
|---|---:|---:|---:|
| All 178 ties | 23 selectors | 23 | 719/1,018 |
| Exactly one tie removed | 18,491 selector/deletion pairs | 14 | 656/1,018 |

The two minima within a row can occur at different selectors.
One full-tie selector attaining run length 23 forces E4[81:104)
to decode as one repeated meaning. Allowing deletion of the tie
E4[75] = W4[78] permits an attaining run of 14 in E2[84:98).
The remaining alignments still force that run. In contrast,
retaining only the 85 early ties on the same 23 original
selectors gives longest forced runs of 3–5 and giant-component
coverage of 126–219 cells. The severe collapse results from
enforcing the late ties in the same tables.

## Calibration and interpretation

The two N1137 physical controls use the same lengths and alignments.
At their known state rules, the longest forced runs have length
two, matching their literal plaintext runs. Their largest forced
components cover 208 and 206 scored cells. This is a known-key
check of the calculation. The preserved-path shuffle receives the
full selection procedure and has no candidate at original capacity
26, so removing one tie cannot make its capacity reach 27.

The complete cached normalized English Grimm reference has no
same-character run longer than two, and the cached Finnish prose
reference has none longer than three. Spaces are collapsed before
comparison. Thus neither reference can supply a direct character
reading under any of the admitted cases, even allowing one false
tie. The comparison concerns these references and this decoder.
Encoded control symbols, padding, a separate coding layer or a
different alignment policy could change the meaning of repeated
symbols.

The selector and all 178 hypotheses were previously exposed. The
independent audit reproduced 8,583,120 filter descriptions and
275,481 selector/policy checks, all forced extrema and the source
measurements. Positions are zero-based, header-inclusive and
half-open. The full `data/corpus.json`, dependencies and result
files are hash-pinned. The surviving 27-meaning witnesses remain
compatible with the ciphertext as abstract codes. They give no
ordinary direct-text lead under the tested policies.

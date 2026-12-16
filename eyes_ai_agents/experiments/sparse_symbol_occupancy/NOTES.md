# 0 and 27 really are the two once-per-panel symbols

This is a retrospective descriptive check of the user's observation, not a
substantial fitted search or a test that establishes a special token.

In all 1036 corpus symbols, **only 0 and 27** occur at most once in every panel.
Zero occurs **six** times, not five: E1[32], W1[32], E2[78], E3[128], W3[77],
W4[43]. The earlier community list omitted W3. Symbol 27 occurs three times:
E4[0], W4[35], E5[33]. Its E4 occurrence is the first, conventionally called
header, cell; header semantics remain unknown. Positions are zero-based and
header-inclusive. These are symbols under the documented trigram convention;
zero is the 000 trigram, not every individual forward-facing eye.

Rarity matters. Conditional on exactly six uniformly placed occurrences in
distinct corpus positions, the chance that all lie in separate panels of the
actual lengths is about **11.3%**. For three occurrences it is **69.1%**.
The calculation is the sum of products of the selected panel lengths divided
by choose(1036,count); independent dynamic programming and panel-subset
enumeration agree exactly. This isolates occupancy given count.

This uniform-placement illustration does **not** preserve the observed cipher
structure and is not an appropriate significance null for the actual puzzle.
In particular, it is not a corrected global p-value, nor a contradiction of a
different explicitly specified unconditional uniform-83-symbol calculation.
It shows why a small probability from assuming equal frequencies for all 83
symbols should not be presented as evidence specifically for non-repetition,
without separating rarity, placement, selection and cipher dependence.

Zero is still a live candidate for a special role. A separator/end-marker
reading must explain its absence from three messages and its internal positions
in the other six. Neither this census nor the tutorial Rubedo association
establishes that reading. The two properties should remain separate: rarity is
observed; a semantic marker role is a hypothesis.

`run.py` reads only the sole full corpus, checks independent count methods and
both exact occupancy formulas, and records current input/code hashes in
`result.json`. No key, alphabet-size cap, plaintext, language, or mechanism is
inferred. No statistical significance, likelihood ratio or prediction is claimed.

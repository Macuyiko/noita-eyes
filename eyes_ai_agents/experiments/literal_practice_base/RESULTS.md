# Literal practice shuffle: no coherent Eyes readout

Unsolved. This exploratory test produced no recovered plaintext or historical key.
The two fresh planted diagnostics recovered 348/348 and 347/348 reserve characters.
The complete actual and control outputs (18 strings, 2054 characters) were reviewed
and were incoherent. Actual reserve score was -5.181282 per character, control
-5.027152; these are model scores, not probabilities of a solution.

## Fixed hypothesis and scope

The pinned public practice implementation supplies identity reset and
F(i)=3*(i+26) mod 83. For selector j, its update is P_j[i]=F[swap(0,j)(i)],
followed by emitting the new top. Every panel resets at raw position 1;
raw position 0 is external metadata by hypothesis. The analysis loads all
1036 corpus cells and models all 1027 body cells. Coordinates are zero-based,
header-inclusive, half-open. Prefix fitting uses 679 cells, reserve scoring 348.
All actual data were previously exposed; this is not blind evaluation.

N09 already excluded the original small-selector affine-reset model (at most
42 distinct selectors). This test instead permits all 82 non-stuttering selectors
to map homophonically to lowercase English letters, digits and space (37 symbols).
Selector 57 is the no-change selector and does not occur here; its character is
unidentified. This extension is neither the original practice cipher nor an
established Eyes mechanism. The practice source has no demonstrated creator link.

Exactly four fits ran: two fresh known-key carriers, actual, and the unchanged
N242 structural control. Each received eight starts of 250000 proposals; all
32 starts finished. Diagnostics were prospectively diagnostic, not admission
gates. Keys were frozen after prefix fitting before reserve scoring. No shuffle,
initial-state, header or language variants were selected after evaluation.
PLAN.md and result.json preserve seeds, source offsets, maps and input hashes.

The control preserves raw counts, bigrams and repeated-fourgram multiplicities;
the transformed selector histograms need not be preserved. One control is not
a statistical null distribution. Isolated English fragments in either output
do not establish a crib. Failure here does not exclude a general deck family.

## Checks and limitations

Independent inverse-position code replays the composition and all body cells,
16 random codec fixtures (16432 cells), both planted carriers, all 32 retained
maps and scalar Counter language scores. The language-model builder and tables
are shared with the producer; stochastic trajectories and global optimality
were not independently certified.

The explicit Rust composition helper was fetched after fitting and confirmed
the formula already frozen from the source documentation. No parameter or output
changed. Original and post-definition receipts are retained. Source retrieval
does not authenticate historic puzzle authorship.

The first checker incorrectly required exactly the same map to maximize scalar
rescoring as native floating-point scores. Native/scalar rounding can reorder
ties. That checker is preserved as check.failed_exact_scalar_selection.py.
The corrected check requires the frozen map to be a retained map and within
1e-6 of the largest scalar score. Exact native tie order is not reconstructed.
No fit or result changed. check.json reports PASS.

Result SHA-256: b83447f5dfc9a81f2908042130fe1519e17343e64728d681cd6a78c8eef0675c

Checker SHA-256: 07465b7c1cc3cb18985febdee804183db6f20be4110dbc230100323986beff85

Post-definition receipt SHA-256: 6436eca76b8fa92cf28d88bf7b3ea80228bbedaf51a8ceebf4bba32b4b963b20

Corpus SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276

This literal rule is parked. More nearby parameter guesses are not a justified
continuation of this result.

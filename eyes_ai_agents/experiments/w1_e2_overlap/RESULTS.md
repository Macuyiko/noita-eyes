# W1/E2: what the longer match adds

The ciphertext isomorph W1[29:57) ~ E2[34:62) has 28 cells,
21 distinct labels and seven repeat checks. It overlaps the known stutter
at W1[34:50), corresponding to E2[39:55). That 16-cell central
isomorph has 13 distinct labels and three repeat checks.

Of the twelve additional flank cells, four reuse pairs already fixed by
the central map:

| W1 cell | E2 cell | Observed label pair |
|---|---|---|
|30|35|21 → 40|
|31|36|19 → 49|
|50|55|44 → 13|
|51|56|26 → 16|

The other eight introduce new pairs. Thus the longer window adds four
actual consistency checks rather than twelve. All data were previously
exposed: these are descriptive checks, not fresh predictions or independent
replications. Extending by one cell on either side breaks isomorphism.
On the left the mismatch becomes visible later in the resulting scan;
it is still the added cell that creates the incompatible pair.

The E2 self-repeat has offset 35, but transporting this whole window to
E2[69:97) fails at relative offset 9. Shifting the W1 window by its
candidate second-copy offset 30 fails at offset 9 too. The known central
patterns therefore cannot simply be extended to four identical whole
28-cell repetition patterns at those fixed offsets. This is consistent
with the earlier Caboose flank audit; it does not reject its edited
central alignments or establish a plaintext insertion.

The raw glyph projection crosses row-pair boundaries at different aligned
positions: E2 enters raw rows 4/5 at canonical cell 52, paired with W1 cell
47, still in rows 2/3. W1 enters rows 4/5 at cell 52, paired with E2 cell
57. This relationship is not a single fixed translation of a rectangular
raw patch. Full coordinates are in result.json. No alternative reading
or geometric cipher is inferred.

The practical conclusion is to retain the W1/E2 relationship as an observed
overlap with four extra repeat checks. Do not add it as a mandatory fifth
equal-plaintext constraint, count its overlapping core again, or infer a
new language/key. It supports studying where repetition patterns diverge,
with the fixed-offset failures explicitly retained.

Full 1036-cell corpus; zero-based/header-inclusive/half-open coordinates.
Producer records exact corpus, raw, utility, plan and code hashes.
Independent pairwise-equality and raw-coordinate checker passes. No
stochastic search, fitted parameters, significance claim or unseen target.

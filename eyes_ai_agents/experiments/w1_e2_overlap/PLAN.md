# Descriptive overlap audit

Inspect the already exposed W1[29:57)/E2[34:62) isomorph, without
plaintext identities or a cipher model. Freeze its central overlap
W1[34:50)/E2[39:55), then classify the twelve flank cells as map hits,
new pairs, or conflicts. Enumerate only exact contiguous extensions of
these fixed alignments, and compare the E2 repeat and W1 second-copy
coordinates. Project all 28 pairs to raw glyph coordinates.

Budget: one standard-library descriptive pass, no fitting or significance
test. No holdout: all data previously exposed. No random controls required
for these exact identities; check the equality pattern separately using
previous-occurrence distances. This cannot establish independent evidence,
equal plaintext, a mechanism, or a historically new discovery. Corpus is
data/corpus.json, full 1036 cells; positions zero-based/header-inclusive,
intervals half-open. Record exact input/code hashes in result.json.

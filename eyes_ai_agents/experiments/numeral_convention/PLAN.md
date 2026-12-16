# Is the numerical convention identifiable within a small geometric family?

Model: retain the existing triangular partition and sequential order, but allow
all120 bijections from the five observed eye states to base5 digits and all6
orders of the three positions independently for upright and inverted triangles.
Exactly4320 candidates. This does not test different triangular partitions,
row traversal, arbitrary83-symbol codebooks, or whether the cipher is numerical.

Question: which candidates put every cell in0..82? The upper bound83 is a
previously exposed hypothesis prompted by the ordinary reading, not newly
discovered evidence. A unique candidate only identifies this conditional
representation; it does not establish author intent, cipher, or language.

Sole corpus: data/corpus.json, full1036 values, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Recover the three digits from those values. Use eyes.py coordinate metadata
solely to label triangle orientation; require its reparsed values equal the
sole corpus before using metadata. No replacement analysis corpus.
Coordinates zero-based/header-inclusive/half-open; omit no first cells.

Fit range compatibility on E1,W1,E2 only (320 cells), freeze all survivors,
then check all six remaining panels (716 cells) with no refitting. All data
previously exposed: this is retrospective, not blind validation. Budget one
complete enumeration, no bound optimization or further transformations.

Recovery: a constructed complete0..82 alphabet in both orientations, hidden
by a fixed nontrivial digit permutation and independent axis orders, must
identify the supplied representation. A constructed84-distinct-trigram
negative must admit no injection into83 values (pigeonhole). Control: one
global raw-glyph renaming, with exactly the same enumeration and split; the
transported survivor outputs must be identical. This is an invariance control,
not an independent null or p-value. Record every survivor and first failure.
Input, code, plan, coordinate-source and output hashes required.

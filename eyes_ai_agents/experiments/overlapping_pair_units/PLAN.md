# Frozen overlapping-pair interpretation

Model: every raw symbol v has a fixed ordered plaintext pair (L_v,R_v).
Consecutive symbols a,b require R_a=L_b. Alphabet size is unrestricted;
different raw symbols may share a pair (homophones). No position-dependent
readout, alternating codebook, omitted internal boundary, cipher state, or
reordering is included. Test ordinary first symbols (h0) and external first
symbols (h1), independently. A connected equality graph on all 166 endpoints
forces every decoded pair to be (x,x); this contradicts any nonconstant decoded
text, and contradicts an injective pair table. Multiple components leave the
interpretation unresolved; they do not establish a key or meaningful reading.

Budget: exactly two graph builds on training prefixes floor(2*n/3), and two
full-panel builds for disclosed descriptive extension. No fitting, source search,
parameter sweep, or language score. All 1036 raw cells loaded unchanged; reserve
348 cells cannot select a model/key, and is not historically unseen. All target
has been previously inspected. Coordinates zero-based, header-inclusive, half-open;
adjacency at i links R(row[i]) to L(row[i+1]); no cross-panel joins.

Controls/recovery: deterministic three-letter synthetic pair code using 83
homophonic labels, nine full-shape panels; known endpoint assignment must respect
every forced equality. A planted injective two-letter overlapping-pair example
must retain distinct endpoints; a deliberately incompatible fixture must collapse
them. Tiny exhaustive 2-letter assignments for up to three ciphertext types
check graph equivalence to pair-overlap equations. Sixteen global bijections of
all raw labels preserve all repetitions, copies, counts and adjacency; run the
same two graph builds on each (representation invariance, not a statistical null).
Independent checker uses union-find versus producer graph traversal, and verifies
every source-grounded spanning-tree edge and full endpoint coverage.

Input data/corpus.json SHA256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276

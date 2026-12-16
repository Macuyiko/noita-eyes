# Ordinary blank-and-tile grid reading fails a parity invariant

83 labelled tiles plus one blank would fill a rectangular 84-cell board. This
is a compact speculative construction, not an established author clue. It is
incompatible with the actual ciphertext if every output names the distinct tile
swapped into the blank in exactly one grid-edge move.

In E1, value 29 occurs at raw positions 7 and 21 with no intervening 29: gap 14.
On any bipartite move graph, consecutive occurrences of one tile must have an
ODD gap. Each swap changes the blank's bipartition colour. After its first swap,
the tile remains at the old blank vertex until its next swap, which requires
the blank to have the opposite colour from its colour before the first swap.
Thus the number of intervening output steps including the next swap is odd.
The witness encloses raw half-open interval E1[7:22), and survives removal of
the first cell. The initial layout and chosen moves cannot repair the parity.

The full census finds 246 even-gap consecutive-repeat pairs under h0, and 243
under h1 (the first raw cell explicitly external). These are multiple witnesses
to one exact obstruction, NOT independent evidence or probability estimates.
All nine panels are retained: 1036 cells; h1 explicitly uses 1027. Coordinates
remain raw zero-based/header-inclusive/half-open. No panel concatenation.

Before corpus evaluation, sixteen arbitrary-layout 4096-move 7x12 physical
fixtures pass, including legal undo moves. An actual triangle walk produces
ABA and fails the invariant: nonbipartite graphs are deliberately outside the
exclusion. Sixteen global label permutations preserve every observed gap and
failure under the same census. They are invariance checks, not statistical
nulls. No key, layout, plaintext, alphabet or language was fitted.

The independent checker uses occurrence lists rather than a running previous-
occurrence map, and inverse tile positions rather than the producer's mutable
board. It checks all saved raw gaps, 65539 physical fixture moves, control
censuses, initial-key hashes, corpus and plan/code/result hashes. All pass.
Fixture generation is not blind key recovery; all actual data were previously
exposed. This is a retrospective necessity test with no held-out prediction.

Exact exclusion: one blank, distinct tile identities emitted, one exchange per
output along a fixed BIPARTITE graph. This covers ordinary rectangular grids,
not triangular graphs, odd wraparound cycles, extra silent moves, multiple
blanks, coordinate output, row rotations or stateful ciphers generally. No
rescue variants or larger search follow. No mechanism, key or plaintext found.

Run run.py then check.py with `uv.exe run --no-project python -X utf8 -B`.
Exact input/key/code hashes and certificates are in result.json and check.json.

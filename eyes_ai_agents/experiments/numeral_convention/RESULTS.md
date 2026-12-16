# A conditional anchor for the numerical convention

Among4320 representations, the ordinary one is the only representation that
maps all cells of E1,W1,E2 below83. The permitted changes were all120 assignments
of the five eye states to digits0..4, and all6 position orders independently
for upright and inverted triangles. The triangular partition itself and the
sequential reading were held fixed.

Those320 training cells contain77 distinct ordinary values. Freezing the unique
candidate and checking the remaining716 cells succeeds, without changing the
key. The complete corpus contains all83 values0..82. The recovered convention
is center0/up1/right2/down3/left4, with the existing canonical position order
for each triangle orientation. No first cells were omitted.

This is a conditional representation result, not evidence that the author
necessarily used modular arithmetic, an83-card deck, or any particular cipher.
The bound83 was chosen from already exposed data. The evaluation is retrospective,
not blind, and there is no significance calculation. Arbitrary symbol tables,
other triangle partitions, and other row traversals were outside the model.

One complete synthetic alphabet, hidden under a nontrivial digit permutation
and different axis orders, recovers the exact supplied parameters. A negative
with84 distinct triples has no compatible representation. A global raw-glyph
renaming, with the same full enumeration, transports the actual survivor and
outputs exactly; this is an invariance check, not a random null. The independent
checker uses a factored enumeration over distinct observed triples, reconstructs
orientations from row lengths, and verifies that the complete0..82 interval has
only the identity digit/axis automorphism. Receipts bind plan/code/input hashes.

Practical consequence: retaining the usual digit values and within-triangle
ordering is justified within this small geometric family. This does not solve
the puzzle or validate its numerical interpretation outside that family.

Reproduce: uv.exe run --no-project python -B experiments/numeral_convention/run.py
and uv.exe run --no-project python -B experiments/numeral_convention/check.py.
All positions zero-based/header-inclusive/half-open. Full1036 corpus unchanged.
The checker's first launch stopped on the Windows default text encoding; using
explicit UTF8 for the legacy transcription fixed that read. No enumeration,
parameters, producer output, or conclusion changed; the current audit is fresh.

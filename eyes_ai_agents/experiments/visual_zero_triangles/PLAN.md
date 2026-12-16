# Is 000 unique as a visual triangle, or only in the chosen tiling?

Descriptive geometric gate, not a key search. In the displayed alternating
half-offset eye rows, enumerate EVERY elementary triangle of three neighboring
glyphs, including overlaps and triangles crossing the chosen row-pair boundary.
Coordinates: row r, column c embeds at x=2c+(r mod 2), y=r. A triangle has two
adjacent glyphs in one row and a glyph in the neighboring row at their midpoint.
Both up/down orientations; no wrap, phantom glyphs, alternate offsets or other
shapes. The retained east image visibly agrees with this stagger convention.

Question/falsifier: does the at-most-one-000-per-message property hold for all
such triangles? Multiple hits falsify only this proposed intrinsic visual
uniqueness, not special meaning of the canonical non-overlapping 000 symbol.
No claim that tutorial art actually specifies this geometric rule.

Budget: one full enumeration over the nine complete panels, no alignment or
reading-order fitting. Controls: explicit two-row 3+3 all-zero mesh has four
elementary triangles versus two in the canonical tiling; three 3-glyph rows
give eight; a nonzero glyph removes precisely its incident zero triangles.
Independent graph-clique enumeration must reproduce all triangles and zero
hits. These are mechanics/invariance checks, not statistical significance.

The sole analysis corpus is data/corpus.json (1036 symbols). Read the pinned
raw transcription only to obtain its verified row layout; re-expand every
glyph digit from corpus values at eyes.py coordinates and check exact coverage.
Use all3108glyphs without silent cropping. Record corpus/raw/layout-code/
runner/protocol hashes. Raw symbol positions remain zero-based header-inclusive;
glyph positions are explicitly named zero-based (row,column) coordinates.
All target/art previously exposed; no unseen split, key or language fitting.

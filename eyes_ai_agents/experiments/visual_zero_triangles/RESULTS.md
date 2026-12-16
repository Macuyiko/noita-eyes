# Six zero symbols, but 77 visual all-forward-eye triangles

**The once-per-message property belongs to the canonical non-overlapping
trigram tiling. It does not hold for all elementary visual triangles.** This
distinction matters if the tutorial's three eyes are being read as a pictogram
without an independently established tiling rule.

| Panel | Canonical zero symbols | All elementary 000 triangles |
|---|---:|---:|
| E1 | 1 | 9 |
| W1 | 1 | 12 |
| E2 | 1 | 13 |
| W2 | 0 | 5 |
| E3 | 1 | 17 |
| W3 | 1 | 4 |
| E4 | 0 | 6 |
| W4 | 1 | 7 |
| E5 | 0 | 4 |
| Total | 6 | 77 |

The total includes the six canonical zeros. Every message has multiple visual
000 triangles, including all three messages without a canonical zero.
These overlapping triangles are not independent occurrences for statistical
inference. No significance calculation or frequency-null test is claimed.

## Scope of the geometry

For each real glyph at zero-based row r and column c, use mesh position
`x=2*c+(r mod 2), y=r`, as in the displayed alternating half-offset rows.
An elementary triangle has a horizontal nearest-neighbor pair and a third
glyph in the adjoining row at their midpoint. Both orientations are counted,
including overlaps and triangles crossing canonical row-pair boundaries.
There is no wrapping, phantom glyph, fitted offset, rotation, alternative
reading order or shape search. Row boundaries are respected.

All 3108 glyph digits were re-expanded from the sole complete 1036-symbol
`data/corpus.json`. The pinned raw transcription supplies only a row layout,
and is verified against the full corpus; it does not replace the analysis
corpus. Raw symbol coordinates remain zero-based and header-inclusive. Listed
triangle vertices are separately named zero-based glyph (row,column) coordinates.
The retained east image was visually inspected and agrees with the staggering.
This does not authenticate original game-build provenance.

## Interpretation

A bare three-forward-eye triangle does not uniquely pick out one marked place
on each wall. To select the six canonical zeros, a pictogram interpretation
needs the canonical tiling or another distinguishing context. This does not
make zero ordinary text, reject a special role under that tiling, establish the
tutorial artwork's actual geometry or meaning, or exclude a reset/sentinel
cipher. No new generic reset test is claimed: the previous literal zero-cut
check N215 already found no common restart sequence, and a generic reset with
unknown input has no additional falsifier from rarity alone.

![New E4 mesh schematic](e4_zero_mesh.png)

The new schematic shows all 357 E4 glyphs. Pale blue triangles are the canonical
partition; the six pink 000 triangles overlap its symbol boundaries. E4 has no
canonical zero. This is a data diagram, not native artwork or an edited game
screenshot. `draw_mesh.py` generates it with Pillow 11.3.0; `figure_receipt.json`
binds source result, drawing code and image hashes. Visual QA confirms the
caption and all six highlighted triangles are visible without clipping.

## Checks and exposure

Before target enumeration, a two-row 3+3 all-zero fixture has four elementary
triangles versus two canonical symbols; three 3-glyph rows have eight triangles.
Changing one glyph removes precisely its incident zero triangles. These are
geometry mechanics checks, not independent experimental replications.

The independent checker enumerates graph 3-cliques using horizontal/diagonal
neighbor relations, rather than producer horizontal-base enumeration. It
reconstructs canonical coordinates with a closed formula, rather than the
streaming core parser, checks all raw glyph coverage/source values, exact zero
vertex sets, owners, canonical membership and fixtures. Fresh audit PASS.
All target/art was previously exposed; no prediction, key, language or plaintext
fitting occurred. The corpus/raw/core/runner/plan hashes are bound in the result,
and the checker/result hashes in `audit.json`.

```text
uv.exe run --no-project python -X utf8 -B experiments/visual_zero_triangles/check.py
```

Result SHA256 `e6783a3abd8fc527fb71219df2e9a076e3cdf645657c167d3167bf91f0856661`.
The puzzle remains unsolved. Do not expand geometric variants after this count.

Follow-up N269 (`../rubedo_asset/RESULTS.md`) inspects the actual native WASD
stone: its emblem is three vertically stacked overlapping eye shapes. The
77-triangle count above does not count copies of that exact emblem and must
not be used to claim the native Rubedo motif itself is non-unique. Its actual
meaning and relation to canonical zero remain unresolved.

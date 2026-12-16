# Facts and boundaries

All counts below use the documented alternating-triangle reading of the local
glyph transcription. Reproduce with `python -B verify.py` / `python -B audit.py`.

| Observation | Value / scope |
|---|---|
| Panel order | E1, W1, E2, W2, E3, W3, E4, W4, E5 |
| Lengths | 99, 103, 118, 102, 137, 124, 119, 120, 114 |
| Total | 1036 symbols; 1027 after removing the first symbol of each panel |
| Observed alphabet | Every integer 0..82 |
| Adjacent identical symbols | 0 within panels; cross-panel joins are not counted |
| Two stored representations | Parsed glyph rows equal the numeric reference exactly |
| Common opening | All panels share values [66, 5] at positions [1:3] |

The audit reports exact longest common contiguous runs for each panel pair.
These are descriptive ciphertext facts, not evidence of equal plaintext.
Lengths and overlaps are not independent observations or source identifications.
It also recomputes the selected historical isomorph windows in data/relations.json:
equal repetition patterns admit an observed partial bijection. No unobserved
map entries are supplied, and partial paths are not treated as closed cycles.

The small images in data/raw/ are byte-preserved legacy inputs. This verifier
checks their hashes, not their pixels or their original game-build provenance.

## Representation

Raw digits: 0=center, 1=up, 2=right, 3=down, 4=left; terminal 5 marks a row end.
Pair successive glyph rows. Alternately read an upright triangle as
top-left, top-right, bottom; then an inverted triangle as bottom-right,
bottom-left, top. Interpret each triple as a base-5 integer. The audit retains
the original (row, column) coordinates for every triple.

All analysis positions are zero-based, header-inclusive. Intervals are [start:end).
The first symbol is *called* a header for indexing convenience; its function is
not established. Body position b corresponds to full position b+1. ASCII+32 is
only a display convention, not an encryption hypothesis.

## Demonstrated limitations of fitted keys

The two JSON fixtures in evidence/ are legacy fits, not recovered historical keys.
The ordinary deck model applies a plaintext-selected permutation, then emits the
top card. Its distinct permutation heads permit deterministic partial decoding.

- `prefix_fit.json`: exactly replays 477 fitted cells (468 excluding nine first
  symbols). At the immediately following symbol in **each** panel, no operation
  is available. The frozen key therefore does not extend to the full corpus.
- `full_fit.json`: exactly replays all 1036 cells with 26 operations. It has no
  supplied established letter mapping or demonstrated predictive plaintext meaning.

Exact replay alone does not identify the historical mechanism. These examples
do not exclude the broader deck-cipher family either.

## A conditional exclusion for two shuffle rules

Suppose all nine panels start with the same 83-card deck. An input reads its
fixed slot and selects one of two fixed slot permutations. Suppose also that
every possible pair of inputs must produce different consecutive outputs.
Under these assumptions, the two permutations cannot differ by a single
transposition. The result holds with the first eye encoded and with it skipped.

The full-corpus replay covers all 41 swap distances and both header conventions.
The cycle argument in N1389 and N1641 reduces an arbitrary pair one swap apart
to these cases. No plaintext alignment, alphabet size or language is assumed.
The [case audit](../experiments/faro_mirrors/wheel_family_audit.json) indexes
the solver results and controls for N1935 and N1936.

## Not established

Language, plaintext, homophones, separators, cipher family, key, historic authoring
algorithm, and the plaintext identity of any ciphertext alignment. Shared patterns
and readable supplied cribs do not establish any of these.

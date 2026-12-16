# Native WASD/Rubedo stone: a stacked-eye emblem, not a canonical triangle

The stone associated by the community with the word RUBEDO is the WASD tutorial
stone in the installed `left_entrance_background.png`, not the F/I hall stones
inspected in N195. Its native carving shows **three vertically stacked,
overlapping eye shapes**. It is not the arrangement of three separate glyphs
in the canonical alternating triangle tiling of the Eyes messages. The upper
shape is partially covered/eroded; the clearest pupil shapes are in the lower
two eyes. Calling this a literal five-state `000` code remains an interpretation.

![Faithful native emblem enlargement](emblem_inspection.png)

This nearest-neighbor inspection crop is from native PNG half-open pixel box
(158,360,198,397), scaled10x without recoloring, smoothing or semantic changes.
It does not edit the source asset. `full_stone_inspection.png` retains the
surrounding control prompt, rune label and pillar at5x. Both views are audited
pixel-for-pixel against the native PNG. These are current installed assets,
not authenticated original Eyes-era artwork or developer-source files.

## Important limit on the earlier visual count

N266 correctly counted 77 elementary all-forward-eye triangles in the wall
mesh, including its six canonical zero symbols. It did **not** count copies of
this vertically stacked/overlapping emblem. Therefore that count cannot be
used as evidence that the exact Rubedo emblem is common, non-unique or unrelated
to the puzzle. A shared three-eye motif remains a hypothesis. Conversely,
recognizing three eyes here does not establish zero as an end marker, a
canonical-trigram crib, a reset command or a reading-order instruction.

## Keyboard/controller comparison: retain the mismatch

The placement script's `init` selects the keyboard/controller background, and
`spawn_wasd` separately loads controls_wasd.xml or controls_stick.xml. The
WASD particle entity references controls_wasd.png. These are direct inspected
references, not inferred runtime execution.

The initially selected lower-carving rectangle **(156,350,194,403) is NOT
byte-identical** between background variants: it contains 30 differing RGBA
pixels. The original result remains in inspection.json. A subsequent diagnostic
locates every one of those differences within (167,351,190,361), the upper
rune-label band. The stacked-eye area below y361 inside the original rectangle
contains no differences. The rectangle was not shrunk to rewrite the original
mismatch as a successful whole-carving equality test. N195's result about the
different F/I stones does not automatically extend to this label.

After this mismatch, only the supplied literal words RUBEDO/rubedo were rendered
from the existing native font_pixel_runes table as a visual reference. No glyph
assignment, OCR, offset or word search was fitted. The community rune reading
is visually consistent with the reference, but no exact bitmap match or
independent text-translation proof is asserted. A few changed label pixels
alone establish neither a different word nor a cipher key.

## Source scope and checks

Six exact WAK members were extracted by name: the two backgrounds, their
mountain_left_entrance.lua placement script, and the WASD particle XML/PNG and
trigger script. Their original bytes, offsets and SHA256s are in assets.json.
The bounded post-comparison font reference is disclosed above and separately
hash-bound; it did not expand into other candidate words or artwork.

The current installed WAK hash remains
`c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3`.
No game/foreign code was executed, settings or saves modified, or broad archive
unpacked. The sole full analysis corpus remains data/corpus.json, unchanged and
unused in this source-only art check. No key, language, plaintext, statistical
claim or substantial cipher search was undertaken.

An independent byte-index parser rechecks selected archive entries and native
bytes, source/code/plan hashes; flat pixel indexing independently checks the
initial crop comparison. Every pixel of both enlargement views is checked
against the corresponding native source pixel. Pillow11.3.0 is a shared PNG
decoder, not an independent format implementation. The visual emblem reading
and its semantics are manual observations, not a formal machine proof.

The wiki page itself returned403. Its search snippet was used as a lookup lead,
not original evidence for developer attribution. The reported story that artists
denied making the symbol was not verified; no author is assigned here. The
community's [Rubedo discussion](https://steamcommunity.com/app/881100/discussions/0/2572068292104606360/)
also reports this reading, but does not establish a cipher mechanism.

```text
uv.exe run --no-project --with pillow==11.3.0 python -X utf8 -B experiments/rubedo_asset/check.py
```

Fresh audit PASS. The puzzle remains unsolved; stop this bounded art check
without translating the motif into an unsupported delimiter or artist clue.

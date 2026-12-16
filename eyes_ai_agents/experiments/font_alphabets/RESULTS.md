# Native XML fonts supply no immediate83-character lookup

All11immediate installed XML font descriptors and directly referenced PNGs
were inspected. No selected descriptor has83character IDs or83distinct glyph
patterns under the declared exact-pixel rules. The WAK index contains no
additional data/fonts/*.xmlentries; the loose fonts were checked separately.

| Descriptor | Character IDs | Distinct visible RGBA patterns | Including one blank |
|---|---:|---:|---:|
| font_damage | 11 | 11 | 11 |
| font_pixel | 242 | 224 | 225 |
| font_pixel_big | 242 | 141 | 142 |
| font_pixel_huge | 242 | 138 | 139 |
| font_pixel_noshadow | 242 | 224 | 225 |
| font_pixel_runes | 240 | 229 | 230 |
| font_pixel_white | 242 | 224 | 225 |
| font_small_numbers | 35 | 29 | 29 |
| terminal_font | 255 | 202 | 203 |
| ubuntu_condensed_10 | 96 | 95 | 96 |
| ubuntu_condensed_18 | 96 | 95 | 96 |

These are codepoint/rendering inventories, not linguistic alphabet sizes.
They support keeping a broad character repertoire possible, but do not select
an ordered83-character subset for the Eyes. No characters were cropped from
the lists to manufacture83, and no new cipher key or lookup was fitted.

Glyph identity retains every visible RGBAcolor/shadow pixel, canonicalizes
invisibleRGBtozero, trims transparent borders only, and includes dimensions.
No rescaling, silhouette/color collapse or rotation equivalences were fitted.
Space/otherblank entries count as one blank glyph pattern when present. This
is an explicit pixel metric, not a semantic identification of equal letters.

Scope is deliberately bounded: generated Unicode.binfont files were listed
but not decoded, and unselected binary/font formats remainUNKNOWN. Negative
XML findings are not an all-game alphabet or cipher-family exclusion. The
local build is not newly authenticated as historical creator source.

The initial source parser recognizedFontData/QuadCharonly. Native terminal
usesChar, while Ubuntu usesFontroot/QuadChar. Initial output and source retained;
SCHEMA_AMENDMENT.md documents completing the already selected11files and
preventing unsupported schema from being reported as a zero-character font.
No glyph metric, file-selection rule or ciphertext test changed.

In-memory83distinct/duplicate/blank pixel mechanics controls pass. Independent
checker uses DOM versus ElementTree and manual pixel extents/packing versus
imagecrop, reproduces every glyph record/count/inputhash, all selected source
files and WAK-index scope. Same Pillow11.3.0PNG decoder is shared, not an
independent PNG-format implementation. Fresh auditPASS.

Full1036sole corpus hash/count verified butUNUSED: source-only lookup, no
substitute ciphertext or analysis-position conversion. All source/assets
read-only; no game/save/settings changes, external messages or foreign code.
Native text/image input caps respected. Exact hashes in result.json/audit.json.

Commands:
```
uv.exe run --no-project --with pillow==11.3.0 python -X utf8 -B experiments/font_alphabets/run.py
uv.exe run --no-project --with pillow==11.3.0 python -X utf8 -B experiments/font_alphabets/check.py
```
Result SHA256c1eea33a79e25997e13d73d471bd27589255d3cf4afd5c5b82bfbddf9d507b0d.
No83lookup, plaintext, cipher mechanism or key identified by this pass.

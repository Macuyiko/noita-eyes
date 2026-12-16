# N158: direct Eyes helper calls and literal glyph bitmaps

**The inspected path constructs the five directional eye glyphs. The cipher
remains unknown.** Four immediate direct callees of the known post-unpacking
helper were acquired under the frozen 16KiB budget. No further callees were
acquired. N121/N157 developer-peer mapping results remain UNKNOWN.

## Byte observations

| Callee VA | Reachable instruction records | Outside edges / unknowns / cap |
|---|---:|---|
| 0x61e880 | 165 | none |
| 0x61eaf0 | 142 | none |
| 0x61e5c0 | 200 | none |
| 0x8d8a70 | 26 | none |

All 533 records and 213 operand fields were independently checked for source
bytes, addresses, branch classes and graph closure. This is not a second normal
instruction decoder or formal equivalence proof. Thirty-eight subsequent direct
or indirect call sites remain uninspected. The only qualifying referenced ASCII
string is `testme_1234_`; this is not evidence of a cipher key or plaintext.

The first callee contains ten immediate 32-bit stores forming five 64-bit words.
Each word is XORed with `0x00c3250eb6c51db5`, then added modulo2^64 to
`0x003163f62062820b`. The ADD/ADC instruction pairs explicitly propagate carry.
Subsequent loops shift right one bit before sampling each low bit into an 11x7
pixel buffer, with five interior rows and six fixed top/bottom border pixels.

## Post-acquisition interpretation

This arithmetic interpretation was developed after inspecting the listing; it
was not a blinded prediction or preselected bitmap template. Independent 32-bit
carry/SHRD-style shifts and 64-bit integer indexing produce the same55 interior
bits for all five words. The resulting glyphs have a shared eye outline with
cross-shaped pupils at these zero-based (x,y) centers:

| Literal glyph index | Pupil center | Direction |
|---|---|---|
| 0 | (5,3) | center |
| 1 | (5,2) | up |
| 2 | (6,3) | right |
| 3 | (5,4) | down |
| 4 | (4,3) | left |

The literal dimension, fixed-pixel, XOR/add and sampling instruction bytes are
bound by the checker. Full ASCII grids and decoded words are in glyphs.json.
They corroborate the documented digit-direction convention; they do not prove
the author used our trigram grouping, an83-symbol alphabet or any cipher family.

The second callee compares input bytes with ASCII `5` for row handling, and
`0`..`4` for selecting one of five32-byte records; horizontal position advances
by12 and alternate rows start with a6-pixel offset. Its copy/composition callee
0x915770 remains uninspected. The third callee manipulates sizes, buffers, names
and virtual interfaces consistently with image/object placement; that wider
semantic identification is provisional. The fourth iterates32-byte records,
invokes an indirect routine on a contained pointer and clears fields, consistent
with cleanup. These manual readings are not executed game/runtime results.

## Audit and limits

The independent checker reconstructs exact direct-call targets from the parent
source bytes, PE mappings, all four cache bounds/bytes, strings and all38
uninspected calls. Six fixed control-flow fixtures pass; three altered actual
cache/address/edge artifacts are rejected. No target fitting, recovered key,
language claim, new plaintext prediction or statistical selection was performed.

Source and dependency hashes are in report.json/audit.json. Report SHA256:
`dd718cb62fbc1905eda4931f5976cf39871c40a318c3a08a50185f5cdfd43051`.
Glyph artifact SHA256:
`c60135b1b7c410015a57aed8c1b803d521ff57a13dd8e3f795fa69700660e1e0`.
Installed executable SHA256:
`808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd`.
This remains local installed provenance, not authenticated original-build or
historical cipher authorship. No game, foreign code or executable was run.
Full1036-symbol data/corpus.json remains unchanged, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Corpus coordinates remain zero-based/header-inclusive/half-open; machine VAs and
file offsets are explicitly named. All target data was previously exposed.

Commands: `uv run --no-project --with capstone==5.0.9 python -X utf8 -B
experiments/eyes_helper_calls/run.py`, then stdlib-only check.py with the same
Python flags. Both completed with terminal exit0. The checker was subsequently
strengthened with dimension/fixed-pixel byte bindings and rerun successfully;
producer inputs, acquisition and report were unchanged. No live jobs or timeouts.

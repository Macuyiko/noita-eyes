# Public developer code: targeted follow-up

2026-11-05. The preceding turn made progress by checking the literal zero-cut
proposal; it produced no new cross-boundary literal alignment. This turn follows
a different construction route. Relevant prior ledger: N109 inspected a random
card-draw program; N124 inspected a repository inventory, not these code files.
The initial web searches repeated some inventory discovery; that repetition is
not independent evidence. No cipher experiment or preregistered search is claimed.

## What was acquired and inspected

Public GitHub tree snapshots and eight raw source files were acquired as inert
text. The trees report `truncated=false`. Poro ref:
70162aca06ca5a1d4f92b8d01728e1764e4c6873. CardBackGenerator ref:
02f7bf1252ae0e3702ec9c15f052fc3310239ba4. See manifest.json for exact URLs,
bytes and hashes. First API web access failed; ordinary HTTPS access succeeded.
No foreign source was built, imported or executed; no messages were sent.

Poro selection was based on filenames for string conversion, vector operations,
random-value selection and base64. Literal keyword scans cover these five files;
manual inspection covers declarations, relevant bodies and attribution comments,
not every repository file or every line of string utility implementation.

- `vector_utils.h` contains ordinary membership/sort tests, XML/text vector
  serialization and swap-with-last removal. This does not supply an Eyes update.
- `crandomvalues.h` implements weighted random selection over an unchanged list.
  It does not demonstrate a no-repeat encoding or text-to-Eyes construction.
- `base64.cpp` uses the standard 64-character alphabet and credits René
  Nyffenegger. It is not evidence for an 83-character cipher by Petri.
- `string.cpp/.h` expose ordinary string split, case conversion, numeric-list
  conversion and similar helpers. No explicit cipher construction was located
  in the selected keyword/declaration review.

CardBackGenerator's `procedural_triangles.cpp`, header and main were then
selected because the actual tree contains a procedural triangle renderer.
The inspected line-pattern routine draws alternating filled triangles on rows
with an optional half-width offset, assigns colors using position plus seeded
random variation, and draws filled polygons. Its current Update calls DoStripes;
TrianglesLine and TriangleRooms calls there are commented out. No eye-glyph
encoding or 83-label message construction appears in the inspected routines.
Ordinary triangular tiling alone cannot link this earlier artwork to the Eyes.
No seed search, reconstruction or corpus fitting follows this resemblance.

## Outcome

No identifying construction constraint or justified cipher experiment emerged.
This is not an exhaustive absence claim about these repositories, history,
private tools, other developers or all public writing. Keep the exact files as
references, but do not extend generic creator-code fishing without a more
specific lead. The full Eyes corpus was not used or changed and no mechanism,
key, language or plaintext is established.

Primary source roots:
https://github.com/gummikana/poro/tree/70162aca06ca5a1d4f92b8d01728e1764e4c6873
https://github.com/gummikana/CardBackGenerator/tree/02f7bf1252ae0e3702ec9c15f052fc3310239ba4

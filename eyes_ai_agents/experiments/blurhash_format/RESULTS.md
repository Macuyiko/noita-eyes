# Ordinary BlurHash is incompatible with these panel framings

The shared 83-value alphabet suggested a concrete picture-encoding possibility.
Primary upstream Algorithm.md and TypeScript encoder/decoder specify one size
digit, one scale digit, four average-colour digits, and two digits for each
remaining component. The encoder accepts 1..9 components on each axis. Thus a
standard string has length 4+2*nx*ny. This is a format constraint, not a fitted
cipher key or a statistical language model.

All18 panel/h=0,1 cases fail the natural-number size-header check. More strongly,
seven panels have impossible lengths for EVERY size pair under BOTH framings,
even allowing arbitrary digit-alphabet relabeling:

| Panel | Full length | After explicit removal of first cell | Either length possible? |
|---|---:|---:|---|
| E1 | 99 | 98 | No |
| W1 | 103 | 102 | Only102, for7x7 |
| E2 | 118 | 117 | No |
| W2 | 102 | 101 | Only102, for7x7 |
| E3 | 137 | 136 | No |
| W3 | 124 | 123 | No |
| E4 | 119 | 118 | No |
| W4 | 120 | 119 | No |
| E5 | 114 | 113 | No |

For example E1's99 is odd;98 would require47 components, which cannot be a
product of two integers from1..9. Relabeling or rearranging the same digits
cannot change that count. The stronger seven-panel failure also survives choosing
h separately per panel. W1/W2's admissible count alone is NOT a complete BlurHash
witness; their natural headers fail and remaining field validity was not fitted.

The exact excluded interpretation is one intact ordinary BlurHash string per
panel, one canonical trigram per base83digit, with at most the explicit first
cell omitted. This does not exclude all picture encodings, modified or cropped
formats, other groupings, encryption around image data, or generic base83packing.
No invalid frame was coerced into an image; no image recognition or key search.

All81 legal size flags pass syntactic black-field construction/length sanity,
162 single-digit deletion/insertion damages fail, and the upstream example
passes. A fixed bijective relabeling preserves the length conclusions; it is
an invariance control with no significance interpretation. An independent
divisibility/literal-field-size calculation checks all18 cases and four raw
source hash bindings. Already-exposed full1036corpus, no unseen split or fit.
Exact corpus/source/code/plan hashes are in result.json; audit.json binds it.

Upstream ref712a47f946b98c30097eb1ada086ea00b18681ec:
- https://github.com/woltapp/blurhash/blob/712a47f946b98c30097eb1ada086ea00b18681ec/Algorithm.md
- https://github.com/woltapp/blurhash/blob/712a47f946b98c30097eb1ada086ea00b18681ec/TypeScript/src/encode.ts
- https://github.com/woltapp/blurhash/blob/712a47f946b98c30097eb1ada086ea00b18681ec/TypeScript/src/decode.ts

The README explains the base83choice in terms of a safe printable alphabet and
packing three19-level colour values into two digits. No creator relationship,
reuse by Noita, historical authoring date or absence of other useful formats is
inferred. The source was inspected as inert text, never built or executed.
The Eyes remain unsolved.

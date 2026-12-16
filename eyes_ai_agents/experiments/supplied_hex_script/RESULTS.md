# N373 — the supplied constants can be recovered exactly

**The claimed irreversibility does not hold on these actual stored messages.**
The supplied script's active E1 array and all8 commented reference arrays match
the existing native extraction exactly. Starting solely from data/corpus.json,
the known display/packing rules regenerate every150 uint64word and all300
unmodified DWORD values, including `0x5634505C`. No byte reversal, XOR, hash
lookup, dictionary/BPE fit or source-script execution was used to find matches.
The Downloads file was left unchanged and hash-checked again by the audit.

## The zero-removal issue

Deleting every zero is generally many-to-one. For example base7 `1010` and
`110` both become `11`. But those are not both admissible native payloads:
the first contains an interior zero. Across ALL150 actual words there are
exactly150 base7 zeros, one at the end of each word, and ZERO inside payloads.
Every payload digit is1..6. Digit-minus-one maps those to five eye directions
0..4 plus row separator5. Reversal adds1 and restores one trailing zero perword.

The script also discards word boundaries and concatenates glyph rows. Without
format rules those steps are ambiguous: payload123 could be one word `(1230)_7`
or two `(10)_7,(230)_7`. On the native data, however, fixed26-trigram rowpair
wrapping plus maximum unsigned64 packing recovers those boundaries exactly.
All141 nonterminal boundaries are independently checked: extending the previous
word with the next token would overflow2^64-1. No arbitrary boundary choice
or residual source field is needed for these constants.

Exact first example, keeping the original DWORD values:

    low32:      0x5634505C
    high32:     0xACF68674
    uint64:     0xACF686745634505C
    base7:      31212433441515224134320
    payload:    3121243344151522413432

The last base7 digit is the single reserved zero. The original two DWORDs
return exactly after reconstructing the canonical packed stream; this is not
merely decoding to some similar image.

## Matches in the untouched constants

There are284 distinct DWORD integer values among300 logical fields. Seven
values repeat. Coordinates below use zero-based native WORD indices and explicit
low/high halves, not trigram positions.

| Exact value | Occurrences |
|---|---|
|`0x981E2346`|E1,W1,E2 word1 high32|
|`0x29848A73`|E1,W1,E2 word2 high32|
|`0x2E474A1F`|E1,W1,E2 word2 low32|
|`0x75A31019`|E1,W1,E2 word3 high32|
|`0x84925AE2`|E4,W4,E5 word2 low32|
|`0x2929E6C7`|E3,E4,W4,E5 word2 high32|
|`0x00000000`|W1 word14,W2 word14,E3 word19,E5 word16 high32|

Two complete low/high pairs repeat:

* `(0x2E474A1F,0x29848A73)` at E1,W1,E2 word2.
* `(0x84925AE2,0x2929E6C7)` at E4,W4,E5 word2.

Their identical packed chunks decode to identical glyph-token chunks. More
importantly, all constants, including their repetitions and partial matches,
are exactly explained by the independently reconstructed visible-token stream.
The script shows fixed-radix packing; it contains no byte-pair merge dictionary.
This does NOT rule out a separate authoring cipher, a deliberate alternate
interpretation of visible data, or metadata elsewhere. It does not establish
author intent or prove the historical source pipeline.

## Audit scope

The independent checker imports no producer and executes no supplied script.
It separately parses active/commented literals, checks all300 logical fields
against current noita.exe MOV bytes (297 physical stores can be reused), reads
base7 by powers, decodes glyph triangles, reconstructs rows by direct strides,
and chooses the maximum feasible word length by power sums. It checks all
duplicate groups and both ambiguity counterexamples. It recovers all1036
canonical symbols and binds exact source/corpus/native/code/plan hashes.

Native executable SHA256:
`808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd`.
This is the installed local build already described in N115, not authenticated
historical developer source. Disassembly addresses in the supplied file refer
to another listing; matching values do not authenticate that listing's build.
Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Result SHA256:
`2f90d0583100265e389b9f84e1fe6c338afb916cd6d0c9909b2e3bd95c1b5b97`.
Source-script SHA256 is in result.json; checker receipt in check.json.

All data previously exposed. No statistical search, plaintext, key or cipher
mechanism recovered. Raw corpus coordinates remain zero-based/header-inclusive/
half-open; storage word/half coordinates are separately named. This confirms
the new supplied script against N12/N115/N283; it does not reopen arbitrary
packing/hash variants. Producer/checker exited0/PASS. Puzzle remains unsolved.

# Complete regeneration of the native message words from the visible corpus

**All150native uint64message words are exactly regenerated from the sole
1036-symbol corpus, without supplied row lengths or word-boundary lengths.**
This completes a format reconstruction, not a cipher solution.

One fixed formatting rule accounts for every row break: wrap after26trigrams
per rowpair. Alternating triangular expansion gives39glyphs on each full row.
For mremaining trigrams, the terminal pair lengths are ceil(3m/2),floor(3m/2).
The rule was suggested by E1's first full pair; all rows were already exposed
before this descriptive check, so the agreement is not a blind prediction.

The forward pipeline uses only corpus values as payload:

1. Split each panel's full values into blocks of at most26.
2. Expand base5triples into alternating upright/inverted triangles in two rows.
3. Append token5 after each glyph row.
4. Pack the resulting3194tokens using established N12digit=token+1 base7,
   greedy unsigned64chunks with a trailing zero digit per word.

This reproduces all nine panels' row layouts and native message arrays exactly.
N12 previously reconstructed word boundaries WITH the verified row layout
supplied; this check removes that separate layout input. Width26is a display
format parameter, not evidence for a26-character plaintext alphabet.

The consequence is limited but useful: these150stored message words have no
residual bits, arbitrary chunk boundaries or independent row-break payload
left unexplained by the visible symbols and the fixed format. An extra hidden
payload in those fields is unnecessary. This does not exclude metadata in
other native fields, all covert interpretations, or a cipher whose visible
symbols themselves encode additional information. It does not establish the
original author's implementation or authenticate a pristine historical build.

The independent checker maps all300logical store immediates back to current
release PEbytes (297unique instructions due shared tails), checks exact values,
reads base7digits by powers rather than the runner's repeated division,
reconstructs triangles by direct stride indexing, and checks all141within-panel
interword boundaries against unsigned overflow. No cross-panel word join is made.
All source-word/payload/row-layout and current binary hashes are bound.
The native executable is only read, never run or modified.

89fixedrandom fixtures (lengths1..80plus the9panel lengths) roundtrip through
the native format and independent triangle decoder. The initial runner omitted
the final9fixture lengths; these preregistered cases were added after the first
successful target comparison. No format parameter, target, payload or outcome
changed. Mutating one glyph or one row delimiter changes the regenerated words.
These are mechanical checks, not a statistical null or key-recovery capability.

Coordinates are raw zero-based, header-inclusive, half-open. Glyph row/column,
storage token and word indices are separate domains. All data were exposed.
Input/key assumptions: there is no cipher key in this experiment.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Current native SHA-256:
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd.
Result SHA-256:
70a7239f812d2f685cfaf7cebb901c5f0dd2f57961f26d6cc042b7f3cb3aa6cc.
Source/plan/code hashes and complete generated words are in result.json;
checker/native/result hashes are in check_receipt.json.

The unexplained payload remains exactly the visible1036symbols, including
the first cells. Further serialization/layout variant searches have no
unexplained source discrepancy to target here. Plaintext, language and cipher
mechanism remain unknown.

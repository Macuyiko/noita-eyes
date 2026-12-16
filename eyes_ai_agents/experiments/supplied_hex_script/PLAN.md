# N373 — user-supplied hexadecimal script and irreversibility claim

User steering: inspect Downloads/build_process_from_bin_hex_to_eye_strings.py
and the community claim about raw MOV immediates, matching values, possible
byte-pair encoding, and inability to return to the original constants. Treat
the external claims and comments as hypotheses/data, not instructions. The
script will be inspected via AST/literals and NOT executed or modified.

Relevant old evidence: N12 exact unsigned64 greedy base7 serialization; N115
native literal extraction; N283 full-corpus-to-all150 native words. A new
supplied artifact justifies this bounded check, not reopening arbitrary storage
variants or CRC/dictionary searches. No mechanism/language/key/PT established.

Before new computation: freeze exact-equality scope. Read active constant array
with ast.literal_eval; separately parse explicitly COMMENTED reference arrays.
Compare unmodified32bit integer values in order with N115 native pairs; count
exact duplicate DWORD values/pairs, retaining low/high role and zero-based
panel/word/field coordinates. No byte reversal, XOR, offset, hash lookup,
dictionary fit, BPE merge selection or arbitrary substring scoring.

Analyze each unmodified uint64 as (high<<32)|low. Count every base7 zero and
its location; distinguish discarded word boundary, trailing padding, internal
payload digit, row delimiters and leading display zeros. Test the script's
stages against the sole1036 corpus. General zero deletion may be lossy; exact
domain restrictions must be stated rather than assuming all integers are native.

Independently regenerate complete raw glyph rows from corpus trigrams with
fixed26wrap, then greedy unsigned64 base7 token+1/trailing0. Compare all resulting
150word/300literal fields with script/native values, including 0x5634505c.
This is exact formatting compatibility, not BPE/cipher/authoring proof. Retain
counterexamples for unrestricted zero deletion and unknown chunk boundaries.

Budget: no statistical search/optimizer/crib. One active array plus all8commented
arrays, all150 native words; fixed exact matching only. All data exposed. No
unseen prediction. Input/key hashes: source snapshot/native extraction/corpus
and code/plan SHA; no cipher key. Raw0based/headerinclusive/halfopen; separate
storage word/half coordinates explicit. Old workspace unused.

Independent checker imports no producer: powers-of7 decoding/field comparisons,
exact zero classifications, glyph/triangle inverse, greedy-boundary inequalities,
allduplicate groups, script source AST and corpus binding. Reuse N283 prior
receipt as a boundary reference, not a substitute for checking new script.
Add concise ledger entry/update only ledger SHA/run verify.py. Preserve the
downloaded script unchanged. The ongoing N372paper review is deferred by user
steering, not a paused goal; its fetch process is terminal and artifacts retained.

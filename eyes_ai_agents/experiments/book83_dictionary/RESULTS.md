# No full83-word book dictionary in the fixed source pool

This pass considered **the book as a key dictionary**, rather than the plaintext
source tested in N217. A raw value v would directly index word slot v in a
complete83-word English book/tablet field, retaining duplicate words. Duplicate
dictionary entries would allow homophonic word encoding: distinct cipher
symbols could mean the same word. The corpus's relatively flat symbol counts
would then not necessarily imply flat natural-word frequencies.

Under both unchanged N217 tokenizers, **none of the63fixed fields has exactly
83words**. All126inventories were checked and independently reproduced. There
is no candidate table and therefore no actual plaintext output to assess. No
trimming, unique-word selection, shifted index, reversal, concatenation or
reordering was added after this result.

The exact scope is the original N16 pinned2023Englishbook/tablet-field pool,
these two tokenizers and this literal full-field83-slot key format. This does
not exclude other dictionaries, languages, word/logographic encodings or a
different source/key mechanism. The earlier speculative universal-opening
reading66="is",5="a", and a topic-word interpretation for the first symbol
remain unsupported hypotheses. No such word assignments were used as truth.

All1036symbols from the sole full data/corpus.json were loaded and checked;
no shortened fixture replaced the corpus. No candidate meant no target lookup,
language-model fit, key fitting, forecast, or all-panel meaning claim. Full raw
coordinates remain zero-based, header-inclusive, half-open; dictionary word
slots are separately zero-based. No first-cell policy was selected.

Before target lookup, a supplied83-slot dictionary with deliberate repeated
entries passed all83indices and a known short decoding sequence. Apostrophe,
markup and literal-newline tokenizer cases pass. An independent character
scanner reproduces every regex-tokenizer inventory from source bytes, verifies
the empty candidate set and supplied lookup. These are mechanics checks,
not a statistical null or natural-language/key recovery. All source/target,
including earlier N217word counts, were already exposed; no blind split exists.

Source/corpus/old-count-report/current-code/plan hashes are bound in result.json;
audit.json binds checker/result and supplied dictionary-key hashes. No actual
key exists to hash. Source snapshot remains the pinned N16 extraction, not
authenticated historical authoring data or a claim about every current Noita
text. Source contents and tokenizer rules were not changed.

```text
uv.exe run --no-project python -X utf8 -B experiments/book83_dictionary/check.py
```

Fresh audit PASS. This key-source idea produced no decoding leverage. Stop
this format; do not widen source sizes or extraction rules to manufacture83.

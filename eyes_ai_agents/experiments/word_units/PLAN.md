# Fixed words as units: one source-specific pass

Model: each trigram has one fixed English word meaning, with several trigrams
allowed to mean the same word. Test complete English fields whose localization
key contains book or tablet in the already pinned N16 snapshot. No fragments,
combined fields, reordered words, synonyms or semantic substitutions. This is
a source-specific hypothesis, not a test of all logographic writing.

Freeze exactly two tokenizations: lowercase ASCII letter runs; and ASCII letter
runs with internal straight/curly apostrophes retained (curly mapped to straight).
NFC, HTML unescape, strip HTML tags, and expand literal backslash n/r/t first.
For each, test global first-symbol handling h=0 and h=1. Coordinates remain
zero-based, header-inclusive; source-word index is full position minus h.

Budget: one exact pass over 63 source fields x9 panels x4 modes, with field
word count required to equal panel length minus h. Fit fixed symbol->word
mapping only on full[h:floor(2*n/3)], then freeze before suffix checking.
Reject on first conflicting repeated symbol. No fit retries or source edits.
No source or corpus is untouched: both were inspected in earlier experiments.

Falsifier: no whole field yields a consistent full mapping for even one panel.
A surviving pair only establishes compatibility; a solution would require
shared mapping, meaningful independently justified sources and all nine panels.

Control: one fixed bijective relabeling c->(17*c+9) mod83 of the full corpus,
with the identical candidate/fit budget. It preserves every equality, copy and
boundary and must give identical compatibility outcomes. It is an invariance
check, not a significance null or independent replication. Recovery check:
known word map with homophones must recover a repeated-word suffix; a deliberately
conflicting suffix must fail. No language optimizer or benchmark infrastructure.
Record exact corpus/source/code/plan hashes and all candidate outcomes; ledger
entry follows. Do not switch to pairs, syllables or cropped passages after seeing
this result.

# Direct two-character units, fixed before calculation

Question: can one trigram stand for a fixed pair of characters from a complete
English game book/tablet field? This is a separate model from N217's WORD units;
that evaluated model and its failure remain unchanged. No compression algorithm,
source language, or original construction is established by the 83-label range.

Sole analysis corpus: data/corpus.json, full 1036 symbols. Sources: same 63
whole English fields selected by key containing book/tablet in N16's pinned
common.csv. Both corpus and source have been exposed; no untouched holdout.

Exactly two source streams after NFC/lowercase/HTML-unescape, stripping markup
and expanding literal backslash whitespace: ASCII letters only; ASCII letters
with every nonletter run collapsed to one space and outer spaces stripped.
Split the WHOLE stream into pairs starting at source index zero, allowing one
single final character if odd. No rotations, cropping, field concatenation,
reversals, alternate phases or padding. Test global h=0 and h=1 handling of
first ciphertext symbols. Source pair i occupies canonical full position i+h.

One fixed map from each ciphertext value to one source chunk, allowing several
values to map to the same chunk. Candidate count must equal len(panel)-h.
For eligible cases fit only full[h:floor(2*n/3)], freeze the map, then check
suffix. A previously unseen suffix symbol is not a prediction. Full compatibility
can be checked separately, but is never a decipherment or identifying key.

Budget: one 63x9x4 deterministic pass, stop after recording all outcomes.
Falsifier: no full field/panel pair is compatible under these exact rules.
Scope excludes only these source/model cases, not pair encodings generally.
Control: global bijection c->(19*c+7)mod83, same budget, must preserve every
outcome; it is an equality-preserving invariance check, not a significance null.
Recovery: two explicit tiny chunk maps, including an odd final singleton,
must accept; a repeated-symbol conflict must reject. Record input/source/code/
plan hashes and exact conflict coordinates; add concise ledger result afterward.

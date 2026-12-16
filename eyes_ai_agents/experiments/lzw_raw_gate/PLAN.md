# Raw adaptive-dictionary gate

New distinct scope versus learned BPE/static dictionaries: canonical greedy
LZW with one-character initial dictionary, no in-panel clear/reset, no
dictionary saturation/eviction, and a fixed injective renaming from emitted
dictionary indices to ciphertext symbols. Panels use fresh dictionaries;
first-symbol-ordinary and a separately named omit-position0 case are both
frozen. No plaintext ties/language/crib. Every corpus cell is loaded.

Necessary tests: (1) no ordered code bigram can repeat within a block. At
first occurrence (a,b), LZW adds phrase(a)+first(phrase(b)); at a repeat,
greedy matching would have extended a across that boundary. Fixed injective
code naming preserves this. (2) For each prefix length t, the union of
symbols observed at output positions0..t is at most K+t, if the initial
dictionary has K letters and the numeric-code renaming is shared across
panels. Compute the resulting necessary lower bound on K, not a decoder.

Budget: one deterministic full-corpus pass, exhaustive binary plaintexts
of lengths0..14 and ternary lengths0..9 through our own canonical encoder.
Independent decoder/re-encoder replay on synthetic data, exact raw repeat
certificates and an alternative prefix-union count. No optimizer, key fit,
statistical controls or held-out prediction; all actual data exposed.
If a test fails it rejects only this unsaturated/no-clear/code-level model,
not compression, BPE, packed-byte containers, dynamic renaming or resetting
variants. Do not add resets or alter dictionary rules after evaluation.

All1036 cells from data/corpus.json; positions zero-based/header-inclusive;
half-open intervals. Omitted-position0 case uses raw positions>=1, never
silently truncates the analysis corpus. Record input/code/plan hashes.

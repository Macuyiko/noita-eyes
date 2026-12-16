# Five glyph roles as direct Morse framing

Hypothesis: a bijection assigns the five eye states to DOT,DASH,LETTER_GAP,
WORD_GAP,PADDING. Padding is ignored anywhere. Either gap flushes a pending
dot/dash token; empty gaps are permitted. Word gaps insert a coalesced space.
Panel end implicitly flushes. No timing interpretation, inferred separators,
unknown signal substitution, language fit, numeric shift, or first-cell omission.

Freeze all120 role assignments and TWO traversals: canonical trigram digits
in numeric slot order, or physical rows sorted by original(row,column).
Both reconstruct all3108 actual glyphs from sole data/corpus.json full1036
SHA256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Parser metadata may supply physical coordinates only after reparsed values
equal the analysis corpus exactly. Original terminal5 row markers are NOT
glyphs or additional separators in this model. All first cells ordinary.

Code alphabet fixed from ITU-R M.1677-1(2009), Annex1 sections1.1.1-1.1.3,
PDF pages3-4 zero-based, visually inspected and text extracted before any
target decoding. Include letters, accented e, digits, punctuation and operating
signals; duplicate K/invitation and X/multiplication codes are aliases. Longest
listed signal is eight-dot error. Do not add other national Morse extensions.

Budget exactly240 global configurations, each checked on all9 panels. A global
configuration must produce ONLY listed tokens in EVERY panel. Record the first
invalid token and its exact glyph-stream span/index list, plus full longest
signal length. Unknown token is an exact grammar failure, not optimizer UNKNOWN.
Valid parsing alone would prove compatibility, not plaintext. No best-prefix
fragments or post-failure variant search. This does not exclude other Morse
framings, grouping, national extensions, or different signal alphabets.

Recovery: encode THE EYES ARE WATCHING 83 with padding under all120 assignments;
the supplied assignment must decode exactly. Nine dots is an invalid fixture
(eight dots is valid error). Global glyph relabeling gives same full search
budget with transported assignments/outcomes; invariance NOT random null/pvalue.
Independent regex tokenization must recheck every configuration/failure and
dictionary/source/hash bindings. No train/test fitting: full-data retrospective
grammar check, all data previously exposed. Source glyph-stream indices are
separately named; raw corpus positions remain zero-based/header-inclusive/half-open.

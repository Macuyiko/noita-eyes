# Bounded source/literal check: an actual 83-character syllabary

Hypothesis, not a clue: observed raw symbols 0..82 might index a syllabary
rather than individual Latin letters. Unicode's JIS X 0208 (1990) mapping
has a candidate hiragana row (JIS row0x24). Confirm its exact repertoire before
calling it an 83-symbol alphabet. Source URL is fixed:
https://www.unicode.org/Public/MAPPINGS/OBSOLETE/EASTASIA/JIS/JIS0208.TXT

One literal decoding only: numeric0 maps to the first mapped row character,
numeric1 to the next, etc. Both full text and explicit raw[1:n] bodies are
retained, not alternate fitted mappings. No shift, reversal, permutation,
romanization, alphabet trimming, language-model fit or source-crib search.

Budget: source row inventory and full1036literaltranslation. Pre-target
mechanics: all83symbols roundtrip and a supplied kana phrase roundtrip.
Independent check: Python's standard shift_jis codec must reproduce the
official table and all outputs; exact input/alphabet-key/source/code hashes.
No meaningful output means no positive literal-decode claim, NOT a general
syllabic/Japanese cipher exclusion. No probability/statistical controls needed
for a deterministic lookup; mechanics checks are not significance evidence.
Full corpus previously exposed; no blind evaluation or prediction. Raw
zero-based header-inclusive half-open coordinates; header role unknown.

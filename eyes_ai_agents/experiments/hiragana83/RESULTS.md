# A real 83-character syllabic repertoire; no literal solution

The Unicode-hosted mapping for **JIS X 0208 (1990)** has exactly 83 mapped
characters in its hiragana row: JIS 0x2421..0x2473, mapped to U+3041..U+3093.
This is an existing complete row, not a fitted 83-character subset of a larger
font inventory. It is **not** a claim that all Japanese writing, all hiragana,
or the modern Unicode Hiragana block contains only 83 characters. Iteration
and other marks can occur elsewhere; later additions extend the repertoire.

Primary source: [Unicode's legacy mapping table](https://www.unicode.org/Public/MAPPINGS/OBSOLETE/EASTASIA/JIS/JIS0208.TXT).
The source identifies this as one mapping of the 1990 standard, not an assertion
that all implementations use precisely the same mapping. Cached source bytes,
retrieval receipt, exact 83-entry inventory and hashes are retained here.

This offers a concrete example of why 83 observed symbols need not represent
26 individual Latin letters. A syllabic unit is a possible alternative. The
numerical match supplies **no Noita/creator connection**, established Japanese
language, plaintext, character order or cipher mechanism.

## One fixed literal check

Before output inspection, one rule was fixed: raw value0 indexes the first
character in the official hiragana row, value1 the next, and so forth. No
shift, reversal, reordering, romanization, mixed alphabet, language-model fit or
crib search was done. Both all1036full symbols and explicit1027body symbols
raw[1:n] are decoded and retained; header semantics remain unknown.

The resulting output supplies no coherent Japanese reading. For example, the
E1 literal starts `びゃうぱみぎれぞすまにょゃみちくをぉぐわ`; all body openings start
`ゃう`. These strings are generated candidate output, **not recovered text**.
The output is a mechanical lookup, and no semantic accuracy or statistical
significance score is claimed. This is not an exclusion of a keyed syllabic
cipher, arbitrary substitution, Japanese text under another encoding, or a
different source language represented by syllable-like units.

## Checks and scope

All 83 characters and an explicitly supplied kana phrase roundtrip before the
target lookup. The independent checker extracts the official row with a regex,
compares it to Python's standard Shift-JIS codec using bytes829F..82F1, checks
every source mapping and full output, and inverts all1036decoded characters.
It binds source/receipt/corpus/runner/protocol/alphabet-key/result/checker hashes.
The sole analysis corpus remains data/corpus.json; no benchmark replaces it.
Coordinates remain raw zero-based, header-inclusive, half-open. Everything is
previously exposed; no unseen split, forecast, fitted key or language selection.

```text
uv.exe run --no-project python -X utf8 -B experiments/hiragana83/check.py
```

Stop at this literal check. The general idea of syllable-sized units remains
open, but the count match alone does not warrant a Japanese key-search pipeline.
The Noita Eyes mechanism, key, plaintext and language remain unestablished.

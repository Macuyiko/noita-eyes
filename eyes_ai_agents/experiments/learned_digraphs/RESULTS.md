# Learned digraphs: no coherent Eyes readout

No key or plaintext recovered. All18actual/control full strings,4108expanded
characters, were reviewed and were incoherent. The actual reserve language
score was-4.378172per character, the structural control-4.320902. These heuristic
scores and isolated word-like fragments do not establish meaning or a crib.

| Diagnostic | Reserve characters correct /696 | Complete blocks correct /348 | Prefix/full raw-label coverage |
|---|---:|---:|---|
| Fresh pool0 | 376 | 138 | 77/79 |
| Fresh pool1 | 101 | 0 | 81/83 |

Both unknown-map recoveries were weak. They were prospectively diagnostic,
not admission gates; actual and control were exploratory from the plan. This
does not exclude the hypothesis. Actual prefix coverage is83; incomplete
diagnostic coverage is not equivalent to the full target support.

## Different scope from the fixed dictionaries

Each of83body symbols maps to a distinct two-character string, learned freely
from all1369English letter/digit/space pairs. No token strings are supplied as
a fixed list, unlike N58/N238; no source passage, plaintext alignment or crib
is supplied, unlike N218. Pairs concatenate without overlap, so N308's
overlapping-endpoint contradiction does not apply. This is an explicit
hypothesis, not evidence for English or an83-unit historical alphabet.

Raw0is external metadata by hypothesis. Full sole corpus1036cells is retained;
1027body symbols expand to2054characters. Fit679pairs/1358characters, freeze,
then evaluate348pairs/696characters. Raw positions are zero-based,
header-inclusive, half-open. Expanded character boundary for raw position r>=1
is2*(r-1). No cross-panel or train/reserve scoring joins. All target/source
information previously exposed; retrospective, not blind validation.

The objective is a character quadgram language score plus monogram KL prior,
using pinned N282English37tables. It is a language-prior heuristic, not the
normalized likelihood of a restricted-codebook/no-repeat generative cipher.
The free ordered codebook costs log2(1369!/(1369-83)!)=861.1088bits before
language/model/resource/selection costs; no short-description intent claim.

Exactly four fits, eight starts of250000proposals each (32starts/8million
nominal proposals), completed without timeout. Moves were80percent endpoint
replacement and20percent whole-block swaps, with pair uniqueness enforced.
All1369pairs remained legal; training-bigram weights only initialized the
codebooks. All eight maps per fit were retained; the highest native prefix
score selected the key, which was frozen before reserve/fulltext reading.
No later seeds, maps, move mixtures, language, framing or inventory restrictions
were tried. Timings are not controlled performance comparisons.

The two fresh diagnostic pools and plaintext streams were generated from the
same character language model, with the previous codeword excluded. They are
not coherent natural-prose samples or language-model-independent recovery
tests. No coverage filtering/resampling occurred. Supplied pool keys exactly
decode their generated bodies, which is mechanics, not key recovery.

The unchanged N242control preserves rawcounts/bigrams/repeated-fourgram
multiplicities. Its prefix rawtrigram Counter differs, which the expanded
character quadgram objective can use. Both receive the same fitting/selection
budget; one control is not a statistical null distribution or a p-value.

## Checks and diagnosis

Before fits,128seeded endpoint/block changes match full scalar rescoring,
including changed-window counts. Independent check.py reconstructs source
normalization, all character tables from tuple Counters, exact model/pair-weight
hashes, both pool/stream RNGsequences, complete true-key decoding, all32retained
unique codebooks, scalar prefix/reserve scores, selection/freezes/fulltexts,
coordinate conversions and exact recovery counts. PASS, with no fixes or
changed outcomes. It does not replay every proposal or certify global optimum.

A disclosed post-selection, no-refit diagnostic finds that both true keys
outscore the selected keys on training: true-2062.255 versus selected-2829.959,
and true-2007.486 versus selected-3169.612. Thus this run failed to optimize
known valid cases well; it does not provide a calibrated exclusion or identify
the cause of failure. Truth was not used to rescue a branch or alter fitting.

Result SHA-256:
b32b8ab40b74e6da91af2218ed69bab20ad5938a88a1594ddfa60cd2adfb91e4

Checker SHA-256:
e3a3be3f185b20bb55d9ffd30d7ae37e7de68c753ebb9cbf300fc4185c3f5f6a

Exact corpus/code/plan/model/initializer/input/key hashes are in result.json
and per-fit freeze files. Verify:

    uv run --no-project --with numpy==2.3.5 python -X utf8 -B experiments/learned_digraphs/check.py

This optimizer is parked; no automatic larger-budget/code-length/model sweep.
General nonoverlapping codeword mechanisms remain open. The puzzle is unsolved.

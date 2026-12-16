# Two quinary trigrams as three Polybius coordinates

Hypothesis: for consecutive trigrams a=(a0,a1,a2), b=(b0,b1,b2), the three
plaintext coordinate labels are5*a0+b0,5*a1+b1,5*a2+b2. One shared arbitrary
permutation of a25-letter English alphabet (ASCII lowercase, j merged into i)
maps the25 coordinates to letters. Row/column transpose or one shared quinary
digit permutation is absorbed by that arbitrary square. No other within-trigram
digit order, pairing phase, language, padding or transform is fitted.

Freeze TWO arrangements:
raw: all1036 values concatenated in canonical panel order, pairs from fullstream0.
zero_delimited: N222's FIRST parity-compatible order (E3/W3 swapped), remove000
delimiters and pair from immediately after each zero. Six interiors, all even;
all1030 nonzero values retained. That ordering was selected for EVENNESS on
already-exposed data, not an independent clue or a language-selected discovery.
No other panel orders will be tried after language results.

Resource: pinned N06 en.txt/Sherlock Holmes; independently strip Gutenberg
markers, lowercase ASCII letters, j->i. First70percent trains add0.1 smoothed
quadgram scores. Last20percent supplies the two planted texts only; no overlap
with model training. Resource and target were exposed in earlier work. New keys
are fresh, but this is not blind discovery. Target analysis ONLY data/corpus.json.

Fitter:8 restarts,200000 swaps each; restart0 frequency initialization, others
fixed seeded random permutations. Metropolis temperature20->0.2 linearly;
retain best training key. Then <=50 best-improving full300-swap cleanup moves,
stopping at local optimum. Select the best TRAINING score only. Parent75s and
inner55s per fit; UNKNOWN on timeout, no restart/budget expansion. Fit first
floor(2*N/3) decoded letters, supply ONLY that prefix to worker. Freeze key,
then decode/score remaining letters and inspect whole outputs. All is exposed
retrospective evaluation; no claimed known plaintext for actual panels.

Gate before actual fits: two independently keyed planted texts at respective
decoded lengths1554/1545, from disjoint fixed resource-tail windows. Round-trip
the coordinate/trigram packing. Both frozen keys must recover >=99percent of
reserved letters. Otherwise actual/control fits UNRUN. Synthetic trigrams may
use0..124; they are explicit benchmarks, never substituted for actual0..82 corpus.
Check scoring by independent scalar sum and permutation bijectivity. No imported
old solver/framework: resource bytes only. Exact input/code/model/key hashes.

One control per arrangement: same single global random bijection of0..82 on ALL
1036 raw cells, preserving numeric range, copies and equality patterns. Fix0 in
the zero_delimited case so delimiter positions and pairability remain unchanged;
use the SAME zero-fixing bijection for raw. This is a structure-preserving
comparison, not a calibrated p-value. Identical fitting/selection budget.

Falsifier for a useful lead: frozen outputs are incoherent and show no useful
reserved-language advantage over controls. Heuristic failure is NOT a cipher,
language or coordinate-code exclusion. Even fluent output would need whole
corpus replay, meaningful interpretation and independent evidence/prediction.
Record full1036 inputs, selected/excluded coordinates, derived origins, all
restart keys/scores and frozen suffix outputs. Coordinates canonical zero-based
header-inclusive half-open; decoded-letter coordinates explicitly separate.
Add concise ledger entry and verify baseline. Stop after these fixed modes.

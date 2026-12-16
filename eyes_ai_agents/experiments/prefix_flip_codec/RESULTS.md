# Literal prefix-flip positional codec: no plaintext lead

One new fixed deck rule was tested: raw r selects position r of an 83-card deck,
outputs that card as a latent character ID, and reverses positions [0:r+1).
This is distinct from N293 move-front/back and N282 emitted-label middle insertion.
There is no construction evidence favoring this rule; it is an exploratory hypothesis.

Any shared initial ordering C is absorbed into the static character map H[i]=G[C[i]].
Proof: at every position the physical deck is C applied pointwise to the numeric
deck. A position-only reversal preserves this equality; emitted characters are
G[C[id]]=H[id]. This covers arbitrary shared C without recovering its historical
value. Panel-dependent initial orders and arbitrary rank relabelings are outside
the model. Raw integers are ordinal positions here, not emitted card labels.

Four frozen combinations: h0/h1, English63/Finnish69 case-sensitive letters, digits
and space. No 26-letter limit or language identification is assumed. The first
symbol is ordinary in h0, external in h1. Each combination had two fresh C/G/carrier
plants and one actual/control pair. All eight plants recovered 95.11–98.56% of
348 reserved characters, passing the frozen 90% gate. Fresh keys used known source
books at fixed offsets21000/24000 of the last20%; both complete resources and all
passages were preflighted before any fitting. Books are not blind source tests.

All 16 fits finished, eight starts each, 250000 proposals/start: 128 starts and
32 million proposals. Highest prefix score alone selected each key; no extra
seeds, new profile, variant or model change followed target evaluation.

All 72 complete actual/control strings were inspected. No coherent English or
Finnish reading was identified. Short word-like fragments occur in both actual
and control strings; they are not promoted to meaning. Reserve scores:

| Profile | First-cell policy | Actual | Control |
|---|---|---:|---:|
| en | h0 | -1735.346 | -1682.523 |
| en | h1 | -1730.824 | -1766.017 |
| fi | h0 | -1535.237 | -1567.366 |
| fi | h1 | -1436.163 | -1504.720 |

The control preserves raw counts, bigrams, repeated four-grams and split endpoints,
but not necessarily the derived-card statistics. One control and these scores
are not a p-value, significance claim, or recovered language.

Independent validation uses per-card position arrays with pos<-r-pos for pos<=r,
versus producer list reversal. It verifies the actual/control transformed streams,
all eight physical supplied C/G plants and source text slices, numeric H absorption,
all selected keys/text/Counter scores/train selection/accuracies and input/key/model
and code hashes. 3888 tiny absorption fixtures run before target admission, with
independent checks after evaluation. The language-model builder is shared; the
nonselected restart maps and all individual proposals were not independently audited.

Full 1036-cell sole data/corpus.json loaded unchanged. Modeled cells1036/h0 or
1027/h1, training688/h0 or679/h1, reserve348. Deck state carries through the split;
no cross-split four-grams are scored. All actual data previously exposed, hence
no untouched historical forecast. Coordinates raw zero-based/header-inclusive/
half-open. No old workspace code or bulk framework was used.

Conclusion: no plaintext lead under this literal numeric prefix-flip rule and
four declared profiles. This is heuristic nonrecovery, not a general deck,
prefix-reversal, cipher or language exclusion. No actual mechanism/key or initial
deck is identified. Do not expand flip orientation/rank/clock variants after failure.

Reproduce run.py then check.py with uv, numpy2.3.5, numba0.62.1, Python -X utf8 -B.
Exact hashes and selected outputs are in result.json and check.json; review.json
records manual full-output assessment. Baseline verification remains separate.

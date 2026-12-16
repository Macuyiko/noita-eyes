# N13 — invariant-repeat map recovery gate failed

**All eight fresh plants fail. No Noita fitting occurred. No cipher/language
exclusion, encryption key or plaintext follows.**

This is a new recovery method within N08's unchanged unknown-initial-deck
move-front/homophonic hypothesis. It uses M01's initial-key-independent repeat
ranks and masks first occurrences, attempting to recover only the rank-letter
map before fitting a deck. It does not rewrite N08's failure into success.

Each fit completed eight 250,000-proposal restarts (two million proposals).
Both fresh plants in all four fixed English/Finnish space/letter modes fail
the frozen >=90% repeated-position training AND suffix recovery gate:

| Mode | Plant 0 train / suffix | Plant 1 train / suffix |
|---|---|---|
| en_space | 22.4% / 14.6% | 3.8% / 5.2% |
| en_letters | 32.3% / 23.8% | 13.1% / 7.3% |
| fi_space | 19.6% / 16.3% | 13.3% / 10.0% |
| fi_letters | 6.4% / 9.7% | 11.2% / 17.7% |

Only 229–245 of 688 training cells and 230–246 of 348 suffix cells have
initial-key-independent ranks. The fitter sees neither true deck/map, full
carrier stream nor plaintext. The eight plants use fresh reserved offsets
18,000/21,000 and new random decks/maps/carriers, not N08's exposed examples.

## Independent checks

Pre-fit tests confirm repeat invariance under 16 random actual decks, all 16
missing-character probability patterns, 512 accepted/rejected local score/cache
trials, fixed sentinel behavior and selected best-state rescoring. The score
marginalizes joint quadgram probabilities over missing characters without
collapsing gaps; overlapping windows are not independent observations.

The independent auditor imports no optimizer. It normalizes the pinned sources,
regenerates every plant, uses actual card lists, builds scalar Counter marginal
probabilities, rescores all 64 restart keys and verifies training-only selection,
all map/source hashes, budgets, masked texts, suffix accuracies and gate decisions.
The entire canonical corpus is loaded only to establish its full nine lengths
and hash; there are no real-data fits or purported target predictions.

## Post-evaluation failure diagnosis — no refitting

DIAGNOSTIC_PROTOCOL.md was written **after observing all failures**. It compares
the frozen candidates with oracle TRUE planted maps under the unchanged score.
It does not change a gate, select a new key, refit or inspect Noita for fragments.

Every fitted candidate scores **234–519 nats better than the true map on
training**, but **1,112–1,585 nats worse on the suffix**. True maps beat every
constant-letter baseline in both splits. Therefore merely finding a higher
training score would not repair these observed failures: already-found wrong
maps outrank the true map on this sparse training objective. This diagnoses
overfitting in these cases, not impossibility of the cipher or every recovery
method. Repeat-selected true-letter histograms also differ from the resource
more than full-text histograms; the missingness is not independent erasure.

Do not increase this run's budget, choose more favorable seeds, remove the
prior after seeing the suffix, or promote a readable fragment. A different
objective or full-key algorithm needs a separately justified new protocol.

## Reproduce and hashes

```text
uv run --no-project --with numba python -B experiments/repeat_rank_language/test_engine.py
uv run --no-project --with numba python -B experiments/repeat_rank_language/run.py
uv run --no-project python -B experiments/repeat_rank_language/check.py
uv run --no-project python -B experiments/repeat_rank_language/diagnose.py
```

- results/repeat_rank_language.json:
  `41ccbfeb6d388ac03c291b3538ff75f2ff9ffa38ffe20c73943097cb41e2bc4c`.
- results/repeat_rank_language_audit.json:
  `b5afa28b5dd99461f62c86563a7c2ef0fa5524a1b6ae5aeef63345a0d32d0a76`.
- results/repeat_rank_language_diagnostic.json:
  `0080221e188b77e5eaeb9a0e5fdf8a57e7bd5f045802a25fe1204898ba9c78bc`.

Exact input/resource/code/model/planted-key/fitted-map hashes are in the reports.
Coordinates are zero-based, header-inclusive, half-open. The rank-letter map
alone has 82*log2(alphabet_size) parameter bits; no initial deck is recovered.
This intermediate capability gate is not independent validation of an actual
solution. The full mechanism/key/meaningful-plaintext objective remains unfinished.

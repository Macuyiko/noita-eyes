# N363: position-input top swap gives no coherent plaintext

The simple two-card-swap decoder passed all eight known-answer checks, but all
four actual English/Finnish/framing readings are incoherent across nine panels.
The four control readings are also incoherent. All72complete actual/control
strings (8252characters) were reviewed; word-like fragments were not adopted
as cribs. This is a failed decoding attempt, not a formal language/family exclusion.

The model treats rawr as an address: read card D[r], output its character,
then exchange D[0]/D[r]. An arbitrary shared initial order C is absorbed into
H[i]=G(C[i]), leaving one unknown83-entry homophonic character map. This can
also be viewed as an addressed-cell/register swap, not a claim of a particular
Turing-machine recipe. The user's magician/simple-machine preference motivates
the bounded test; it is not evidence that the author used it.

This direction differs from the previously studied card-label top-swap decoder
which infers selected positions. They are inverse transforms, not generally
the same transformation on a given stream. For example raw[1,2,1]yields latent
cards[1,2,0]in this direction and inferred positions[1,2,2]in the other.
Earlier endpoint insertions and prefix reversals do not perform this swap.
No other update policy, initial-order search, rank relabeling, key phrase or
clock parameter was added.

| Diagnostic | Reserved character recovery |
|---|---|
| English37/h0 | 343/348,347/348 |
| English37/h1 | 343/348,347/348 |
| Finnish40/h0 | 331/348,347/348 |
| Finnish40/h1 | 342/348,347/348 |

All passed the frozen90%admission gate. Keys, initial decks and carrier choices
are fresh; cached prose at fixed final20%offsets21000/24000had previous exposure.
No unavailable text, raw-coverage conditioning, no-double rejection, replacement
fixture or rerun occurred. This is limited same-resource calibration, not full
arbitrary-key or cross-author recovery.

All16fits/128starts/32million nominal proposals completed, with no600second
between-start safety. Highest training objective alone selected one map, saved
before suffix evaluation. All83latent labels occur in actual/control training
under both framings; no reserved cell uses an untrained label.

| Model | Actual reserved score/character | Control |
|---|---:|---:|
| EN37/h0 | -4.912645 | -5.064627 |
| EN37/h1 | -5.009917 | -5.095599 |
| FI40/h0 | -4.080862 | -4.676952 |
| FI40/h1 | -4.320883 | -4.336253 |

These are smoothed4gram-plus-monogram heuristic scores. Actual beats this one
control in all four cases but does not produce meaning. One control is not a
null distribution/p-value, and transformed nuisance statistics are not all
matched. In particular the control has11top-index0events versus six actual.

The raw-label control preserves every equality, copy, isomorph, frequency
multiplicity, length and no-adjacent-repeat property. Permutations fixing0would
be a model gauge and uninformative negatives; instead the frozen construction
moves0to82after permuting the other indices. This tests the distinguished index,
not equivalently renamed unknown card labels.

After the first modeled output, r=0iff the latent card repeats its previous
value, so every zero forces a doubled decoded character. Homophones can make
additional character doubles at nonzero indices. All six actual zero events
obey this conditional decoder property; that is not a recovered interpretation
of zero or evidence it is a plaintext letter/marker.

Pre-fit21030small initial-order/rank-word cases verify absorption, inverse
roundtrips and the zero-repeat identity. The independent checker uses inverse
positions instead of mutable deck lists; replays all8288fixture raw cells;
verifies source offsets, C/G/Hkeys and gauges; reconstructs both dense language
models through the pinned independent N355Counterbuilder; checks all128saved
maps/scalar scores, selection within1e-6, freezes, full outputs, accuracy, control
and hashes. PASS. It does not inspect all proposals or prove global optimality.

Fullsole1036corpus is unchanged. h0fits688cells/all1036modeled; h1explicitly
discards external raw0without processing it and fits679cells/1027modeled.
Both reserve348characters; decoder state carries across the split. Raw
coordinates are zero-based/header-inclusive/half-open. All actual data are
preexposed; this is retrospective evaluation, not a blind discovery.

Result SHA256:
edecba43bff0dc3a8ce704ebdf59f7c123202579552d2383eaee9db34b0d6e5d.
Checker SHA256:
bf96a088e25981d9961ddd85300010416cfbddb5efc37accb3bb0c3f98629c46.
Corpus/model/helper/code/plan/source-key/frozen-map hashes and full strings
are retained. No physical initial deck, historical key, language or plaintext
is identified. This exact decoder is parked; the outcome does not justify
more ordinal/update/alphabet variants or treating a control edge as a solution.

Commands:

    uv run --no-project --with numpy==2.3.5 --with numba==0.62.1 python -X utf8 -B experiments/position_top_swap/run.py
    uv run --no-project --with numpy==2.3.5 python -X utf8 -B experiments/position_top_swap/check.py
    uv run --no-project python -X utf8 -B verify.py

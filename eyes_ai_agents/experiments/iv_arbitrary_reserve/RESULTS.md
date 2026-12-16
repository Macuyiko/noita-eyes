# N188: arbitrary-reserve IV formulation validated, no key search

The supplied-key reduction, inverse canonical replay and membership-count
conservation pass independent checks for arbitrary reserve permutations under
the IV framing. ALL cycle partitions are permitted. No actual/control fit,
native solver call, target compatibility/exclusion, plaintext, language or
historical key is claimed. The puzzle remains UNSOLVED.

This is an IV/cap30 validation of a broader model, not another type1+81
negative. N48's ordinary-first/cap26 exclusion is unchanged; N49 already
validated the analogous general-permutation ordinary-first reduction. N50's
failed native recovery gate is not repaired or relabelled. The algebra below
is a model-conditional deduction, not a new ciphertext observation or evidence
that Noita uses this construction.

## Equivalence and conservation

At common reset C the top u has no reserve token; every other initial card x
owns token x. The first raw h swaps to top with no reserve update; if h!=u,
u inherits h's token. Each body selector emits/swaps a non-top card, passing
its token to the former top, then applies arbitrary reserve permutation R.
Consequently token ownership depends only on raw outputs and u; reserve
permutation/order changes locations, not those transfers.

If q(x) is token x's initial reserve position, induction on body t gives its
position R^t(q(x)). Define G=q^-1 R q, A=q^-1(S), with S the shared set of at
most30 physical selector positions. Then every observed body token requires
G^t(x_u[t])in A. G is a permutation on ALL82 non-u labels. No token coverage
assumption or fixed cycle type is needed.

Conversely supplied u/G/A admits canonical C=[u]+sorted(other labels).
Conjugate G into that canonical physical reserve order and select the rank
of G^t(x_u[t]) at each body step. The original observed card is emitted and
the ownership induction continues. Thus a membership witness reconstructs
a full mechanical prefix witness. Arbitrary original C/order is a gauge
with R/S transformed accordingly, not an independently identified key.

For M[t,x]=1[G^t(x)in A], M[t+1,x]=M[t,G(x)]. Since G bijects the labels,
sum_x M[t,x]=|A| at EVERY time. Finite validation supplements this argument;
finite fixtures alone do not prove all deck sizes or lengths. Enforcing this
entailed conservation on every layer may help future propagation, but no CNF
or solver improvement is implemented or measured here.

## Scope, sources and independent verification

All31468 degree2..4 cases exhaust arbitrary initial decks, reserve permutations,
support subsets, IVs and length3 selector words:94404 body cells.1204 separate
membership matrices include empty supports, for which nonempty words do not
exist. Tiny digest:
4b875cad0c2d8ff9909eed36233fb6e6e06bf4f955e8d30b8ce936387b3db51f.

32 fresh seeds188001..188032 draw arbitrary83-card decks, arbitrary82-reserve
permutations,30 distinct active positions, random IVs and uniform selectors
at the original nine lengths. Each also has a global relabeling188101+i;
65728 original/related body cells replay exactly. These are supplied-key
checks, not blind decision/key recovery or64 independent sources. No seed
rejection or coverage conditioning: prefix token coverage ranges72..82;
inactive cycles and incomplete coverage are retained. Exact C/R/S and normalized
u/G/A hashes, permutations, matrices and selected-rank streams are in report.

Independent checker imports no producer/codec/old framework. It uses literal
card-position tables instead of producer deck lists, fixed-slot card swaps
instead of ownership dictionaries, and inverse-image active sets instead of
forward-power membership. It reproduces every tiny receipt and source RNG,
original/global card stream and canonical physical replay. Five malformed
G/token/extra-IV-update/conservation/wrong-canonical-key fixtures are rejected.
Both producer and checker exit0. This validates supplied keys, not a search
algorithm's ability to find unknown G/A/u.

The sole actual corpus is data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all1036 cells. All83 candidate-head ownership streams are hash-bound only;
none is fitted/scored for model feasibility. A future search would use679
full[1:floor(2*n/3)) cells, t=fullpos-1;348 suffix cells not fitted here.
Positions are zero-based/header-inclusive/half-open. Target already exposed.
There is no target statistic/control comparison or p-value in this validation.

Next: a separately validated encoding/runtime with conservation on all time
layers and fresh unknown-key decision calibration. Correct semantics and
supplied-key replay do not justify running an uncalibrated target search.

Commands (both exit0):

```
uv run --no-project python -X utf8 -B experiments/iv_arbitrary_reserve/run.py
uv run --no-project python -X utf8 -B experiments/iv_arbitrary_reserve/check.py
```

report.json binds corpus/protocol/producer hashes; audit.json binds report and
independent checker. No old executable workspace, game execution, external
messages or web requests were required.

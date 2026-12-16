# Fourteen-card fixed-read pair pivot is excluded even with aliased output labels

N839 gives a direct ciphertext exclusion for one precise construction, with no
plaintext-equality, language, key-order, common-reset or statistical premises.
It also supplies runnable known-key codecs and checks why reversibility and
no doubles alone do not establish perfect isomorphism.

## Exact construction and capacity proof

Use n distinct cards, pivot position0 and fixed read position1. Input chooses
j>=2. Output a fixed label of unordered pair{deck[1],deck[j]}, then cycle
0<-1<-j<-0. Permit any many-to-one pair-label chart. There are no auxiliary
outputs, silent operations or extra mutations. This differs from N637's
13-card model with five auxiliary symbols: here the pair alphabet itself can
be compressed into83 labels. It is a specialization of the two-varying-read
pivot proposal; the two freely varying read positions are not excluded here.

After one move, the new fixed-read card belongs to the preceding output pair,
while that pair's other card is now the unavailable pivot. Consecutive
underlying pairs are therefore distinct and share a card. Each pair in an
n-card deck has exactly2(n-2) distinct incident pair neighbours.

If a ciphertext label c represents q(c) underlying pairs, the number d(c) of
its distinct other ciphertext neighbours is at most2(n-2)q(c). Different labels
have disjoint fibres. Thus necessarily:

```text
sum_c max(1, ceil(d(c)/(2n-4))) <= n(n-1)/2.
```

This generously allows arbitrary aliases, even charts that would be ambiguous
to decrypt. Rejecting that relaxed condition rejects all deterministic charts
for this construction.

| First cells treated as external | Observed labels | Degree>24 labels | Required pairs for n14 | Available |
|---|---:|---:|---:|---:|
|0|83|16|99|91|
|1|83|15|98|91|
|2|83|15|98|91|

Fourteen cards cannot supply enough pairs. Indeed only nine labels with at
least25 distinct neighbours, plus the other74 observed labels, already demand
92 pairs. Each framing has a certificate listing25 actual adjacency witnesses
for each of nine such labels and first occurrences of all83 labels. All witness
coordinates are independently replayed. These overlapping edges are proof
ingredients, not independent statistical samples.

The finite n3..20 necessary-bound scan first passes at n15, requiring93 of105
pairs in every framing. Therefore **at least15 cards are necessary within this
fixed-read construction**, allowing arbitrary aliases. A passing n15 capacity
does not prove chart/history feasibility. Adding auxiliary outputs or changing
the update/read rule is outside this exclusion.

## Constructive codec and isomorphism check

codec.py provides encrypt(inputs,key,chart) and decrypt(ciphertext,key,chart).
For14 cards the chart is lexicographic pair rank modulo83. Its eight collisions
join disjoint pairs. For15 cards a deterministic, target-independent procedure
merges disjoint pair fibres until83 labels remain. Both complete charts have
matching fibres: a card appears at most once in each output label's fibre.

The decoder knows the current fixed-read card, so it uniquely selects the
incident pair within that fibre and recovers j. Each state update is a3-cycle.
Consecutive underlying pairs intersect, so they cannot share a matching-fibre
label. Thus these prototypes are forward-decryptable and universally avoid
adjacent identical ciphertext for all their inputs. The operation alphabets
have n-2 entries; no natural-language alphabet is inferred.

Aliasing costs another desired property. From two reachable states of the
**same key/chart**, the identical input word[0,1,2] can yield:

| Prototype | One output | Another output |
|---|---|---|
|14-card|4,9,4|35,80,40|
|15-card|1,29,1|0,26,31|

Their equality patterns010 and012 differ. The entry states have explicit
64-input histories from one identity initial deck. Therefore these specific
compressed prototypes are **not universally perfectly isomorphic**, despite
reversibility and no doubles. An injective pair readout would preserve the
entry-card relabeling; a noninjective chart need not preserve its output
equivalence classes. This is an exact counterexample for each prototype,
not a proof that every aliased construction or15-card model is impossible,
or that the puzzle is required to satisfy a universal isomorphism axiom.

The predeclared search examines8192 fixed-seed64-input histories per prototype
with the fixed three-input word. The checker verifies the selected reachable
histories and outputs directly; it does not rerun the entire sampling census
or turn the counts into a probability claim. These are mechanism-property
counterexamples, not fitted puzzle plaintexts.

## Validation and limits

Four fixed physical sources use the nine actual panel lengths,4144 cells total,
without coverage resampling. All happen to use83 labels. Independent inverse
positions reproduce every encrypted cell and every recovered input, verify
no doubles and satisfy the relevant capacity bound. The14-card controls need
90/88 pairs by the bound, and the15-card controls91/89, within their capacities.
They test necessity/codec correctness, not statistical similarity to Noita.

All1300 input words of length5 at n3..6 verify the incident/distinct pair
property (card relabeling transfers arbitrary starting decks). All729 maps
from the six four-card pairs into three labels verify the degree/fibre bound,
including ambiguous charts. Four bijective renamings preserve every actual
capacity decision. These are invariance controls, not null replications.
Independent audit PASS: all three full-corpus degree censuses/certificates,
four physical codecs, four reachable isomorphism counterexample entries,
all tiny words/charts and input/chart/key/code hashes. No SAT/CP timeouts or
unknown-key fitting are involved.

Sole actual data/corpus.json loaded in full1036 cells, SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All positions raw zero-based/header-inclusive/half-open; each framing simply
omits the explicitly named first0/1/2 cells from within-panel adjacency counts.
No panel joins count. All target structure was exposed, no holdout forecasts,
actual key, plaintext, language or solved-puzzle claim. Exact key/chart/input/
code hashes and certificates are retained in result.json/sources.json/audit.json.

```text
uv.exe run --no-project python -B experiments/aliased_pair_star_capacity/run.py
uv.exe run --no-project python -B experiments/aliased_pair_star_capacity/check.py
```

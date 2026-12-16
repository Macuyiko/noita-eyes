# E1/W1 need at least eight positionwise operation changes, conditionally

Under the ordinary fixed-position-permutation/emit-top model, the aligned
E1/W1 traces require at least EIGHT differing chosen inputs. This is a new
derived bound from previously seen ciphertext, not plaintext recovery or a
new independent ciphertext observation. No alphabet, language, key, plaintext
crib or same-input isomorph premise is used.

The model updates D<-D compose P_input and emits D[0], with arbitrary shared
key and arbitrary initial states. If two aligned chosen inputs are identical,
the relative card bijection stays constant. Thus a same-label/different-label
conflict between trace cells i<j forces at least one differing chosen input
among the intervening output positions[i+1:j+1). Counting disjoint such
intervals proves a lower bound, without solving a cipher key.

Eight disjoint source certificates, in raw zero-based/header-inclusive/
half-open coordinates:

| Ciphertext cells compared | E1 values | W1 values | Must contain a changed chosen input |
|---|---|---|---|
|7 and25|29,80|29,29|[8:26)|
|27 and33|40,40|30,25|[28:34)|
|41 and50|44,72|44,44|[42:51)|
|54 and59|3,49|64,64|[55:60)|
|59 and68|49,71|64,64|[60:69)|
|70 and73|74,74|68,36|[71:74)|
|74 and78|19,41|13,13|[75:79)|
|84 and89|79,31|62,62|[85:90)|

For example, if all inputs from raw8through25 were equal, one relative
bijection would need to send both29and80to29. That is impossible. These eight
input intervals do not overlap, so at least eight positionwise differences
are required. The same bound holds for entryraw0 and entryraw1 conventions.

E1/W1 raw[0:99) uses99visible states/98following transitions. Alternatively
raw[1:99) uses98states/97following transitions, valid when raw0 is external
metadata. The entry cell is not counted as an input to these traces. W1's
last4cells are unpaired; other panels do not constrain this query. All1036
sole corpus cells are loaded unchanged; no truncated analysis corpus replaces
data/corpus.json. Initial states need not be equal, and first-symbol function
is not established.

The interval-stabbing relaxation also has an eight-cut upper witness:
[25,33,50,59,68,73,78,89]. Each resulting block admits a partial bijection.
An independent segmentation calculation finds116640optimal cut sets; no raw
position is mandatory across them. Thus8is exact for the RELAXATION with free
relative maps at cuts, not proved attainable by any single actual cipher key.
These cuts are not recovered plaintext edit locations. More differences are
possible, including cuts outside the optimal relaxation sets.

This counts chosen permutation inputs. If each plaintext character selects
one fixed permutation, it is also a lower bound on aligned character
differences. With state-dependent/homophonic choices, the same character
could select different operations, so no eight-letter claim follows. It is
not Levenshtein distance: one insertion may shift many aligned characters.
Independent read-head/state-dependent-output models are outside the stated
fixed-top semantics. No general deck/GAK/XGAK exclusion or message identified.

Before target analysis, all5460binary trace pairs lengths1..6 match exhaustive
partitions, including minimum cut counts and all optimal-cut position sets.
A supplied3-card/two-cycle one-change fixture has bound1and includes its true
change among allowable optimal positions. Twelve fresh37-input83-card full-
shape known keys preserve exactly four E1/W1 input differences; their bounds
never exceed4, without filtering/resampling. All12432known-key cells replay.

Sixteen global83-label renamings preserve all outcomes and source certificates;
these are exact invariance checks, not a statistical null. One unchanged N242
copy/bigram control has bound9in both framings; one control gives no p-value,
exceptionality claim or independent replication. All data previously exposed,
with no held-out predictive plaintext test or fitted key.

Independent check.py imports no producer. It builds the graph of all valid
segments using incremental forward/inverse maps, counts shortest paths and
possible/mandatory boundaries, verifies every source conflict, disjoint lower
certificate and upper cut/block witness, exhaustive tiny partitions, physical
inverse-position fixture replay and hashes. Final audit PASS; no fixes,
timeouts, budget changes or scope changes after evaluation.

Result SHA25660fa9499f6cac13ab74e10b816f34e515a05a391367ce39a4d5c7731669befc2.
Exact input/key/code/plan hashes in result.json; audit receipt check.json.

    uv run --no-project python -X utf8 -B experiments/stutter_change_bound/check.py

Practical consequence: an account with only one changed chosen operation
cannot explain the entire aligned E1/W1 body under this model. Similar text
with multiple differences remains possible; the bound does not choose a
mechanism or distinguish plaintext changes from state-dependent operation
choices. Overall puzzle still unsolved.

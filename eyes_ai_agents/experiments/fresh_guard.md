# When can swapping seen labels prevent doubles?

Every panel starts with the same deck. At each date a fixed input set
reads positions on the deck. A time-only program permutes positions after
each read. Additionally, after each read the encoder may permute the
identities of any previously displayed labels, including the current one.
This last choice can depend on the entire history. The guard requires no
immediate repeated output for **every** input sequence. No assumption on
which input sequences are natural language is involved.

Ignore the label swaps and call the set of underlying cards reachable at
time t by some input W[t]. First appearances are unchanged, because the
set of previously displayed labels always equals the set of underlying
cards previously read.

## Guard lemma

For each t after the start there must be an earlier u with W[u] disjoint
from W[t]. Otherwise choose at every earlier date a card in W[t]. Such
a sequence is possible because the underlying clock ignores the inputs.
Every label seen, including the last one, is still on a card in W[t].
Some next input therefore repeats it, whatever swaps were made.

Conversely, an earlier disjoint set guarantees that some previously read
card is outside W[t]. After displaying the preceding symbol, move that
symbol to this card by swapping two seen labels. This proves sufficiency
when arbitrary seen-label swaps are allowed. Necessity applies also to
restricted rules. A header excluded from the run is not in the seen set.

## Transporting an overlap

Let p be the period of the list of position permutations. Composing one
whole period induces a common bijection on initial card names, carrying
every W[i] to W[i+p]. This follows by writing the position-to-card deck
as D0 composed on the right with the successive position maps. There
is no requirement that the maps commute. Any overlap between W[i+kp]
and W[j+kp] thus proves an overlap between W[i] and W[j].

The script tests each t and looks for such an overlap for every earlier
u. Different u may use different k. The saved certificates list the raw
dates and panels of the two first appearances for each u in order.
An independent calculation checks the excluded periods by gap and residue.

For period five and h=0, E1[25] and E3[26] first display 80. For h=1,
W3[11] and W2[12] first display 26. Both imply that the very first two
reachable sets overlap. There is no need to identify the impossible
input pair or assume any plaintext equivalences.

All panels exposed, raw[h,end), zero based header inclusive. Run
uv.exe run --no-project python -B experiments/fresh_guard.py.
For each h and each period 1 through 17 a synthetic guarded key is
tested. Six global renamings per convention check invariance. A separate
finite game tries all seen permutations against all inputs on all 7776
sequences of five size-two sets drawn from four cards.

This does not cover input-dependent position updates, changing initial
decks, a hidden previous card that changes visible indexing, a preexisting
pool of swappable labels, or a guard that relies on forbidden input pairs.

## Separate unguarded search

The six remaining N2132 pause cases were also rerun without assuming a
guard. For a set T of clock offsets and saturation d, each label needs
one slot per distinct first-appearance offset in T, counted up to d.
At each rank count how many of those offsets a partial read set can
serve, capped at d. The sum over all ranks can grow by at most |T| per
additional slot. Reject a node if its best possible sum is insufficient.
All six reached ten million nodes. No unguarded exclusion follows.
Compile fresh_load.c to freshload.dll as in fresh_cover.md. Run
fresh_load.py and fresh_load_controls.py. The small three-group projection
disables whole-deck cuts. The 24 pinned keys use the cuts. Separate sample
checks recompute the demands and marginal bounds.

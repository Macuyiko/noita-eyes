# Minimum observed state count under the tied inputs

The four N577 alignments require at least 95 distinct observed
states if every tied plaintext input applies the same reversible
state update. The full-window policy forces 12 of the 83 eye
labels to have two states. Omitting each alignment's first input
tie lowers the bound to 93, with ten duplicated eyes.

For example, E1 and W1 both show eye 14 at raw position 37.
The preceding eyes at position 36 differ. If the input at 37
is identical in both panels, applying its inverse to the same
state could not yield two different preceding eyes. Therefore
the two occurrences of 14 must represent different states.

Exact binary-state assignments attain both bounds in the
transition-consistency model. Replayed equal-input transition
sets are injective partial maps on the assigned states. Each
can be extended to a permutation independently. The model may
give a separate input to every unlinked occurrence, and does
not require input to be uniquely inferable from an emitted eye.
It therefore gives a minimum for this necessary condition
rather than a decoder or a compact shared cipher.

Caboose full and repeat-only ties do not raise either bound.
Caboose alone yields no incompatible pair in this test, and
a one-state-per-eye assignment replays its partial maps. No
transition is contracted across a gap. All 26 named policies
deduplicate to 17 distinct partitions. Rule-scan closure
agrees with the graph traversal. A reversible three-context
plant needs three contexts and rejects two; its two-context
projection passes. All windows previously exposed, all 1036
cells loaded. Hashes and certificates are in result.json.


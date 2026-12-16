# A partial decoder with the fewest observed states

With all four windows' inputs tied, a reversible cipher with
deterministic decoding from the current state and next visible eye
requires 96 observed states. N582's 95-state bound for reversible
transition consistency alone is one state short.

The E1 and W1 eyes at positions [29:33) are 81, 21, 19, 0 in
both panels. At position 33 they diverge. If the input at 33 is
shared, the states at 32 must differ. If the states had agreed
anywhere in [29:33), deterministic decoding across the remaining
identical eyes would have made them agree at 32. Thus each of
those four eyes needs a second state. Of them only 81 was absent
from N582's list of forced duplicates.

Enabling just that extra state gives a replayed observed-path
decoder with 18 arbitrary input codes. The entry-trimmed policy
admits a 93-state observed-path decoder with 19 codes. Each
achieves the per-state code lower bound for its chosen state
assignment. This is not a global minimum over all state
assignments. Adding Caboose full or repeat-only ties for any of
the four gap pairs preserves both results. All 1027 transitions
are decoded from the assigned raw-0 panel states, and the
observed transition set for each code is a partial permutation.
Unseen transitions and the language mapping were not recovered.

The toy two-input control and deliberate ambiguous-transition
negative passed. Every target decoder was replayed, with input
equality, forward uniqueness and reverse uniqueness checked
directly. The full corpus and tested windows were already exposed.
decoder.json records the exact input and code hashes.

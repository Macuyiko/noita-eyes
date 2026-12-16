# Smaller deck with pair-valued output: recovery remains unresolved

A distinct construction route is to represent an eye as an unordered
pair of identities in a thirteen-card permutation state. There are78
such pairs. Five auxiliary eye labels would require a separate output
class. This numerical decomposition is a hypothesis, not evidence of
the author's design. It was not identified in the targeted ledger search.

A possible abstract encoding step is:

```
output = eye_label[ unordered(state[i[input]], state[j[input]]) ]
state = state composed with fixed_shuffle[input]
```

Distinct input head-pairs permit unique forward decoding from the known
state. Permutation updates are reversible. Repeating an input word from
two different starting permutations changes every output by one induced
permutation of card pairs, so equality patterns are preserved. Seeing a
pair leaves the remaining card arrangement hidden; it does not supply
the complete state required by a simple visible-state chaining attack.
This describes a mechanism family, not parameters or a fitting key.
The five auxiliary outputs and their state/update semantics are not
specified by this pair-valued step; the tested model generously allows
arbitrary relative action on that separate class.

The finite test asks only whether the selected Eyes relative maps admit
this shared pair representation. Every one of78 edge types is assigned
an arbitrary eye; the five auxiliary eyes are unknown; every relative
map is induced by an arbitrary13-point permutation. This tests a broader
readout representation without guessing a canonical numeric eye chart
or an initial deck. It remains a necessary visible-action test, not a
full cipher-history construction.

The first original planted example timed out after ten seconds, with no
compatible embedding returned. The prospective gate therefore stopped;
the other two plants and both target fits were unrun. A separately planned
equivalent formulation canonically names vertices by first appearance,
removing global vertex-name symmetry. Its first fresh plant also timed
out after ten seconds; again no actual fits ran. Neither failure excludes
the pair-readout mechanism. No initial key, alphabet, mapping, model or
budget was changed in response to a target fit; there were zero target fits.

The standard-library audit independently checks all720 endpoint labelings
for each of twelve four-vertex fixtures, regenerates both full physical
plants, replays their generating embeddings, constructs canonical
representatives of both known keys and verifies all canonical naming
constraints. It also checks exact hashes and the zero-target-fit gate.
This verifies the fixtures and gauge, not recovery capability at size13.

All1036 target symbols are loaded from the sole corpus and previously
exposed. The proposed main and full maps use the corrected N605/N610
coordinates, zero-based, header-inclusive and half-open for intervals.
Those maps' repeated-input interpretation is a hypothesis. No language,
plaintext, historical mechanism, predictive key or statistical significance
is established. Further work on this route needs a stronger inference
method or independent structural evidence, rather than repeated unchanged
ten-second solves.

Commands: run.py and canonical.py with the uv ortools environment;
audit.py with standard-library Python. Exact receipts are result.json,
canonical.json and audit.json.

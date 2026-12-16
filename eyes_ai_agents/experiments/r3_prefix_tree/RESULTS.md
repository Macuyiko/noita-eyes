# Exact common-deck prefix tree for R3

Test the 191 still-unresolved tail-reversal, faro, Mongean and inversion settings from N1058, at their individual maximum windows that prohibit doubles structurally. All panels share a reset before raw 1. The complete input is data/corpus.json (all 1,027 body symbols). Truncations are explicit below. No aligned plaintext hypotheses or language scoring. All target data were previously exposed.

Use a tree of literal body prefixes. At each divergence, children share the same permutation of initial slot identities. The solver branches on whether each emitted label was at slot zero. An exact update permutes origin slots; each emission restricts the initial position of its label. At a leaf, all possible decks are given by perfect matchings of these demands, because updates are already fixed. A single initial chart is matched across all tree branches. Primary and alternate traversals enumerate both choices. A contradiction excludes a setting, a verified prefix key supplies only a prefix fit, and exhaustion of the node budget is unresolved.

| Body cells per panel | Additional information | Excluded | Replayable prefix | Capped |
|---|---|---:|---:|---:|
| 12 | Prefix only | 0 | 191 | 0 |
| 28 | Prefix only | 2 | 16 | 173 |
| 28 | Necessary full-body slot domains propagated into the prefix tree | 1 | 5 | 185 |

The three contradictions are distinct. Tail reversal is excluded at stride 55 with width 28 and stride 61 with width 22. Mongean is excluded at stride 11 with width 11. The alternate traversal corroborates all three. Earlier bounds plus the new contradictions leave 188 settings unresolved. No full key was found. A further exact full-body search reached the 100,000-node cap for each of the five settings that had a seeded 28-cell prefix fit. Their prefix keys extend to a median of 29 body cells per panel when frozen. They are not prospective held-out tests because the full-body domain filter supplied necessary constraints. The sixteen unseeded 28-cell fits extend to a median of 28.

Each 28-symbol method finds compatible physical prefix keys for five of the twenty synthetic cases and hits the node cap on the others. The independent Python audit replays every successful target and control prefix and checks the preserved corpus input. The alternate searches reuse the same constraint logic with different branch order. No capped branch is counted as a contradiction. All inputs and outputs are hashed in result.json. Raw coordinates are zero-based, header-inclusive and use half-open intervals.

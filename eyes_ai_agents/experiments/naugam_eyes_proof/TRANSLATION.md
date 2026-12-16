# Why a checked CNF refutation would exclude this physical model

This argument is about completeness of translation, not historical assumptions.
Let a physical83-card root and all nine positional-input sequences reproduce
the full1027 payload at D33/rightS8/K41. Give each root slot its7-bit card ID.
Every card ID is0..82 and every pair differs, so range clauses and each
pairwise XOR-disjunction hold. Assign every XOR gate its Boolean truth value.

The output uniquely determines its positional head in a permutation deck.
Thus common ciphertext prefixes under a common reset root necessarily have
the same heads/states. Merging identical ciphertext prefixes into a tree
does not assume unobserved plaintext equalities for this model. It is justified
by deterministic decoding. Set the one-hot selector at each tree edge to that
head. Set sequential-counter auxiliaries to prefix ORs: all exactly-one
clauses hold.

Evaluate each conditional swap's mux bits in the stored order. Exactly one
head is selected; inactive muxes copy their inputs, and the selected swap
uses both pre-swap endpoints. Even where candidate swap endpoints overlap,
the inactive swaps make no change. Rewiring references implements right8
rotation. Induction over tree edges gives exactly the physical deck at every
stored node and satisfies each defining four-clause mux relation.

The emitted label c is at the selected parent head and nowhere else, because
all updates are permutations. It moves to head+33+8 modulo83 in the child
and remains unique. Consequently every forward/reverse emitted-card channel
and every outside-window forbidding clause holds. These channels strengthen
Boolean propagation without excluding any physical history.

Therefore any physical key/history under these assumptions extends to a CNF
assignment. An independently verified DRAT refutation of the exact CNF would
exclude all such keys/histories; it would not merely show failed search.
The empirical encoder checks (tiny exhaustive roots/gate truth tables and
complete full-size positive known/returned witnesses) complement this argument.

The same fixed D/S setting with a smaller contiguous positional alphabet
K<=41 is a subset: choose the same heads, with additional selectors always
false. Its physical history also extends to the K41 CNF. Thus a verified
K41 refutation also excludes smaller K at D33/rightS8/common reset with the
same header/data representation. This is not an exclusion of different D/S,
arbitrary noncontiguous read windows, different roots per panel, special
headers/initialization, homophonic readout or other mechanisms.

No claim about the proof's outcome is made here; see result.json and audit.json.

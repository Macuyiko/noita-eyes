# All eleven frozen passage assignments fail the common-deck equations

Every passage assignment saved by N349 forces two different observed card
labels to occupy the same physical position under the specified deck model.
All eleven are rejected by ordinary permutation equations, even without the
additional distinct-head restriction. No UNKNOWN or resource limit occurred.

| Frozen source profile | Initial-top choices tested | Fixed assignments rejected |
|---|---|---:|
| letters | 5,66,75 | 3/3 |
| space | 5,29,66,75 | 4/4 |
| printable | 5,29,66,75 | 4/4 |

This rejects ONLY those eleven specific source-field/offset assignments. Other
passages were not searched or substituted after failure. N349's prefix witnesses
remain valid for its weaker relaxation; none is a cipher key or decoded text.
Neither this source collection as a whole nor the general deck family is
excluded. The puzzle remains unsolved.

## Stronger constraint tested

Undo the hypothesized header-selected label transposition T_(u,h), restoring
one common initial deck D for every panel. Put q=D^-1, so q(u)=0. Under fixed
position permutations and permute-then-emit-top timing, an entire plaintext
prefix a0..at gives

    q(C_t) = P_a0(P_a1(...P_at(0))).

Consequently reading the REVERSED full prefix from physical root0 under forward
P_a actions reaches the coordinate of the observed card. All first inputs are
retained; there is no independent first-letter/frame absorption per panel.
This common-root constraint differs from N320/N321's arbitrary-IV framing.

Build every reversed-prefix path with signed inverse edges. Mark the shared
root by cardu and every endpoint by its normalized observed card. Identical
card labels must denote identical vertices. Permutation determinism forces
equal destinations for equal signed letters from equal vertices. Every union
is recorded with either an observed-equality reason or an original-edge-pair
reason. A forced equality between endpoints marked by different card labels
is a contradiction, with no need to complete the unknown permutations.

The eleven cases all terminate with such an observed-card contradiction.
No distinct-head collision, heuristic score, vertex-count bound or numerical
language interpretation is used for their rejection. It is not a discovered
actual plaintext inconsistency: the proposed source passages were hypotheses.

## Inputs and budgets

Exactly the frozen eleven N349witnesses, same63fields and normalizers, same
field starts and complete body lengths. No new quotes, source edition or
start-selection search. Full sole corpus1036cells, headerIVraw0plus1027body
cells. Rawzero-based/header-inclusive/half-open; a reversed prefix of lengtht
ends at rawt. Normalized source offsets separately named. All data/source
information previously exposed; no blind prediction or plaintext recovery.

Each case was bounded by100000initial vertices,1millionqueue events and60seconds
soft build/fold checks, stopping at its first certificate. All completed within
scope. Result files retain exact graph hashes, union proofs, conflict endpoints,
source assignments and input/code/plan/key hashes.

Before target evaluation, all612pairs of degree3/4permutations passed known-
coordinate checks on three short messages; distinct heads were required only
where that premise held. An explicit same-word/different-output negative
rejected. All eight retained N349physical83-card keys passed the complete
common-root equations and every fold. These are supplied-key mechanics checks,
not unknown-key recovery.

Those valid83-card fixtures retain30333to31769folded graph vertices. Their known
coordinate maps still realize them on83positions. Thus graphvertexcount>83is
NOT a degree bound or rejection; no arbitrary finite quotient was searched.

Sixteen whole-corpus relabelings, including headers and candidateu, transport
each endpoint-label partition/certificate exactly. Their equation sets are
identical and deduplicated, not additional independent fits or null samples.
No statistical significance claim is made.

## Independent verification

The checker independently rebuilds the reversed-prefix tries and inverse
edges, regenerates source passages/normalizations from the pinned CSV, and
checks every stored union reason and final collision. It verifies complete
closures on positives, naive tiny-action folding, known physical coordinate
maps, all16relabel transports and hashes. Total267196union reasons checked
across fixed assignments and retained physical cases. PASS, with no model,
code, result, budget corrections or retries after evaluation.

Trie node IDs use the frozen prior witness's panel iteration order. The checker
recovers it from the pinned N349input and records explicit case panel orders in
check.json; JSONobject key sorting is not treated as a new graph order.
No foreign code, native SAT solver or old workspace dependency was executed.

Stored result.json.gz SHA-256:
9071d6e5a8ed75ea971dc69656dc2715801a6200dabf777672853ff4cc89f4c4

Exact uncompressed JSON SHA-256:
e4bf0f26cd7a38726bb4b2668249144395e897b168d8aeaf2c9cd7c15ddf6fce

Checker SHA-256:
d2046c7d9449fe10bcaf2e4c5c8e63c9a640ad1e23f482dbb898310d1d9ff6f4

Verify:

    uv run --no-project python -X utf8 -B experiments/book_iv_common_fold/check.py

The substantive result is that the saved prefix-compatible book quotations
cannot be used as plaintext for this common-deck IV-swap mechanism. Recovering
an actual source assignment, key and message remains open.

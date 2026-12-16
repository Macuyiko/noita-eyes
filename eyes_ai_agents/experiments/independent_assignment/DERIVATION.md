# N38 proposal and verification boundaries

This note explains the frozen algorithm. It does not change its objective,
block size, smoothing, search budget, gate or source offsets.

## Exact separation of the proposal weight

Let B be an independent set of vertices in the undirected training raw graph.
An affected directed edge has exactly one endpoint in B. Its other endpoint
therefore keeps its position throughout any simultaneous reassignment of B.
Each affected edge contributes to exactly one matrix row, namely its endpoint
in B. For a bijection v from B to its current occupied positions,

```text
product_b C[b,v(b)]
  = product_(affected x->y) (n_(q'(y)-q'(x)) + 1)^W_xy.
```

The histogram n on the right is FROZEN at the pre-proposal key. This identity
does not use or assume plaintext. Internal edges would invalidate separation:
both endpoints would move and two independently constructed rows would not
capture that joint dependence. Both implementations reject such a block.

Unaffected edges have a constant weight independent of the assignment. Thus
maximizing the matrix product maximizes the complete transition weight for
this block under the current fixed smoothed weights. The current assignment
is one allowed bijection, so the optimum weight cannot be smaller than its
weight. This is not a claim of optimizing the original entropy over the block.

## Assignment DP and exact ties

Sort B and its occupied positions. For a subset M of used position columns,
the producer keeps the largest partial product for the first |M| rows. Each
transition chooses one unused column for the next row. Equal products retain
the lexicographically smallest column tuple. Positive factors ensure that the
optimal partial product and its tie rule can be propagated without losing a
better completion. The complete assignment is the state with all columns used.

There are exactly 2^m reachable subset states and m*2^(m-1) transitions for
m>0. Each selected block is nonempty and has m<=8, giving the frozen bounds
256 states and 1,024 transitions. No approximation, logarithmic rounding or
floating assignment score is used.

The checker instead solves backward from the remaining columns, using memoized
suffix optima. It visits candidate columns in ascending order and retains the
first maximum. Complete permutation enumeration separately checks both DPs,
including tie behavior. The two implementations share no assignment/search code.

## Acceptance is a different calculation

After constructing q', recompute the actual histogram n(q') and compare

```text
P(q') = product_(d:n_d(q')>0) n_d(q')^n_d(q')
P(q)  = product_(d:n_d(q)>0)  n_d(q)^n_d(q).
```

Accept only P(q')>P(q). Logarithms are strictly increasing, so this is an exact
test of the original sum n_d log(n_d), including rejection of ties. Laplace 1
is absent from acceptance. No temperature or downhill step is introduced.

The smoothed conditional weight and the original objective are not identical.
The frozen protocol requires a full original-objective check and does not
assert that a conditional optimum always improves it. Nor is this an exhaustive
search of all independent sets, all entropy-optimal block assignments, all
coordinated moves or all keys. A failure is an optimizer capability failure
under the specified budget, never a cipher-family exclusion.

## Evaluation boundaries

Only the 688 prefix cells enter fitting. Suffix edges retain the actual previous
ciphertext at the split; the suffix is NOT reset into an independent message.
The selected restart is frozen by training product, with earliest-restart ties,
before suffix membership, truth agreement or oracle score comparisons.

The checker regenerates source passages and mechanical encryption independently
using a physical wheel. Every frozen restart is replayed from its original RNG
seed. It rebuilds every independent block and matrix, computes every exact
conditional optimum, checks its literal affected-edge product, recomputes the
full original histogram and acceptance decision, and matches the ordered stream
digest. This is verification of the same proposals, not additional selected
fits. Raw relabeling controls fix the reset label and preserve complete raw
streams up to bijection; they are mechanical invariance checks, not statistical
nulls or optimizer-trajectory invariance claims.

Neither successful synthetic recovery nor a correct independent replay would
identify the actual Noita construction, historical key, language or plaintext.
The full solution objective remains distinct from this capability test.

# N41 exact reduction and audit boundary

## Token positions, by induction

For m=82, number reserve slots 0..81; physical rank is slot+1. At reset token b
is attached to its initial raw card b, except that top card H owns no token.
Let q_b be b's initial reserve slot. Before time t, every reserve card carrying
token b occupies slot (q_b+t) mod m.

This is true at t=0. Selecting non-top card c swaps it with the old top. The
old top inherits exactly c's previous reserve slot, so attaching c's token to
the old top preserves the formula. The newly selected top has no reserve
token. All other reserve cards retain their slots. The fixed reserve rotation
adds1 to every slot, establishing the formula at t+1. This proves the reduction
for all cells, not just repeated symbols or guessed equal plaintext words.

Ciphertext plus H determine token transfers without knowing q. Every nonzero
selector is therefore `1+(q_b+t) mod82` for a known token/time pair. A top-equal
output needs selector0 and is outside the frozen nonzero-selector model.

**H is supplied in this experiment.** It is not deduced from the varying first
symbols, the conventional header name or any Noita observation. No conclusion
about recovering an unknown top is supported by this conditional calibration.

## Gauge and required anchor points

A common shift a of every q_b can be absorbed into the same shift of all
active selector residues h-1. The reserve-cycle update commutes with that
shift. Set the chosen anchor's q to0. At each anchor occurrence its decoded
residue is now exactly t mod82; hence every observed anchor residue MUST be in
the normalized active set. Locking those residues loses no key in this gauge.

The anchor is chosen using training token counts only, not truth or suffixes.
Unused active residues may remain unidentified. A frozen mask does not assign
letters to such residues or provide an unseen-character translation.

## Whole-deck assignment and mask step

With active mask U fixed, an occurrence contributes cost1 exactly when its
decoded residue falls outside U. Summing these costs for token b at candidate
slot p gives C[b,p]. Each token must occupy one slot and all slots must be
occupied once. The full conditional optimization is thus exactly a linear
assignment, with anchor row/slot0 fixed and an81x81free matrix.

For a fixed bijective q, decoded residue counts are known. A mask of size26
containing the locked anchor set minimizes errors by retaining the other
residues with largest counts. Lower residues settle equal-count ties. Each
step solves its conditional problem exactly; alternating them is NOT a proof
of global recovery, uniqueness or discovery of the historical cipher.

The objective is an integer count of outside-mask occurrences. It is not
N38's entropy, not a changed interpretation of N38's evaluated outcome, and
not a claim that global assignments and local swaps have comparable effort.

## Independent integer assignment certificate

For a proposed bijection p(i), build a graph whose vertices are columns. Row i
gives edges from its assigned column k=p(i) to every column j of weight
`C[i,j]-C[i,k]`. Reassigning columns along a directed cycle changes the cost
by that cycle's weight. Every alternative assignment decomposes into cycles,
so the matching is optimal exactly when there is no negative cycle.

The checker uses Bellman-Ford with an implicit zero-cost source to every
vertex. At convergence its integer column potentials v satisfy

```text
v[j]-v[p(i)] <= C[i,j]-C[i,p(i)].
u[i] = C[i,p(i)]-v[p(i)].
u[i]+v[j] <= C[i,j].
sum(u)+sum(v) = sum_i C[i,p(i)].
```

The inequalities and equality form an exact primal/dual optimality certificate.
All quantities are small integers, so there is no floating tolerance or
backend-optimality assertion to trust. A deliberately suboptimal2x2matching
is rejected in preflight. Backend tie choices need not be recreated: the
checker certifies the actual stored choice as optimal and replays its exact
subsequent mask/histogram/error/selection/digest stream.

## What successful replay would mean

The checker independently regenerates input using card-position tables,
maintains inverse token ownership, constructs costs from literal occurrence
lists rather than the producer's count-matrix multiplication, and verifies
every conditional optimum and update. This audits the same frozen streams,
not extra fits selected by their answers.

Even exact recovery of all reserve positions would remain conditional on the
supplied initial top, chosen reserve-cycle architecture and synthetic plants.
It would not establish Noita's model, top card, letter map, language, historical
key, plaintext meaning or independent solution predictions.

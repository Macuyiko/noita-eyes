# N52 equality certificate and its exact scope

Let C be the observed raw-label set, and let an unknown shared dictionary give
each c in C a length-k plaintext block V(c), k>=2, over an unrestricted alphabet.
An observed transition x,y requires

```text
V(x)[j+1] = V(y)[j]        for every j=0,...,k-2.
```

There is no equation across two panels. Repeated raw labels share a dictionary
entry because this model is stationary; no plaintext-equality alignment is
assumed. Different raw labels may initially share an entry (homophony).

## Bigram graph

For k2 put vertices L(c),R(c) for every observed c and an undirected edge
R(x)--L(y) for each observed adjacent pair. Any valid dictionary must be
constant on each connected component. Conversely, assigning a different
abstract plaintext character to each component satisfies all overlap equations:
equality closure is exact for an unrestricted alphabet, not merely necessary.

If the graph has one component, all L(c) and R(c) have one value a. Every code
entry is then (a,a). An injective dictionary on two or more observed labels is
impossible, but a homophonic constant dictionary is still compatible. More than
one component is not a proof of compatibility for an additionally bounded
alphabet or other constraints that were not part of this equality model.

## Lift to every k>=2

For any adjacent slot indices j,j+1, take the vertices (c,j),(c,j+1) and edges
(x,j+1)--(y,j). This is a copy of the k2 graph, using exactly the same raw
transitions. If that graph is connected, every variable in these two layers
must have a common value. Consecutive copies share an entire layer, so their
common values must agree. Induction over j proves that all slots of all code
entries are the same a, for every finite k>=2. All reconstructed panel strings
are constant and equal across panels because the dictionary is shared.

This argument uses the complete observed label set at training. Here every raw
label0..82 is present; otherwise an unseen label's dictionary entry would remain
unconstrained until used. It does not enumerate, choose, or fit k.

## Source-grounded certificate

`results/overlap_blocks.json` -> `target.model.forest` contains165edges spanning
166vertices. Each edge names a panel, zero-based header-inclusive interval
[t:t+2), its actual raw pair, and slot0. No suffix cell enters these edges.
The independent checker rebuilds reachability from the raw prefix, verifies
the first-merge forest in source order, and checks every remaining transition
against the resulting partition. Each certified equality is therefore traceable
to one of679actual training adjacency constraints, not an invented plaintext.

The other348within-panel edges (including nine training/suffix boundary edges)
are evaluated against the frozen partition. Because it already has one class,
their equality is entailed. They are NOT independent predictions supporting the
historical mechanism. Controls also collapse; there is no positive signal.

## Not covered

- Nonoverlapping block substitutions, fractionation/transposition, variable
  widths, or a stride different from one plaintext symbol.
- A dictionary keyed by position, panel, previous state or multiple ciphertext
  labels; raw-label reassignment through a separate dynamic transform.
- Nulls, insertions/deletions, special first-symbol handling, or different
  alphabets/dictionaries by panel.
- Whether Noita has meaningful text at all, its language, or who constructed it.

None of those alternatives is introduced here to rescue a failed evaluation.
The exact conclusion is constant-only for this stationary overlapping-block
model; not an unconditional cipher-family or language exclusion.

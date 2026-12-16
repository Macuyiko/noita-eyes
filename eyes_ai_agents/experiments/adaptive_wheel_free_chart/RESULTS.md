# Unrestricted symbol charts make the adaptive wheel underdetermined

Use the N1076 model with a common initial state and a contiguous
input window of K slots. The symbol chart is an arbitrary bijection
on 0..82, and each wheel step can be any integer in [K,83-K] modulo
83. These steps universally prevent adjacent repeats. Load the
same 1,036 symbols and test both ordinary and external raw 0.
All coordinates are zero-based, header-inclusive and half-open.
The entire corpus has previously been examined.

An exact lower bound on K follows from the largest fork in the
ciphertext prefix tree. From a common deterministic reset,
identical ciphertext prefixes yield identical inputs and states.
The distinct next ciphertext symbols at that state must therefore
be mapped to distinct input slots. The ordinary framing has nine
root edges. The external framing has a largest internal fork of
three edges. No speculated equal passages or language assumptions
are needed for the bound.

Both bounds are attainable. At K=9 the ordinary framing has a
shared-chart replay of all 1,036 symbols. At K=3 the external
framing has one for all 1,027 body symbols. To find the charts, first
cluster the labels occurring together at a fork, then permute the
clusters and other labels. The budget was 128 charts per framing
and, for the ordinary framing, up to eight local refinements of
1,200 proposed swaps each while preserving the root cluster.
The external framing fit on the first final random trial. The
ordinary first batch had no fit and was resolved by the bounded
refinement. The charts were fitted with access to every target
cell. There was no reserve.

## Reversibility and exact number of compatible input strings

For each input value the replay specifies a partial injective
map on plaintext-prefix states. Complete each map to a permutation.
The step is a function of the old hidden state and the known input.
To reverse a transition, invert the hidden-state permutation and
subtract that step. Inputs are read uniquely from the chart
coordinate and current wheel anchor. Thus the model fits even if a
reversible hidden update is required. This construction uses 1,037
hidden states in the ordinary framing and 919 in the external one.

For each fixed fitted chart, count all complete selector assignments
by a second prefix-tree DP. At each node the possible next wheel
anchors are summed and counts for their different children are
multiplied. A leaf counts once per legal anchor because its final
step cannot affect the observed plaintext. Each selector assignment
determines the anchor at each encrypted cell, so this counts each
joint set of nine input strings once, even if several controllers
could realize it. Sixty-four small brute-force controls verify the
counting rule. Each counted assignment admits the same reversible
completion procedure.

| Framing | Exact minimum K | Different input strings for one fixed fitted chart |
|---|---:|---:|
| Ordinary raw 0 | 9 | approximately 2.402 × 10^784 |
| External raw 0 | 3 | approximately 1.246 × 10^399 |

Both counts vastly exceed K!, even allowing identical plaintext
patterns up to one alphabet renaming. The exact counts, chart
permutations, paths, source hashes and key hashes are stored in
the receipts. These results delimit the information in N1076:
the observed ciphertext excludes the tested numerical charts,
while a free chart and flexible hidden controller fit at the
smallest structural widths. They do not identify a historical
chart, plaintext or key.

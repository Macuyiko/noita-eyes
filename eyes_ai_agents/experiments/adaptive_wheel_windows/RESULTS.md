# Adaptive wheel with a contiguous universally no-double window

Let x be the wheel anchor in Z/83Z and p the selected input slot with
0 <= p < K. The cipher emits a symbol c whose chart coordinate is
x+p. It then moves the anchor forward by any step in [K,83-K].
Every such step makes the old and new K-slot windows disjoint, so it
prevents a consecutive identical output for every pair of inputs.
We test K=1..41 and give the step selector arbitrary hidden state
and dependence on its input and history. All panels must share one
initial state. The chart is shared and injective.

The observable consequences are tested exactly by a ciphertext
prefix tree. A known x fixes the input from the chart and current
output; identical ciphertext prefixes thus imply identical inputs
and states under a common deterministic reset. To support a node
with given x, its label must be in the window and at least one
allowed next anchor must be supported by every immediate child.
The induction proceeds backward. Any discarded candidate therefore
fails even if the hidden step rule may be chosen freely. If a
candidate survives, the DP yields an adaptive replay via a policy
that stores the prefix, which by itself would supply no compact key.

## Exact scope and outcome

An affine chart of the documented numeric labels has chart coordinate
a*c+b. Enumerate the 82 nonzero a and all 41 widths. Intercept b is
absorbed by the unknown common anchor, all 83 values of which are
tested simultaneously. Both header conventions give zero feasible
settings. Even the first **two** raw symbols of each panel exclude
the ordinary framing. The first **nine** body symbols of each panel
exclude the external-header framing, with 10 settings still
compatible through eight cells.

To relax the documented numbering, globally relabel the five
directions, reorder the three digits, and rank the 83 resulting
tuples. This gives 720 distinct charts. Compose every chart with
every affine map as above. Every setting is excluded in both framings.
In the ordinary framing no setting survives the first 12 cells.
In the external framing 104 reordered charts contribute a total
of 1,140 settings surviving the first 12 body cells. All fail on
the full body.

The target is the full 1,036-cell corpus, with raw 0 explicitly
external in the 1,027-cell framing. The 12-cell gate is a sound
prefix exclusion, never a substitute corpus. All coordinates are
zero-based, header-inclusive and half-open. All cells were already
exposed. This is an exact feasibility test, with no plaintext
alignments, language fit, statistical inference, or held-out
prediction. Positions and the switching rule alone do not identify
a key or plaintext.

## Controls and audit

Six generated corpora preserve the exact shared-prefix topology.
Each uses a deterministic hidden state and a width of 27, 37 or 41.
The known scale and starting anchor retained support in all six, and
the reconstructed paths all replay. A thousand direct unions check
the cyclic bitset expansion. The independent ordinary-set
implementation rederives the shortest numeric-chart exclusions,
replays all controls, and rechecks every reordered chart with any
12-cell settings surviving, plus a systematic sample of the other
charts. The symbol chart, corpus and code bindings are pinned in
the receipts.

Arbitrary symbol charts, noncontiguous input slots, panel-specific
resets, and steps that can permit doubles for some inputs remain open.

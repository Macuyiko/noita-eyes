# First use limits a shared-reset reservoir to 14 heads

An initially active card stays in its starting slot until it
is emitted. Every update touches only the emitting head and
a hidden slot. If a first-emission eye v starts active, its
read uses head v. A different eye cannot use that same head
in any panel before v has appeared there. Thus an assumed
same-head group can force v initially hidden even when
its other members are repeated emissions.

This forces 69 specific cards hidden under each of full139,
P4 and P4_data, leaving at most 14 read heads. This supersedes
the weaker pairwise first-appearance bound of 42 for this
architecture. It applies even if the hidden destination is
selected with arbitrary lookahead. The late Caboose groups
alone force 27 cards hidden, leaving at most 56 heads.
The full lists and raw group witnesses are in hidden.json.
Independent first-index replay verifies every forced label.

The exact 37-active-head chronology relaxation timed out
at 30 seconds on both policies. Fixing the earlier
minimum-replacement reset gives contradictions for both:
E2 raw 35 forces head 40 in a group containing W1 raw 30,
which cannot yet use head 40. In the Caboose case W1 raw 41
forces head 44 but E2 raw 46 cannot yet use it. A direct
domain-propagation audit verifies both fixed-set contradictions,
including the Caboose case where the solver timed out.
The 69-card bound is independent of those timeouts and
rules out exactly 37 active heads under the legacy policies.
A key with 14 or fewer heads remains unresolved.

The positive fixture's first relaxed model ran out of a
hidden filler when a head retired. The control was corrected
to check the relaxed solver and a known physical schedule
separately. All 1036 cells were exposed, raw 0 external.
Raw coordinates above are zero-based and header-inclusive,
with body indices in solver traces. No key, language or
prediction was evaluated. Inputs and programs are hashed
in the result files.

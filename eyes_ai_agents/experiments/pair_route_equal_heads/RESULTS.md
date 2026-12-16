# Two-eye routing with assumed equal heads

Both exact 37-head searches reached their 45-second limits.
Neither full139 nor the 24-column late Caboose alignment
yielded a key or exclusion. The read-head recurrence uses
the head that first released a card from its hidden destination.
It is equivalent to physical replay on the planted control.
An independent toy encoder and impossible equal-reset-head
negative passed.

A separate bound does distinguish mechanisms. In a shared
reset, a card that starts active is read from its initial
slot on its first emission. Two distinct first-emission eyes
at a common head therefore cannot both start active. Each
policy gives a graph on the 83 card labels whose edges demand
that one endpoint start hidden. The common opening eye 66
must start active.

| Assumed read equalities | Minimum initially hidden | Minimum replacements in the fitted 46-slot set |
| --- | --- | --- |
| full139, P4 or P4_data | 42 | 8 |
| Late Caboose alone | 17 | 1 |

These are exact optima for the initial-slot constraints, with
no claim of a route table realizing them. The independent
branch-and-memoized vertex-cover audit verifies each optimum.
For replacements, apply the lower bound to the graph induced
by the initially active labels of the fitted key. A compatible
46-slot set attains that lower bound. An earlier independent
cardinality check timed out, so the final audit uses the
combinatorial recursion.

Combined with N478, the legacy policies exclude a destination
rule based on one whole eye in this architecture, regardless
of the proposed alphabet cap. Those rules have at most 21
hidden slots, below the required 42. The Caboose-only bound
excludes the at-most-two-slot two-field lookups of N477.
The full two-eye lookup still leaves a gap between necessary
slot assignments and a replay key with the required heads.

All 1036 cells exposed, raw 0 external. Group coordinates
in the solver are body indices. No prediction split or
historical plaintext claim. Inputs and programs are hashed
in result.json and origins.json.

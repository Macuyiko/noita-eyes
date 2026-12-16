# At least four visible fields are needed under the legacy equalities

All 35 projections onto three of the seven visible fields
allow at most 37 hidden destinations in the shared-reset
swap reservoir. This is below the 42 initially hidden cards
required by full139 and both repairs in N481. An arbitrary
lookup on fewer fields is covered as a lookup that ignores
the additional fields. Thus these equalities exclude all
lookups using at most three visible fields in this mechanism.
The strongest surviving upper bound of 37 is for the
previous eye's middle and last digits and the current eye's
last digit. It is an upper bound and no key attains it here.

Every three-field projection that includes body parity has
upper bound at most 11. This is already below the 17 slots
required by the late Caboose alignment alone. Other
three-field projections are not all excluded by that weaker
alignment policy.

The proof uses two necessary conditions on every route class.
Its earlier repeated-eye destinations must be revisited
before the next occurrence, and at least one card must be
able to start in its hidden slot. Repeated-eye disjunctions
force some projected keys to share a route. After contraction,
exact enumeration of class sizes one through three supplies
a minimum class size for every contracted key, using four
where none of those sizes can work. The sum of reciprocal
minimum sizes bounds the count of disjoint classes. It does
not assume that independently feasible initial cards can be
chosen distinctly across all routes.

The checker rebuilt the raw return and initial-release
clauses, replayed the forced merges, and independently
verified all class counts and bounds. All 1036 cells were
exposed, raw 0 external, first-read previous-eye sentinel.
No key, prediction split or established plaintext equalities.
The analysis is conditional on one swap to a visible-context
hidden slot and a shared reset. Hashes are in result.json.

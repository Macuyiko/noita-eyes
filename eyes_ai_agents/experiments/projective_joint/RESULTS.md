# A shared projective relabeling exists for both Caboose gaps

Each alignment admits three fractional-linear permutations on the
84-point projective line over F83, using one shared injection of the
55 labels appearing in its maps. The other 28 corpus labels can
be assigned to unused coordinates. The independent audit replayed
each witness on 72 raw cell pairs covering 57 distinct map entries.
The planted recovery also passed.

With the anchor triple normalized, the finite search enumerated
the first and second projective permutations and derived the third
from the three internal edges forced by their anchor component.
It then propagated all remaining edges, enforcing injectivity
across components. It found the first witnesses after 56 and 1 of
82 possible first permutations for gaps 11 and 12, in about 12 and
4 seconds including compilation and action table construction.
Those search counts depend on enumeration order.

The two witnesses disagree on all 34 unforced entries where both
produce a named target among the 55 constrained labels. In a
follow-up we reversed first-generator order and forbade the
original first generator for each gap, leaving all data constraints
intact. Both gaps again yielded independently verified witnesses.
Within gap 11 the two witnesses disagree on 25 of 27 common
unforced entries, and within gap 12 they disagree on 30 of 31.
These are model predictions compared against each other, without
a verified target or an untouched holdout. Counts describe these
specific witness pairs.

The projective test therefore cannot select a Caboose gap or
identify the missing map entries from these constraints. The
E4/E5 overlap obstruction from N491 still applies if the two
overlap maps must live in a common projective action.

Full 1036-cell corpus loaded. All positions are zero-based and
header-inclusive. Input and solver hashes are stored with the
witnesses. Reproduce the raw-cell replay and prediction comparison
with python -B experiments/projective_joint/audit.py.

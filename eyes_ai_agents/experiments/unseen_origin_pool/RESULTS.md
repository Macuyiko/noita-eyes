# The Caboose needs at least three exceptional swap edges

Under the N469 architecture, ordinary transpositions move unseen
cards only from a partner to its fixed head. Let S contain all
endpoints of exceptional transpositions and the ordinary partner
of every endpoint that is an ordinary head. With k exceptional
edges, S contains at most 4k slots.

For any ordinary head with at least three first-emission labels,
either the head or its partner is an exceptional endpoint.
Otherwise only its own reset slot and its partner can supply
unseen cards. In the former case all reachable origins other
than its own slot belong to S. Following an exceptional edge
backwards remains in S, and following an ordinary edge backwards
from an exceptional endpoint reaches its partner, also in S.
With a shared reset, all but one of the observed first-emission
labels for such a head must start in S.

Caboose offsets 0, 1 and 3 have five, four and three first-emission
labels respectively. The sets are disjoint. If each column reads
one ordinary head across its six copies, the sets require at
least 4+3+2 = 9 starting slots in S, hence at least three
exceptional transposition edges. This uses neither the legacy
equality list nor an identified phase gate.

Under full139 and both repairs, retaining all the other groups
as ordinary for each frozen minimum cover requires 29 or 30
slots in S. Each demand says that at most one of its labels can
be absent, so the minimum is an exact vertex cover on the
label-pair graph. This gives a lower bound of eight exceptional
edges in each branch. The result counts distinct slot pairs
available to the exceptional moves. It supplies neither a
shuffle with eight edges nor a statement about models allowing
additional equality groups to become exceptional.

The independent checker recomputed the first labels and used
separate Boolean cardinality models to verify all twelve
minimum-pool decisions. The result requires automatic no-double
and a common starting deck. All 1036 cells were exposed, raw 0
external, and no key or prediction was tested. Input and program
hashes are in result.json.

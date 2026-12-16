# Untested next inference change

N185's14995/14994 retained failed states are mostly capacity leaves, which
consume states after MRV has selected a variable using union-only domains.
The predicate is not used in MRV domain sizes. A distinct inference change is
to remove capacity-impossible values BEFORE choosing the next variable, then
use capacity-filtered domain sizes. This changes branching information, not
just the state cap. Any such test needs a new protocol and fresh sources;
preserve both N184 and N185 failed gates.

A cheaper exact two-bin predicate may make such domain filtering feasible.
Sort remaining richnesses descending as r[0..N). Let available even/odd slots
be e'/o'. The forced-bin conditions count(r>B)<=e' and count(r>A)<=o' are
equivalent to B>=r[e'] and A>=r[o'], taking missing elements as0. Let
amin=max(currentEvenSupport,r[o']), bmin=max(currentOddSupport,r[e']),
and M=max(r,default0). At least one capacity must be>=M. Thus the minimal
total capacity is min(max(amin,M)+bmin, amin+max(bmin,M)), provided each
capacity is<=half. In this model all richnesses/support counts<=half, so that
last bound follows automatically. This is an algebraic candidate, UNTESTED.

For each MRV variable removal, precompute its remaining sorted-richness order
statistics. For candidate rank p, assigned parity changes one slot count;
support parity counts follow the candidate union. This can make the two-bin
decision O(1) after preprocessing rather than enumerating A/B per value.
It still only checks a necessary relaxation; a valid predicate does not prove
that the search will recover fresh stride2 keys. Exhaustive capacity comparison,
tiny geometric proof checks, same resource caps and new source decision gate
must precede any target search.

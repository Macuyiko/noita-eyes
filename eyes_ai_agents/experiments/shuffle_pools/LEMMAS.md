# Scope and soundness of the pool-count bound

For a pool P of size L, consecutive full bag rounds are permutations of P. A
panel may begin/end within rounds. Its projection therefore has an initial
partial block, full L-symbol blocks, then a final partial block; each has distinct
members. Conversely, such a decomposition extends to full permutations by adding
the missing members outside the observed initial/final partial blocks. Thus the
phase predicate characterizes mechanical per-pool feasibility, without letters.

Deleting every member outside A, for any nonempty subset A of P, turns every
complete P-round into one complete A-round. Partial blocks remain distinct-member
blocks; one that contains all A can be treated as a complete round. Therefore
valid pools are hereditary, and rejecting a subset rejects all supersets.

For a pair, write +1 for one member and -1 for the other. At full-round boundaries
the running difference returns to zero; within a round it is -1,0or1. Starting
inside a round translates these values but does not change their range, at most2.
Conversely, a binary walk of range<=2 either has every even prefix at one level,
or every odd prefix at one level. Choosing the corresponding block parity makes
every full two-symbol block contain both members. This equivalence is additionally
checked exhaustively on all8191binary words of lengths0through12.

Once all valid pools on the observed universe U have been enumerated, M_v is the
largest valid pool containing v. In any valid pool P, M_v>=|P| for every v in P,
so sum_{v in P}(1/M_v)<=1. A partition into K valid pools therefore satisfies
sum_{v in U}(1/M_v)<=K. A full83symbol key induces valid projected pools on U
by heredity, with no more pools than the full key. The same bound consequently
applies to a prefix universe without assigning unobserved labels or plaintext.

All sums use exact rational arithmetic. Incomplete enumeration gives lower
estimates of M_v and cannot establish this bound: no certificate is emitted then.
Even a weak completed bound is a necessary constraint only, not a partition key,
letter map, plaintext identification, language exclusion or solver optimum.

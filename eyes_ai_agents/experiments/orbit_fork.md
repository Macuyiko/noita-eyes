# N2157. When two shuffles must agree on one group and differ on another

Raw zero based. Common root. One card per position. Input reads at a fixed
head then applies its assigned position permutation. Assume every odd word
in the rows is self-inverse, as for independent rings each reflected on
every move. This is stronger than asking that each row be an involution.
Assume the 60 repeat-supported ties. All data exposed. No guard needed
for the deductions.

## A filter on the rows before fitting any deck

Compare E2 starting at 45 with W1 starting at 70. Number the three gaps
3,6,9 and call their moves u,v,w respectively. A prime means W1. All
other columns in [0,12) have equal heads. From the 60 ties, the following
three sets of ciphertext cards must each lie in one orbit of the rows.
Equal heads require the two cards to be capable of reaching the same
position from their common root. Follow those links transitively.

    A  6 41 47 68
    B  13 19 23 44 46 49 72
    C  5 10 17 48 57 62 64

Use the orbit lemma from N2156. If two rows agree on one slot, they
agree on its entire orbit. The even quotient fixes that slot. Every
conjugate of the quotient is itself or its inverse, so it fixes the
whole orbit. In particular two synchronized copies of a card return
through just one differing update only if the two rows agree on that
card's orbit. This holds even when the actual labels differ between
copies because the tied endpoints specify the same start and end slots.

* u and u' agree on C by the repeated reading at offsets 2 and 5.
* u and u' differ on B. Otherwise N2156 applies within B, where offsets
  1 and 4 would require the same involution to send 13 to 46 and 49
  to 13. Thus B and C cannot be the same orbit.
* v and v' agree on B by offsets 4 and 8. Therefore w and w' differ
  on B by offsets 1 and 10. Otherwise the mismatch at u cannot close.
* A cannot lie in B's orbit. Its return from 0 to 7 would cross u
  with no compensating difference at v. If u and u' differ on A,
  v and v' must also differ on A.

Consequently, either one pair of distinct rows agrees on at least 11
positions (A and C), or there are two different row pairs agreeing
on at least seven positions each (C for u, B for v). In the second
case A, B and C lie in three different orbits. This is a necessary
alternative, not a sharpness claim for the numbers. With exactly two
orbits A must share C's orbit, and v=v' as permutations. These facts
also hold across all four copies for agreement of u on C and v on B.

## Explicit escape with two rings

Split the slots into disjoint circles of sizes 41 and 42. Each of three
rows acts on local coordinate x by replacing it with a minus x modulo
the circle size. The pairs of a values are (0,0), (1,0), (25,1).
All odd words are reflections on both rings. Rows 0 and 1 agree
everywhere on the second ring and nowhere on the first. The fitted
gaps at the four starts E2 45,80 and W1 40,70 are 021,021,120,120.
The middle update stays fixed while the outer updates trade places.

The seeded construction orbit_fork.py fits the four 12-cell passages
from raw 25 on its first trial. The two CP-SAT extensions use that
class schedule only within those passages and fit new common decks
from raw 1. Both use eight workers and a 90-second cap. The 92-cell
fit took 179312 branches and the 180-cell fit 529237. Independent
physical replay in orbit_replay.py uses a legal representative of each
class at every unscored cell. Such outputs are unconstrained.

The strongest fit uses exactly 37 heads, universal no doubles and all
60 ties. It scores all 80 tie endpoints, the 12 missing gap cells, and
E2/W1[1,25) and E4/W4[1,21). With the entire deck frozen and every
symbol required, the first failures are E1/W1/E2 at 25, W2 at 7,
E3 at 11, W3 at 7, E4/W4 at 22 and E5 at 21. This is a sparse
witness and no full decryption. It leaves other layouts open.

Run python -B experiments/orbit_replay.py on the saved keys. Construction
scripts orbit_joint.py and orbit_open.py need ortools. Parallel runs
may find different keys. Companion JSON files record hashes.

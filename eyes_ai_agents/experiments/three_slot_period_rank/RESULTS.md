# Between 20 and 30 distinct inputs in the E2 period under H1

Assume the three-slot tree and identical input words at E2 raw[41:71)
and [76:106). Then raw[41:106) consists of one 35-input period followed
by its first 30 inputs. All 65 cells and all five intervening inputs
are included. This is conditional on the exposed H1 alignment.

**At least 20.** Group positions modulo 35 whenever they emit the same
ciphertext label, taking the transitive closure. Each group belongs to
one connected component of the slots touched by the used input cycles.
Each position has one selector and one component, and a card cannot
travel between components. The 21 groups carry respectively 1 label
(3 groups), 2 (13 groups), 3 (3 groups), and 4 (2 groups). Their
label sets are disjoint. A component of k connected three-slot moves
has at most 2k+1 slots, since each additional connected triple adds
at most two. Therefore a component observing L labels needs at least
floor(L/2) inputs. Merging groups can only increase or preserve the
sum of these floors. This gives 13+3+4=20. components.py also checks
2,000 physical planted traces.

**At most 30.** Each consecutive ciphertext return requires an
endpoint input to recur strictly inside, by N995. Fold each permissible
equality edge modulo 35. Remove tautologies and duplicates. Ten
obligations remain. In any fixed ordering of the 35 indices, an
equality marks the later index as a repeat. Each obligation must hit
at least one repeated index. For the order recorded in result.json
the exact minimum hitting set contains five indices. The recursion
branches on all members of an uncovered set. A fixed budget of 256
orders selects a certificate; validity holds separately for every
order. Checked against brute force on 400 planted traces. rank.json
contains a directly checked 30-class assignment meeting all ten
obligations, so these endpoint clauses alone cannot reduce the bound.
It supplies no physical replay of the target.

No independent prediction. Both endpoints are necessary bounds, and
attainability by a physical chart is unknown. These are counts in 35
positions, independent of unused alphabet symbols. Coordinates are
zero-based, header-inclusive, half-open. Full 1,036-cell corpus loaded
and previously exposed. result.json pins the corpus and bound code.

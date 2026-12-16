# Lag-two returns with class-dependent plaintext

The deck has one read head for each of the (K) letters and (R=83-K)
unread slots. After reading a letter from class (i), a permutation (T_i)
moves its card. Every (T_i) sends all heads in class (i) to unread
slots. This guarantees zero adjacent doubles for every input. Both the
guard and the source model are hypotheses.

The first class has distribution (pi). Successive classes follow
transition matrix (P). Given the classes, letters are independent draws
from their respective within-class distributions (w_i). A lag-two return
means the first emitted card is at the third letter's read head. The starting
deck cancels. All corpus comparisons use the nine already inspected panel
bodies at zero-based, header-inclusive coordinates.

## Sharp minimum

Sort each (w_i) in descending order and pad it with zeros to length (R).
Define (m_j=sum_i pi_i P_{ij} w_i). Let (s_j) be the number of heads
in class (j). List all individual next-letter probabilities (P_{jk}w_{k,z})
in ascending order to obtain (v_j).

For each middle class (j), take the last (s_j) entries of (m_j), in
their existing descending order, and dot them with the first (s_j)
entries of (v_j). The sum of those dot products over (j) is the
smallest attainable return probability.

To see this, consider the reserve-slot masses after the first move, weighted
by the chance that the next class is (j). Aligning the heaviest letter
of each class at the same reserve position, the second heaviest at another,
and so on maximizes every sum of the largest (l) masses simultaneously.
For any landing layout, (T_j) must send at least (s_j) reserve slots
back to distinct heads. The minimum weighted cost over these choices is
a symmetric concave function of the masses (a minimum of linear functions).
Thus aligning the masses, which majorizes every other placement, minimizes
that cost. The cheapest return sends the least-loaded reserve slots to the
least likely targets, in opposite weight order. These choices for the
incoming and outgoing reserve slots prescribe disjoint source sets for
each permutation and disjoint destination sets. Completing the remaining
heads to heads and reserve to reserve attains the bound. The code constructs
these permutations and independently evaluates their return probabilities.

## What the five sites can tell us

For three 20-letter classes with uniform letters within each class, (R=23).
Every ordered pair of classes has at least 17 first-letter heads that can
return after the middle move. If the class persists with probability (r)
and otherwise changes to either other class with probability
(s=(1-r)/2), the sharp minimum is (17s/400) for (rge1/3).

Write (p) for the actual lag-two return probability and (p_{m same})
for the joint probability of a return and an unchanged middle-to-last class.
Discount the contribution of every such same-class return by (s/r).
This prices *every* possible target head at the cheaper switch probability
and still leaves at least (17s/400) total mass. Hence
(p-(1-s/r)p_{m same}ge17s/400).
When (r=0.8) and a key has mean (p=5/1009), at least 83.73% of its
return probability comes from class changes. This is a population
conditional, not an assignment of classes to the five observed sites.

The class persistence values are sensitivity cases. The construction fixes
unused permutation entries by sorted order and uses the resulting keys
directly for the lag-three and lag-four comparison. Those counts were
previously known. No independence of overlapping windows, language
identification, or significance level is assumed.

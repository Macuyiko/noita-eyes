# Exact initial-order macro-move identity

This concerns the stated move-front rank model only, not Noita's mechanism.

Fix a panel. At the first occurrence of card c, let S be the set of cards seen
earlier. Those cards occupy the front block in recency order. Every other card
retains its relative order from Q. Therefore

```text
rank_Q(c) = |S| + sum_{x != c, x not in S} 1[Q places x before c].
```

This expression is a sum of pair-order indicators. Replacing Q with Q' changes
it by the sum of changes in those indicators, with no interaction term.

Consider one pair A,B whose order reverses from A<B to B<A:

- If A occurs first in the panel (including B absent), B is still unseen at
  A's first occurrence: A's rank increases by one. If B later occurs, A is
  already seen, so their original pair order has no effect on B's first rank.
- If B occurs first (including A absent), its first rank decreases by one;
  A's later first rank is unaffected by that pair order.
- If neither occurs, there is no emitted rank to change.

Summing this contribution over exactly the reversed pairs gives the exact
first-occurrence rank delta for ANY change of Q, not merely adjacent swaps.
On a repeat, the card is already in the recency block, and its rank is the
number of distinct other cards seen since its last occurrence, independent
of Q. Thus no repeat rank changes.

For an i<j transposition the reversed pairs are:

```text
(Q[i],Q[j]); (Q[i],Q[k]); (Q[k],Q[j]) for every i<k<j.
```

For insertion i<j, they are (Q[i],Q[k]) for i<k<=j. For insertion i>j, they
are (Q[k],Q[i]) for j<=k<i. All are written in their OLD left-to-right order.

The implementation accumulates contributions once per reversed pair, combines
them at each affected first-occurrence cell, then scores the resulting final
plaintext changes. It does not sum language scores along an adjacent-swap path;
intermediate low-scoring keys are not evaluated or accepted as extra proposals.
This is why it is a different optimization neighborhood with the same cipher
semantics and same final-state objective.

Actual-card replay tests check the full resulting code stream, score, accepted/
rejected membership caches and copied best states. This identity does not
guarantee that the optimizer will recover even a planted key, let alone Noita.

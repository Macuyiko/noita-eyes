# Candidate inference change: explicit complete read/write position channels

Untested. The current circuit has only H_i => parent_slot[i]=c. Root permutation
and swap invariance imply that c appears nowhere else, but SAT must recover
that invariant through root AllDifferent and a long mux network.

Keep the exact circuit and all identities; add logically implied clauses:

1. In the parent, slot_i=c => H_i for every permitted head, and forbid c
   at every slot outside the read window. Existing H_i=>slot_i=c stays.
2. In the child, emitted c is exactly at (i+D+S) mod p when H_i is true.
   Add both implications linking that child slot's code equality to H_i,
   and forbid c outside the translated head window.

Each deck is a permutation, so these do not restrict physical keys or
assert any plaintext equality. They expose the selected card's direct +D+S
motion and inverse readout locally instead of through41 conditional swaps.
This is a different encoding, not permission to extend the failed timer.

No new variables are needed. Per edge add p parent reverse/outside clauses,
K*w child forward clauses and p child reverse/outside clauses:128 clauses
for p29/K14/w5,453 for p83/K41/w7. Exact positions/parent-vs-child conventions
must be verified; both outputs of every swap still use the pre-swap pair.

Before testing, inspect ledger for prior explicit output-card channel work,
freeze a new plan, rerun complete tiny root/known-value validations and the
same29-card/87-reserve gates with identical solver/budgets. Preserve N855's
failure. No83-card or actual fitting until a separately frozen gate is met.

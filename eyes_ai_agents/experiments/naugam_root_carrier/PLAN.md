# N882: prove and calibrate a root-to-fresh-head channel

Frozen before execution, 2026-11-17. Original Naugam emit deck[h], swap
h,h+D, rotate rightS; arbitrary common initial permutation. Work in
stationary coordinates x=h-tS. Restrict gcd(D,p)=1 and individually unique
prior ciphertext, with at least one unseen label. No alphabet restriction,
plaintext equality, universal no-double assumption, or claimed game key.

For root slot q, let seen[q] iff its root label was previously emitted.
Define carrier[q]=root[q] if unseen, else carrier[q+D]. The proposal is
that at each fresh target c, carrier[h-tS]=c is necessary. This links
heads directly to initial card labels across all intervening swaps.
It is not an exact-location rule or a full cipher decoder.

Falsifier: any literal physical trace with a unique emitted prefix and
fresh target violating this rule. Exhaust identity-labelled roots (card
renaming covers arbitrary labelled roots) at n3..7, all unit D, all S,
all distinct-output prefixes up to n-1, and every possible fresh next
output/head. Native search is not needed. 180s producer outer timeout,
180s independent checker. Prove uniqueness of cyclic carrier equations
by anchors and independently exhaust carrier assignments for n3/n4.

Independent checker follows literal forward first-exit paths rather than
the producer's anchor-fill recurrence. Check all recorded finite cases,
source keys and complete physical trace. Negative boundary search takes
first lexicographic counterexample allowing prefix repeats at n3..5,
unit D, all S, all full-domain input words length<=5; stops at first
counterexample. This is premise testing, no stochastic null or significance.

Extract only symbolic target times from all1036 actual cells and exposed
N880 control; stop each panel BEFORE its first repeat. Do not use or
invent an actual root/head. Apply identical extraction to each dataset.
Record exact corpus/control/source key/input/code hashes. All exposed;
no fit, holdout, actual-key compatibility or native recovery claim.
Before any later SAT fit, preserve physical clauses and validate full tiny
projected SAT key sets plus known full valuations and planted recovery.

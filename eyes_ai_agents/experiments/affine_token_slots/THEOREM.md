# Hidden selector positions are affine after fixing H and order comparisons

This identity concerns the proposed shared-deck FIXED-INSERTION mechanism.
It is not an established Noita encoding, a linear law in observed raw numeric
labels, a prime-field cipher, recovered banks, plaintext or historical key.
Raw card labels can be globally renamed without changing the statement.

Fix proposed initial center H. Reserve-token ownership is reconstructed from
raw symbols by the N84rule: the selected raw card's token transfers to the old
center. Each token has a fixed initial bank. Let l_b=1for left,0for right,
k=sum(l_b), and p_b its unknown initial position. Unknown slot selectors are
physical positions, not ciphertext card IDs. All initial positions are distinct.

For a repeated token b let D be the distinct tokens since its last selection,
d=|D|, and z=sum(l_u for u in D). The two sides yield slot=k-1-z for l_b=1,
and slot=k+1+d-z for l_b=0. Therefore exactly

    slot = k+1+d-z-(d+2)l_b.

Substituting k=sum(l_u), with b notinD, also gives

    slot = (d+1)(1-l_b) + sum(l_u for u notin D union{b,H}).

Thus every repeated selector is an integer affine function of the bank bits
alone. Its VALUEis unknown until those bits are determined. Requiring these
hidden values to use at most26positions remains a difficult global constraint.

For first token b let P be prior distinct tokens, h=|P|, and
t=sum([p_u<p_b] for u in P). The sides yield slot=p_b-t for left and
slot=p_b+sum([p_b<p_u])=p_b+h-t for right. Thus exactly

    slot = p_b+h*(1-l_b)-t.

This is affine in positions, binary bank memberships and shared comparison
Booleans, but the Booleans must still encode ONE globally valid ordering.
It does not turn permutation recovery into an unconstrained linear solve.
Both identities hold as discrete equalities; removing reification can change
solver propagation/relaxations without changing integer mechanical witnesses.

N94checks7,776degree4initial-order/raw traces (31,104cells),64native existence
oracles, and four supplied full source keys through independent inverse-token/
physical arithmetic. Those checks corroborate the general two-branch algebra,
not unknown-key recovery. The fixed first-pair native probe remained UNKNOWN.

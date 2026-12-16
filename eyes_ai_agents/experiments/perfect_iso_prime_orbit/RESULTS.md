# What three stutter ties force on one visible orbit of size 83

Assume the N604 common-orbit perfect-isomorphism guarantee
for a finite reversible cipher and suppose all 83 output
labels form one orbit under its induced relabelings. The three
proposed input ties E1[36:39) to W1[36:39) then force the
minimal predictive state group to be **A83 or S83**.
There need not be an ordinary deck, and none of the other
long-window ties is needed.

| Raw index | E1 | W1 |
| --- | ---: | ---: |
| 36 | 26 | 20 |
| 37 | 14 | 14 |
| 38 | 21 | 21 |

The common word induces one global relabeling. It moves 26
while fixing two labels. An affine map on the prime field
has at most one fixed label unless it is identity, so the
visible relabeling group is nonaffine.

The prime-degree classification leaves the alternating and
symmetric groups, the projective cases of degree
1 + q + ... + q^(d-1), and exceptions of degree 11 or 23.
The only integer solution for degree 83 is d=2, q=82.
Since 82 is not a prime power, it gives no projective
case. The solvable transitive groups of prime degree embed
in the affine group, so the fixed-and-moved witness excludes
that branch. [Jones and Sezer, Proposition 4.4](https://arxiv.org/html/2402.13672v2)

N604 makes the minimal common reachable state space a
regular group action. Its left action on the visible labels
is faithful. An element fixing all labels preserves every
future output from a state, so predictive minimality makes
it fix the state, and freeness makes it the identity.
Thus the group size is exactly 83!/2 or 83!, depending
on which visible image occurs. This conclusion concerns
state count and allows a short shuffle recipe. A transitive
83-slot deck is one application. Another is a predictive
machine in which the most recent output is a function of
its state, since that readout is equivariant and onto and
all reachable states form one orbit.

The interval scan confirms this is a shortest single-window
affine exclusion among the frozen windows. H1, H2, H3 and
H5 individually admit extensions to conjugate affine maps.
The partial composition screen through depth four finds no
cycle-type obstruction for H3/H5 or the main triple. That
screen tests each partial word separately. It allows the
known stronger simultaneous affine obstruction for the
main triple. The earlier N791 shared-chart positive on
H3/H5 is unaffected.

## Exact starting-state ambiguity if the inputs are known

For a fixed complete machine and known input word emitting
r distinct of the 83 labels, the initial states giving the
same output sequence are exactly the pointwise stabilizer of
those r labels. Each alternative initial state is obtained
by one unique left action. Its output agrees precisely when
that action fixes every observed label. The same state count
holds at the end of the word by reversibility.

| Known-word transcript | Distinct labels | A83 states | S83 states |
| --- | ---: | ---: | ---: |
| W1[37:51), the 14-cell suffix | 10 | 73!/2 | 73! |
| W4 alone, the best panel | 68 | 653,837,184,000 | 1,307,674,368,000 |
| W4 and E5 from one common start | 82 | 1 | 1 |

The lower suffix count represents about 350 bits of state
ambiguity. Even the best single complete panel leaves over
653 billion starting states when the word is known.
If the panels really share a start, W4 and E5 together
leave only label 13 unused and remove the initial-state
ambiguity for either group. E3 and E5 cover 81 labels and
also suffice for A83. These are exact counts for a known
cipher and known words. Neither knowing two ciphertext
panels nor assuming a shared start supplies the words or
identifies the transition rule.

The audit rebuilt the three raw pairs, checked the
projective arithmetic and enumerated 511 panel subsets
per entry convention using an independent bit mask.
Both raw-1 and raw-3 entries give the same optimal pairs.
The cycle-extension routine was checked against explicit
conjugated affine maps on five labels. Small regular A5
and S5 deck controls matched every tested transcript
fibre, and the audit independently checked A5/S5 and
A6/S6 stabilizer counts.

All 1,036 cells and alignment windows were exposed.
Coordinates are zero-based, header-inclusive and half-open.
Exact source and audit hashes are recorded. The 83-label
orbit, universal isomorphism and short input tie remain
model premises. The key and plaintext remain open.

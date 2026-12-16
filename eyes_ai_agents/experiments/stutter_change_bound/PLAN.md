# E1/W1 minimum changed-input bound from inconsistent relative maps

Frozen before computation. Ordinary shared fixed-position-permutation/emit-top
cipher: deck D updated D<-D compose P_input, then output D[0]. Arbitrary shared
key, input alphabet, initial states. Inputs count chosen permutations; with
state-dependent/homophonic choices they need not count plaintext letters.
No ciphertext alignment is adopted as an equal-plaintext claim.

For two aligned traces, any run of identical chosen inputs keeps one relative
card bijection, including the entry ciphertext before that run. A pair of
trace cells i<j with equal left/different right OR vice versa therefore forces
at least one differing input among output positions[i+1:j+1). Treat each such
conflict as an interval of allowable changed-input positions. The minimum
interval hitting set is an exact RELAXATION bound, not a complete key or exact
real plaintext edit count. Unrestricted relative maps may change at cuts.

Target fixed E1/W1 aligned raw[0:99) and separately raw[1:99), common overlap;
W1[99:103) unpaired, other panels unused as constraints but entire1036 sole
corpus loaded unchanged. First trace cell is entry state, so only subsequent
inputs are compared. Raw0 entry applies when it is an ordinary ciphertext;
raw1 entry remains available if raw0 is external. No role is established.
No shifting/edit-distance search or choice among pairs. All data pre-exposed.

Compute all conflict intervals; greedy earliest-right-end stabbing gives an
upper witness (cuts), and disjoint selected intervals a matching lower witness.
DP independently computes minimum valid segmentation, number of optimal cut
sets, and possible/mandatory cut positions (only among relaxation optima).
Do not interpret optimal cuts as real edit locations; extra differences allowed.
One-operation explanation is ruled out only if lower bound>1.

Before target: exhaustive all binary trace pairs lengths1..6/all partitions
vs interval algorithm; n3 two-3cycle fixed-key one-change fixture recovers1
and retains actual change among optimal positions. Twelve fresh37-input83-card
full-shape supplied-key fixtures, E1/W1 common inputs except fixed4 changes,
must have bound<=true changes. No filtering/resampling. No unknown key fitting.
Matched N242 control and16 global83-label renamings get same2target analyses;
renamings invariance only, ONEcontrol no statistical rank/p-value.
Budget finite O(99^3) DP/pair enumeration, no solver/runtime extension.
Independent full graph shortest paths vs greedy/DP, source conflict witnesses,
packed intervals, every cut/block map, optimal position sets, known-key physical
replay and hashes. Coordinates raw0based/header-inclusive/half-open.

# N662: finite affine routing classification

Family: input(b,r) emits rank r of pile b and inserts it at the front of pile
d=a*b XOR s*(r mod2) XOR c. Bits a,s,c define all8 affine Boolean functions
of source bank and rank parity. Unknown initial membership is common across
panels; orders arbitrary, valid ranks required, only emitted card moves. No
alphabet bound, first-appearance order bounds, language or initial key.

Global bank-name exchange maps c to c XOR a XOR1. Thus a0 cases c0/c1 are
equivalent, leaving canonical IDs0,2,4,5,6,7, where ID=4*a+2*s+c. This is a
finite six-case classification, not independent evidence from gauge copies.
IDs4/5/6 revisit known stay/always-cross/odd-cross cases as encoding checks.
IDs2/7 are genuinely new target scopes. Non-affine bank/parity truth tables
and other move/readout/reset models remain outside this experiment.

Target uses raw0 and all3 primary trimmed word hypotheses, offsets1 onward:
E2[39:71)~E2[74:106), E4[57:90)~E5[58:91), E4[68:102)~W4[71:105).
Raw zero-based/header-inclusive/half-open. These are assumed repeated inputs,
not ciphertext facts. No other word policy. All target data exposed before.

When s1, a repeated-card bank recurrence is
post XOR ((a XOR m)*before) XOR XOR(post[last[d]] for d in recent) = m XOR c.
First-post bits remain free. When s0, every step has post XOR a*before=c,
including first appearances. Before/after tie bits and exact repeated-rank
equalities from N661 are necessary for every case. Also include each integer
row mod2 as an explicit redundant XOR. This is a weaker necessary model,
not a complete physical-key test. SAT/stall never establishes compatibility.

Use frozen N661 proof engine unchanged: original integer equations plus all
pairwise sums/differences,20 rounds, no branching or native target search.
Every UNSAT must have independently replayable arithmetic/XOR proof. STALLED
or LIMIT means open under this method. No post-evaluation method expansion.

Before target:66,624 exhaustive three-step physical traces over3/4 cards,
all ordered two-pile splits and all8 maps verify update equations, repeat ranks,
inverse and bank-name gauge. Six fixed fresh full-length physical sources,
seed662000+ID, copy the same words with random ranks1..8. Draw banks/deck/ranks
once; source-only16-worker10-second first-feasible generation keeps pile sizes
>=17 through explicit flow bounds. No retries; failure stops target admission.
Every source's true bank trajectory must satisfy all original/derived equations.
These are invariant controls, not recovery tests or statistical nulls.

Independent audit reconstructs equations from direct same-bank indicators,
replays sources by card positions, checks all finite/gauge controls and all
proof steps via frozen independent N661 verifier. Freeze/hash corpus, sources,
inputs/keys, generic encoder, engine and plan. Record scoped ledger afterward.

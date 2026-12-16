# N658: rank-parity routed two-pile necessary equations

Concrete rule: input(b,r) emits rank r of pile b, removes it and inserts it
at the front of pile b XOR (r mod2) XOR phase. Phase0 crosses on odd ranks;
phase1 crosses on even ranks. Both conventions are specified before evaluation.
Input determines source pile/rank; only the emitted card moves. Initial label
membership is shared across panels, within-pile orders arbitrary. Ranks must
exist; known-input reversal takes the destination front and restores rank r.
No target alphabet/rank/pile-size cap or supplied language/key is imposed.

For a repeated card c, its rank is the number of distinct cards emitted since
its previous appearance that currently share its pile. Let S be those distinct
cards, m=|S| mod2, b the source pile, z_t its post-output pile and z_last[d]
the current pile of d. Then rank parity=m XOR (m*b) XOR XOR(z_last[d]).
Consequently z_t XOR ((1 XOR m)*b) XOR XOR(z_last[d]) = m XOR phase.
The pre-output pile b is the previous post-output variable for that card, or
its shared initial-membership bit if this is its first appearance in a panel.
First-appearance post-output bits remain free in this necessary relaxation.

Equal input words imply equal pre-output AND post-output pile bits. Impose only
offsets1 onward of E2[39:71)~E2[74:106), E4[57:90)~E5[58:91),
E4[68:102)~W4[71:105). These are hypotheses, not ciphertext observations.
Raw coordinates are zero-based, header-inclusive, half-open. Test starts0/1/2
separately, all seven nonempty hypothesis subsets plus no-ties baseline.

This is an exact GF(2) necessary test, not a complete rank/order/key fit. A
checked XOR combination0=1 excludes the stated conditional model. A SAT bank
trajectory supplies only parity compatibility. Dimension/rank quantify this
relaxation only, not the number of physical cipher keys or meaningful plaintexts.
No native target solver or runtime cap; evaluate all48 finite systems.

Before target evaluation: exhaust three-step traces on3/4 cards over every
two-pile split and both routing phases, checking rank parity, bank recurrence
and inverse. Validate Gaussian elimination on64 small systems by full Boolean
enumeration. Twenty-four fixed fresh controls (four per phase/start), seeds
658000+100*phase+10*start+i, use full9 lengths and the same copied input words.
Draw initial41/42-card split and ranks1..8 once. Source-only bank choices obey
prefix size bounds guaranteeing minimum17 cards; switch weights depend on the
drawn rank parity and phase. Generation uses16 workers,10 seconds, first feasible
assignment and drawn bank hints. No retries/resampling; generation failure stops
target admission. All control equations must accept the true bank trajectory.
These are invariant controls, not unknown-key recovery or statistical nulls.

All target data were historically exposed. No untouched holdout or significance.
Freeze plan/code before target execution. Record corpus, source, input, initial
key, equation, code and plan hashes. Independently replay physical sources,
reconstruct equations via literal recency slices, use different elimination
order, check rank/solutions or XOR contradiction certificates, then ledger.

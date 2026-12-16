# N657: simultaneous cycle-length inference for emitted-card transfers

Extend N656's invariant to k cyclic piles: input(b,r) emits rank r of pile b
and inserts it at the front of pile(b+1) mod k. Initial label-to-pile membership
is common across panels, orders arbitrary. More generally consider one fixed
permutation F of pile names, with the emitted card moving to F(b), no other
cross-pile movement. Input determines source pile and rank. F and the pile
count are unknown; operations only need exist on the realized states.

For a cycle of length k, current pile phase of c equals its initial phase plus
its earlier emission count mod k. Every corrected equal-input alignment gives
one difference equation on initial phases. Signed cycle defects must be
divisible by k. Compute exact integer defects and their gcd per connected
label component; no native target search or alphabet cap. A gcd1 forces that
component into fixed piles under arbitrary permutation F. A gcd0 imposes no
cycle-length restriction. Consistency is only a necessary witness.

Hypotheses: only offsets1 onward of E2[39:71)~E2[74:106),
E4[57:90)~E5[58:91), E4[68:102)~W4[71:105). Raw zero-based,
header-inclusive, half-open. Test starts0/1/2 separately, and all7 nonempty
hypothesis subsets. All target data previously exposed. No untouched split,
language, crib, target key or significance claim.

If the component containing64/57 is forced into fixed piles and contains all
intervening labels at E2 raw47/82 (previous33/34), check N629's12-versus38
move-to-front rank obstruction directly. This supplies a conditional exclusion
of the front-insertion fixed-F model only if all premises are reverified.
Otherwise report the exact surviving cycle-length restrictions, not exclusion.

Before target evaluation, exhaust three-step card-identity words for all
ordered splits on3/4 cards, two/three piles, all permutations F, verifying
membership evolution, reversibility and relevant repeat-rank formula when
F fixes a pile. Nine fresh source controls (k3/4/5 by starts0/1/2), seeds
657000+10*k+start, use full target lengths and the same copied input words.
Rank choices1..3 and deck order are drawn once. Bank assignments use explicit
physical-validity constraints guaranteeing every pile retains at least4 cards;
16-worker10-second first-feasible generation, random choices as hints.
No retries/resampling. A failed generator stops target admission. These are
invariant controls, not unknown-key recovery or native solver validation.

Budget: all96 equations83 labels per target framing/policy, exact unbounded
integer arithmetic and gcd. Controls/tiny checks run once. Falsifiers are
explicit signed-cycle defect certificates and a checked rank contradiction;
timeouts during generation never count as exclusions. Independent audit must
verify modular feasibility for k2..83, integer certificates, physical sources
and the rank certificate without importing producer. Record exact hashes and
one scoped ledger entry. Do not claim that the word hypotheses are facts.

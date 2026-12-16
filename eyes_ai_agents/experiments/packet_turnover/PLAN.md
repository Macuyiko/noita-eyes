# Two-face prefix turnover via two involutive matchings

New physical rule:41 two-faced cards, ordinary input rank r0..40; emit the
front face of card r, then turn over the whole prefix through that card,
reversing card order and flipping every card in it. One auxiliary eye J
emits without changing the deck. Raw0 is external, raw1 the common initial
top BACK face (observed66), ordinary/auxiliary payload raw[2:n). The paired
initial signed deck is arbitrary; J is unknown in the puzzle. Fixed-rank
updates are involutions, forward/backward input decoding is unique and
ordinary outputs never double. This is distinct from N311's unsigned
83-position inverse codec and N619's constant flip schedules.

Representation: add one hidden sentinel S=83. Let L match two faces of
each card, plus J-S. For a physical deck (front f_i,back b_i), let K match
J-b_0, f_i-b_(i+1), and f_last-S. L union K is one alternating cycle.
After an ordinary output c from previous top-back p, K is conjugated by
the transposition(p,c), while L stays fixed. For c!=p, remaining one cycle
is equivalent to c having been a front face, so to a valid prefix turnover.
Adjacent ordinary repeats after deleting J are impossible and must be
checked separately. Prove/test this representation exhaustively on tiny
signed decks, then independent full physical fixtures.

Recovery formulation: unknown perfect matchings L,K0, L[J]=S, K0[J]=raw1.
Known output transpositions give each K_t as a known conjugate of K0.
Require L union K_t connected at initial and every prefix stage. CP-SAT
starts with two matching constraints; invalid cycle components supply
globally necessary crossing-edge cuts, at most128 per iteration and32
iterations. A size-two component gives L_ab+K_t,ab<=1. No model changes
after candidates. One worker120 total wall seconds, native remaining
budget only. No unchanged retries after UNKNOWN. Hash all inputs/cuts.

First-stage calibration is KNOWN-AUXILIARY only, blind to the initial
matchings/deck. Twelve tiny models must agree with full enumeration of
all initial face orders with a fixed initial back. Then one fresh full-size
physical plant620000, random ranks, common arbitrary signed deck, source
shape1036, no coverage conditioning. Fit first two thirds of all panels,
freeze initial matchings, then decode348 reserved ranks. Require full
mechanical replay and>=90percent exact reserved rank recovery. This known-J
diagnostic does NOT admit actual Eyes searching over an unknown J. Stop
on failure. If it passes, separately design unknown-J recovery before
any target fit. No target search in this experiment.

All actual data already exposed; full sole corpus loaded only for shape
and initial-value convention, not fitted here. Coordinates zero-based,
header-inclusive, half-open. Record exact hashes; unknown/timeouts are
not exclusions. Old workspace is not used.

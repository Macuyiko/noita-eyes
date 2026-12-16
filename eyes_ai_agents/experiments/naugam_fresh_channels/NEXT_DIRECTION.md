# UNEXECUTED candidate: asynchronous fresh-prefix transport

This is a lead, not a result, a N877 model change or an evaluated cut family.
Do not apply it without a separate proof, inventory, finite checks and plan.

Naugam's rotation can be absorbed into a stationary board. At raw step t,
the stationary read position is x=h-t*S modulo p; partner position is x+D.
Unlike an arbitrary partner map/shared permutation, these translations commute,
so the stationary partner rule does not depend on the panel's clock.

Candidate sufficient condition for comparing different raw times t,u:
each prior CT prefix has no internal repeats, and the labels shared between
the two prefixes appear in the same relative order. Their unique labels can
then be merged into one schedule, processing a unique-to-one-panel fresh
label on that side alone and a shared fresh label on both sides together.
Check carefully that the fresh-output invariant survives this asynchronous
schedule. Distinct target labels absent from BOTH prior prefixes would then
suggest the shifted-head inequality:

    h_left[t] - t*S != h_right[u] - u*S  (mod p)

or forbid joint selectors H_left[t,h] and H_right[u,h+(u-t)*S]. Equal target
labels do not imply equal heads. No PT word identity is proposed.

Essential checks before using this candidate: shared-label order cycles,
one-sided fresh transitions, unequal clocks with common fresh outputs,
internal prefix repeats and target labels already seen in the OTHER prefix.
The broad N876 arbitrary-f/P theorem alone does NOT justify removing clocks:
conjugated partners may depend on time if f and P do not commute. Need a
specific Naugam proof and independent small exact physics/counterexamples.

If sound, compare exact feasible tiny key sets and calibrate on frozen
controls before actual fitting. Do not extend N876 after reuse, silently
assert a new exclusion, or retry N877 unchanged merely for more time.

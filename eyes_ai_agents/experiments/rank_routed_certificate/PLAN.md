# N661: proof-producing exact-rank propagation

Question: can the N660 native negative be independently certified using a
weaker necessary model, with no alphabet cap or first-appearance order bounds?
Target scope remains phase0/raw0/shared initial membership and three primary
trimmed word hypotheses. All1036 cells and raw/header-inclusive coordinates.

Use N658's exact repeat-routing XOR equations and before/after input-tie bits.
For each aligned pair where both cards have appeared before, let S,T be the
distinct cards since their respective previous outputs, b their common source
pile, and Z(S) the sum of current post-output pile bits of cards in S. Equal
integer ranks imply Z(S)-Z(T)+(|S|-|T|)*b=|S|-|T|. This follows by checking
b0 and b1, not by fitting or assuming initial orders. It is stronger than its
mod2 consequence already present in N658.

All these integer equations are centered: replacing each bit x by sign2*x-1
makes the RHS zero. After certified equal/opposite bit substitutions, a
coefficient whose absolute value exceeds the sum of all others proves
impossibility. If equal to that sum, triangle-equality saturation forces every
other sign to oppose its signed term, yielding exact equal/opposite bit aliases.
Combine with full XOR elimination: identical affine expressions imply bit
aliases; an inconsistent row produces an explicit XOR0=1 certificate.

Before target, freeze the finite inference budget: original integer equations
and every pairwise sum/difference, deduplicated by primitive coefficient form;
no higher-order combination search, branching or seed selection. At most20
rounds, each productive round must merge bit classes. Stop with UNSAT only on
a checked arithmetic/XOR contradiction; STALLED/LIMIT are not exclusions.
Every derived alias carries a replayable justification from earlier rows or
one integer combination. No native target solver is invoked.

Calibration:64 fixed small mixed XOR/centered-integer systems compared with
full Boolean enumeration for soundness (incompleteness is allowed), plus
exhaustive dominant-coefficient rules with1..4 variables and coefficients-3..3.
Reuse the24 previously exposed N658 physical sources as invariant controls:
every original/derived equation must retain its literal true bank trajectory.
These are not fresh recovery controls or statistical replications. Both source
phases are tested with their own equations; target uses phase0 only. No fitting,
prediction, key recovery, language or semantic claim.

Independent audit reconstructs XOR and integer equations directly from corpus
recency slices, replays every proof step and final contradiction, verifies the
finite rule controls, and pins all hashes. UNSAT certifies only the stated
conditional weaker model and therefore N660's physical scope. Failure to find
a certificate leaves N660's native result unproved; never expands the method
after target evaluation to call it successful. Record ledger afterward.

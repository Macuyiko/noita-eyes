# Packet turnover has an exact matching formulation; recovery is uncalibrated

The proposed two-face prefix-turnover rule is now represented exactly by
two unknown perfect matchings and a sequence of known conjugations driven
by the observed outputs. This is a concrete reversible construction that
escapes N618/N619's constant-orientation exclusions. Neither tested recovery
method recovers the full-size planted initial key, even with the auxiliary
eye supplied. No actual Eyes fitting ran. The mechanism remains unresolved.

## Physical rule and exact representation

There are41 cards with two distinct eye faces each. Input rank r0..40
emits the front face at rank r, then turns over the complete prefix through
that card: card order reverses and every card in the packet flips. Input41
emits an auxiliary eye J without changing the deck. The rank updates are
involutions. Given a current deck and output, the selected rank is unique
when the eye is a front face. Ordinary consecutive emissions cannot repeat
the previous ordinary eye. The fixed position updates guarantee equality-
pattern isomorphism for repeated input words, with J fixed by relabeling.

The tested framing treats raw0 as external, raw1 as the common initial
top BACK face, and raw[2:n) as payload. This is a proposed framing, not
established eye semantics. The actual corpus has common raw1=66, but only
its shape is used in the synthetic recovery experiment.

Add one hidden sentinel S=83. For a deck with front/back pairs(f_i,b_i),
let L pair card faces, together with J-S. Define a relabeled contact
matching K by edges J-b_0, f_i-b_(i+1), and f_last-S. This is the physical
contact matching after relabeling each face by its mate, not an extra
physical move. L union K is one alternating cycle. Conversely this one
cycle reconstructs the complete signed deck from J.

After emitting c from previous top-back p, the exact update is
K <- T(p,c) K T(p,c), with L unchanged. Edges J-p and c-v become J-c and
p-v; other unordered contact edges remain. For c!=p, the result is one
cycle exactly when c was a front face, so a permitted prefix turnover.
The equality exception c=p must be rejected separately. Auxiliary J is
removed from this ordinary emission walk and makes no state change.

Thus a shared initial deck is equivalent to unknown matchings L,K0 with
L(J)=S and K0(J)=initial_back, and connectivity of L union each known
conjugate of K0. The unknown pair assignment and initial card order are
both retained. No guessed letter mapping or limited rank alphabet is used.
Reconstruction and the one-cycle criterion agree with literal prefix
turnovers on all3674 nontrivial transitions of all signed decks with
one to three cards. The full physical plant is independently replayed
forward and backward from its known generating key.

## Recovery experiments

The CP-SAT method uses two exact matching constraints and adds crossing-
edge cuts for disconnected cycle components. Within the120-second budget
it produces20 invalid matching candidates and adds2560 cuts, then returns
UNKNOWN (119.52 wall seconds). They are relaxation assignments, not valid
physical keys or compatible ciphertext witnesses.

A separately frozen incremental Glucose4 diagnostic tests the SAME already-
exposed620000 plant. It retains learned clauses and supplies75043 distinct
necessary two-vertex-cycle exclusions up front. It reaches its512-candidate
limit in48.32 seconds, with65536 additional connectivity cuts, and returns
UNKNOWN. It stops at the candidate cap, not the120-second deadline. No
generating deck or earlier CP cuts are supplied to it. This repeated plant
is not fresh calibration, a general reliability result or an Eyes test.
The different construction/iteration limits also preclude a controlled
solver-performance comparison from these timings.

The fit uses only the first two thirds of synthetic panels. A compatible
initial key would be frozen before decoding348 reserved ranks, with no
refit. Neither method returns such a key, so no suffix prediction is
claimed. The auxiliary eye is supplied in both experiments. Unknown-
auxiliary recovery, required for the actual puzzle, is not calibrated.

## Audits and calibration limits

Independent standard-library checks verify all3674 representation transitions,
full source regeneration, physical forward/backward replay, raw conjugation
histories, matching validity, every cut's disconnected candidate component,
and retention of the known true key by all cuts. The incremental audit also
reconstructs every upfront binary clause and its hash, checks the generating
key against all75043, and verifies every returned candidate obeys them.

Twelve original tiny cases agree with exhaustive initial-deck enumeration;
ten are simple repeated-output negatives and two are positives. A separately
planned stronger calibration makes k different first-face requests from one
three-card initial state. Both solvers recover the k1..3 cases, with72/36/12
brute-force keys. Both exclude k5. At k4, the true answer is infeasible;
incremental SAT proves it, while CP reaches UNKNOWN under its unchanged
32-candidate cap. This distinguishes incomplete search from unsoundness.

The first additional calibration harness incorrectly required a completed
answer rather than allowing UNKNOWN and stopped at k4. Its source is
preserved as calibration_initial.py. The reporting assertion was corrected,
with no solver/model/budget changes, and all five cases were rerun. The
independent audit checks the reported feasible/infeasible/unknown outcomes
against all120 possible initial face orders. This later calibration is not
pretended to have preceded the full-size diagnostics.

The exact representation is available for a different inference method,
but adding more unchanged cycle cuts is not currently justified as a
recovery strategy. These failures exclude no packet-turnover family and
provide no evidence that the Eyes use it.

All1036 symbols of the sole corpus are loaded for shape, all previously
exposed. Coordinates are zero-based, header-inclusive and half-open for
intervals. Source prefix payload contains670 cells; reserve348; raw0 and
initial-back fields account for the other18. All input/code/plan hashes,
matching candidates and cuts are retained in JSON receipts. No old workspace
dependency, plaintext, language, historical key or solution is established.

Commands: run.py (uv ortools), sat.py and calibration.py (uv ortools plus
python-sat); audit.py, sat_audit.py and calibration_audit.py use standard-
library Python. No actual target fit is present in any receipt.

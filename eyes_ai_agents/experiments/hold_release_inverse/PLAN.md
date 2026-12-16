# Exact hold-release inverse recovery calibration

Keep the explicit N323 hold rule, not a sourced historical mechanism:
n=83,m=37,L=46; input p emits A[p], swaps A[p] with H[p], rotates A left1.
One arbitrary common83-card initial permutation; no language/letter map.
Raw0 external, payload local time=raw-1. The code size37 is a fixed
calibration point among the14 unresolved candidates, not a language claim.

New exact representation: in the unrotated active coordinates, each input
at time t swaps active register a_t=(p_t+t)modL with hold register p_t,
emitting the old active register. If a repeated eye last appeared at u
and next appears at t, its release time s satisfies u<s<t,
p_s=p_u, a_s=a_t, no p_u in(u,s), and no a_t in(s,t).
For a first occurrence, the initial register is either untouched active
a_t, or hold p_s first released at s<t followed by no read a_t until t.
One shared all-different initial register per eye completes the key.
These conditions should be sufficient as well as necessary; literal
returned-key replay is mandatory before calling a fit compatible.

Fit two fresh sources631000,631001, stop at first failed gate. Each source
has target panel lengths (1027 payload cells), uniformly sampled inputs
with four corrected trimmed copied input words. Every initial key is
arbitrary and separately sampled; no coverage conditioning/replacement.
Train complete panels E1,W1,E2,E4,W4,E5 (667 cells). Reserve complete
W2,E3,W3 (360 cells), which never enter the model. Source/truth/input/key
hashes fixed before fitting. The builder receives only train ciphertext,
sizes and the corrected four word hypotheses. No key/true-input hints.

Budget:300 native wall seconds,1 worker, fixed seed631, no objective or
incumbent selection. Freeze first returned key before reading evaluation
ciphertext into the decoder. Gate: all667 fitted cells physically replay,
all copied input ties hold, and all360 reserved input indices decode
correctly with no invalid cell. Original key-coordinate recovery recorded
separately; equivalent predictive keys need not be identical. Stop at first
UNKNOWN, invalid fit or prediction failure. No actual Eyes fit in this
registered run, even after a pass; target selection/controls need a separate
plan. No language score or significance claim.

Before full fitting, sixteen n5/m2 tiny cases are compared against literal
enumeration of all120 initial keys and unique supplied-state inverse reads.
Eight physical positives and eight random no-double triples of panels are
generated without solver selection. All returned tiny keys must physically
decode; a native exclusion must match the exhaustive oracle. Native tiny
UNKNOWN fails the gate.2sec per tiny case. Exact traces and oracle key counts
recorded. No native full-size UNSAT claim can be certified merely by this
gate; UNKNOWN is not an exclusion.

All1036 target symbols loaded for lengths and hash only. No target values
enter a fitter. Synthetic sources and all old target data are conceptually
previously exposed to the program generator, but reserved fresh synthetic
panels are not used for fitting/selection. Raw coordinates zero-based,
header-inclusive, half-open; every internal payload position is raw-1.
This replaces N139's failed initial-slot DFS with common-input release
constraints; it does not extend its node cap or reinterpret N630 vectors
as complete states. Exact inputs/key/plan/code/runtime hashes recorded.

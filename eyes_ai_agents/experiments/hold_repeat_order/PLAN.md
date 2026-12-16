# Hold-array shared-input short-return order

Keep N323/N324's exact local rule: m holds, L=83-m active cells; input
p in0..m-1 emits A[p], swaps A[p] with H[p], rotates active cells left1.
Common reset is not needed for this necessary short-return test. Evaluate
only the14 previously open cases h0/m37..41 and h1/m33..41, where local
time=raw-h. Test three corrected long-window equalities, then separately
add trimmed stutter. These are plaintext hypotheses, not CT observations.

Derivation: emitting x at u puts it in H[p_u]. Before its next output at
t, the first later use of p_u at release time s must satisfy u<s<t.
While active its position decreases by1 each step, so
p_t = p_u-(t-s) modL. If g=t-u <= L-m+1, wrapping is impossible with
both indices in0..m-1. Thus p_u-p_t is in1..g-1. For g=2, s=u+1,
p_(u+1)=p_u and p_t=p_u-1. Use g2 equality before other constraints.

Construct input equality classes from corrected passage ties and the g2
middle equality. For all returns with g<=L-m+1 add strict directed edges
p_u>p_t. A directed cycle, or a path of at least m edges, excludes that
case under its equality hypotheses. Save the exact edge/cell proof. If
neither exists, this test is unresolved, not a compatible code/deck key.
Use only this rank lower-bound rule; omit other hold constraints.

Budget: finite union/graph traversal across28 candidate/policy cases,
no optimization/native solver. Controls:14 fresh full-size physical plants,
one per candidate, with copied input words on target-length panels. Verify
every derived equality/inequality against generating inputs and retain
truth; same graph procedure/budget, unknowns remain unknown. Exhaust small
hold arrays n3..6, all legal m and short input words, checking the return
inequalities by direct A/H arrays. Independent checker reconstructs all
target classes/edges and certificates from full corpus. Exact input/key
hashes recorded. No language, prediction, key fitting or significance.

Full1036 corpus loaded solely from data/corpus.json; h1 explicitly models
1027 payload cells. All windows/data exposed. Raw coordinates zero-based,
header-inclusive, half-open; payload offsets named. No Caboose. This new
shared-input condition does not rerun N324's independent-card projection
or extend N139's failed initial-key DFS budget.

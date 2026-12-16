# N687: balanced persistent SAT geometry inference

Frozen before encoding tests/fits,2026-11-12. Same conditional13-card pair
readout78+5aux and four corrected trimmed read-head/input-word hypotheses.
No mechanism/key/plaintext established. Sole full corpus data/corpus.json,
1036 previously inspected symbols, raw zero-based/header-inclusive/half-open
coordinates, offsets1..L-1 in the four N682 windows. No language or holdout.

Addresses N686's measured limitations: persistent native solver rather than
417 fresh CP-SAT solves, and round-robin claw selection across ALL labels.
Model still uses degree22/inclusion/map-equivalent adjacency variables;
acceptance still requires full explicit pair chart and13-card action replay.
No graph relaxation alone is a witness. Existing inverse-pair helper handles
n>=5; tiny n4 checks all720 charts for its root ambiguity.

Engine pycryptosat5.18.0, one CryptoMiniSat object per phase,16 native threads,
default seeds/no truth hints. No exposed native presolve/branch statistics
are invented. Record per-call encoding/native times, clause/variable counts,
CNF prefix hashes and candidate data.600 total wall seconds per phase,
max2048 candidates; stop after a complete constraint batch if >2million
variables or >8million clauses. UNKNOWN/timeouts/limits are not exclusions.

Base cardinalities/weighted degree equations are encoded by a reduced
threshold BDD: z -> ITE(literal,high,low), two clauses per node, guarded true
root. Positive/negative coefficients and known units are normalized exactly.
This is existentially equivalent to the threshold condition; canonical
node values give a constructive extension. Keep every node definition and
threshold journal plus exact emitted clauses for independent verification.

Selection: at most128 new claw clauses per graph, one per center per round,
starting at iteration modulo total labels. Center queues in cyclic order;
within a center use lexicographic leaves, skip already added compressed
clauses. Claw clause is -e_ab|-e_ac|-e_ad|e_bc|e_bd|e_cd. It is the SAME
universal pigeonhole constraint as N686, now balanced. Next up to16 disjoint
negative Gram supports from frozen N685 procedure. For support k<=5, impose
ALL PSD conditions on that selected support by forbidding every graph mask
whose2I+adjacency is non-PSD. Enumerate the catalogue exactly by integer Schur
complements/gcd reduction, not floating eigenvalue signs. Auxiliary eyes have
isolated rows; changing their diagonal2 to0 cannot repair a negative block.
Thus these pattern clauses preserve EVERY true pair chart. This strengthens
the one-vector condition on those supports, without cut auxiliary variables.
For larger supports exclude only the observed exact adjacency pattern,
whose negative integer principal quadratic form proves it impossible; this
is a weaker lazy consequence than the original weighted inequality, not a
claim to encode that whole inequality. Explicit full-chart acceptance remains
unchanged. No extra unknown Boolean products or BDD nodes are added by cuts.

Calibration: independent exact PSD catalogue check for all graphs on up to5
vertices using principal-minor determinants; threshold-BDD truth checks on
16 frozen small signed/duplicate/guarded inequalities under all assignments;
incremental API check. Reuse8 exposed N686 tiny fixtures for paired encoding
comparison; independently enumerate all720 charts per fixture. Source686000
is an EXPOSED paired recovery benchmark, unchanged input/600-second budget,
not fresh blind evidence. Also generate fresh source687000 before fitting,
using frozen N682 recipe/domain counts/no repair. Require complete witnesses
on BOTH paired and fresh sources before actual admission with same600-second
configuration. If paired fails, fresh/actual stay unrun. A source known-chart
CNF extension is a soundness certificate, never recovery or a hint.

Independent audit reconstructs base primary variable classes, weighted
constraints and all BDD threshold functions, regenerates source truth, extends
it through every recorded node and verifies EVERY final CNF clause. Check
all candidate degrees/maps, balanced-cut counts/patterns, exact negative
Gram certificates/catalogue masks, retained prior cuts, clauses/prefix hashes,
and all returned full charts/actions. Record exact corpus/code/helper/input/
chart/CNF/result hashes and ledger; run verifier. Matched comparison changes
several inference components, so no isolated causal speed claim. Do not
rewrite N686's failure or interpret a failed gate as cipher exclusion.

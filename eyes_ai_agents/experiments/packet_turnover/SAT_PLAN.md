# Incremental Boolean matching diagnostic

Preserve the failed120s CP result and audit. The exact matching/cycle model
is unchanged. Use Glucose4 with sequential-counter exact-one constraints
for both perfect matchings, and keep learned clauses while adding cycle
cuts. Add all necessary two-vertex-cycle exclusions for every known prefix
stage up front: not(L_ab and K0_inv(a)inv(b)). Each is a binary clause.
Deduplicate them and record their count/hash. Larger disconnected component
cuts are ORs of crossing matching edges, still globally necessary.

Budget120 total wall seconds including formula construction, up to512
candidate matchings, batches of at most128 cuts using the same stage order.
Interrupt native solving at remaining deadline, no unchanged restart on
UNKNOWN. Check the same12 tiny full-enumeration cases. Then rerun the SAME
already-exposed620000 physical plant with known J. The algorithm receives
only prefix ciphertext and J; no known deck or old CP cuts. This is a
paired diagnostic on exposed synthetic data, not fresh calibration or
admission for actual Eyes fitting. Freeze any compatible key before suffix
decoding. Unknown-J recovery remains untested. No target fit in this run.

Independent audit checks all upfront clauses on the known generating key,
literal matching/cycle witnesses and every added cut. Preserve original
CP failure; do not infer recovery reliability from this single repeated
plant. Same input hashes, corpus/coordinate conventions and no plaintext
or language assumptions.

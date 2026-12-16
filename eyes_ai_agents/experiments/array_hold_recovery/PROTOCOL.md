# N139: explicit rotating per-plaintext hold array, joint symbolic recovery

Frozen2026-11-04 before source generation/fitting. This is a NEW LOCAL completion
of N137's incomplete idea, not its original executable recipe or creator clue.
State:57active slots A and26hold slots H, containing all83distinct symbols.
Code p in0..25: emit A[p], swap A[p] with H[p], rotate all57active slots left1;
holds do not rotate. Shared arbitrary unknown initial83symbol permutation,
reset for every panel. Every first cell ordinary. Plaintext slot codes are
abstract indices, NOT established letters. The31extra active positions form
the rest of the rotating array. Fixed partition/window/step are explicit
hypotheses, not source facts. This differs from N138's single hold and common
reserve permutation. No crib/equal-plaintext alignment, header or known key.

Inverse with supplied state locates emitted c in A[0:26]; its index gives p,
then performs the same swap/rotation. Missing/out-of-window c invalid. Repeated
identical ciphertext symbols are structurally impossible because the emitted
symbol enters a nonrotating hold before the next output.

Recovery: track each panel's physical array as a permutation of INITIAL SLOT
tokens0..82, initiallyidentity. One shared unknown q maps raw labels to initial
tokens. Consume each already-assigned frontier label, finding its physical slot;
reject unless in0..25, then swap with57+p and rotate active slots. After closure,
for each unassigned frontier label intersect currently available A[0:26]token
sets across panels having that label next, minus tokens already owned by other
labels. Branch smallest domain, then most frontier occurrences, then raw label;
token values ascending. One-to-one assignments throughout. First full-prefix
witness only; unused q entries filled lexicographically with unused tokens.
This is exact compatibility search, not a uniqueness or language solver.

Budget each fit100000visited nodes,2000000valid cell transitions,120worker wall
seconds,180parent seconds. Check limits before counting/performing each charged
operation. Any cap means UNKNOWN, never excluded. No restart, memoization,
estimate-based pins or post-result tuning. If complete search exhausts, only
the stated local model/prefix may be called INFEASIBLE. Save counters, stopping
reason, selected q, maximum consumed-cell progress and bound inputs/code hashes.

Calibration: four FRESH keys/code streams seeds139001..139004, all canonical
full lengths, q arbitrary83permutation and iid uniform codes0..25. No key retries,
coverage conditioning or English. Four global raw renamings seed139100+i;
equivalent positive invariances, NOT negative statistics/independent samples.
All fits same budget, stop subsequent fits on first original failed gate.
Fit688prefix cells; freeze first chosen q before348suffix codes and source
truth comparison. Gate exact original83entry q plus every withheld code. Missing
prefix label coverage is recorded without replacement or weakened key gate.
No actual Eyes fit even on success; a later actual/control/language study
needs its own protocol and meaningful source/letter validation.

Preflight32n=5,K=2,L=3 two-panel cases,16fresh positive,16arbitrary ciphertexts;
enumerate all120initial permutations independently to verify solver SAT/UNSAT
and every selected witness, not planted-key uniqueness. Check zero node/cell/
wall limits return UNKNOWN. Independent slot-position physical replay validates
both symbolic transition and source code roundtrip. Include wrong update,
invalid hold output and duplicate-initial-label negatives. Full true keys may
be audited after frozen search only; supplied-key replay is not recovery.

Corpus sole actual input data/corpus.jsonfull1036cells SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only names/lengths used for fresh sources. Prefix[0:floor(2*n/3))688,
suffix[cut:n)348; zero-based/header-inclusive/half-open. Actual data already
exposed, no untouched historical holdout. Record dependency/runtime/input/key
hashes; no foreign or old-workspace code/framework execution.

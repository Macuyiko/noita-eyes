# Verified exclusion for the shared ring and all three alignment assumptions

No circular order of the 83 symbols satisfies all 96 tested input
equalities under the N927 two-output jump mechanism. Sixteen-worker
CP-SAT first returned infeasible in 1.680 seconds. An independently
encoded Boolean formula also returned UNSAT, and DRAT-trim verified
its proof against all 362,292 clauses.

The mechanism uses the two most recent outputs. Remove the newer
one from a shared circle, then jump from the older one by the input
offset modulo 82. All 82 offsets are available. The result needs
the conjunction of the three N365 entry-framed hypotheses H1, H2,
and H3, with 31, 32, and 33 equalities respectively. Raw0 is external,
raw[1:3) initializes the state, and raw[3:] is the emitted stream.
The result excludes that exact conjunction. It leaves each smaller
subset's joint feasibility outside this proof. The earlier
independently replayed H2-only ring still stands.

The integer search represents rank differences as centered residues
modulo 83 and uses the 27 residue bounds previously derived from
the alignment. All 33 H3 tie equations then become plain integer
equalities without a wrap variable. H3 also requires the five-label
order proved in N928, up to reversal. Choosing one orientation and
putting 26 at rank zero fixes symmetry. Every valid oriented ring
has a rotated or reflected representative in this gauge, since
reversing the ring negates each jump modulo 82 and preserves ties.

Both N927 controls validated in full with known ranks pinned. The
unhinted control searches reached active search and returned UNKNOWN
after 30 seconds. The target reached active search at 0.79 seconds.
The conditional exclusion relies on the Boolean proof rather than
assuming the solver can recover a planted key.

The Boolean replay uses deleted ranks directly modulo 82, through
9-bit vectors, and the independently checked symmetry and residue
constraints. It used Z3 to produce clauses and Glucose4 to prove
UNSAT in 3.13 seconds. This was a distinct proof attempt declared
after the integer result. Pinning each known control ring gave SAT.
OR-Tools' documented proof support applies to pure SAT with stated
settings, so the integer verdict was followed by a separate Boolean
proof. [OR-Tools proof parameters](https://github.com/google/or-tools/blob/stable/ortools/sat/sat_parameters.proto)

The CNF exporter originally wrote 69,937 as the variable count
while the clauses use IDs as high as 196,781. The first verifier
attempt stopped at that header. A saved copy changes only the
header count. The clause body is byte-identical to the original,
and the solver and existing proof were left untouched. The second
verification reports `s VERIFIED`. The receipt binds the original
and corrected CNFs, unchanged body, proof, verifier and log hashes.

The run loaded all 1,036 cells of each dataset. The source keys,
equations, native logs, code and hashes are retained. All data were
exposed. Coordinates are raw, zero-based, header-inclusive and
half-open. The puzzle and plaintext remain unresolved.

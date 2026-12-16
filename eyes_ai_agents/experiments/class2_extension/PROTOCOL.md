# N77: frozen class-two exponent-five extension question

This is a new conditional structural question after N76, not a repair of its
commuting-action exclusion or a complete cipher. No historical construction
evidence privileges this family. The reason for testing it is that it admits
noncommutation and hidden states, while retaining an exact finite universal
test. Five is frozen from the raw glyph radix, not selected by target outcome.
No other exponent/class is searched if this fails.

Model: the same three registered partial maps extend to permutations whose
generated group has central commutators and every element has fifth power
identity. Observed labels embed injectively; arbitrary unseen states, arbitrary
stabilizers, multiple orbits and nonregular actions are allowed. This is NOT an
assertion of equal plaintext or equal selector words. It does not require the
canonical numeric labels themselves to be group coordinates.

Use the free three-generator class<=2 exponent-five group of order 5^6.
Represent it by (x0,x1,x2,z01,z02,z12) over F5, with product x+x' and
z_ij+z'_ij+x_i*x'_j. For each observed connected component choose root paths
q_v. A directed generator-j edge u->v imposes the root-stabilizer element
q_u*g_j*q_v^-1. Generate their subgroup H exactly. Distinct labels u,v are
forced equal iff q_u*q_v^-1 belongs to H. If no such collision occurs,
the right action on left cosets H\G constructs a finite extension. A collision
is the falsifier; a surviving extension proves compatibility only.

Inputs: full data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
and data/relations.json, SHA256
909219b9a5f17edf28a90893c2661e98bb680c43492b3b4dccebf5e33a86ae1f.
All 1,036 cells are loaded and lengths checked. Analysis uses exactly
E2[39:71]->E2[74:106], E4[57:90]->E5[58:91],
E4[68:102]->W4[71:105]. Coordinates zero-based/header-inclusive/half-open.
Prefix primary: first floor(2L/3) source pairs in each map (65 total).
Full-window diagnostic: all 99 pairs. No new windows, plaintext or clock fit.
All target data and N76 outcomes have already been exposed; no blind holdout,
new plaintext forecast or discovery significance is claimed.

Before target analysis: 512 associativity/inverse checks, 128 exponent and
central-commutator checks; 16 fresh 25-state nonregular/noncommuting supplied-
action plants, each with full graph and a frozen prefix/suffix edge split;
16 regular supplied-coordinate plants of 100 observed states; 16 negative
cycle fixtures (length 2/3/4/6) and one full 125-state class-three unitriangular
fixture. Gates must all pass or no target analysis is permitted. These are
structural action/embedding checks, not blind cryptographic key recovery.
Include a nonnormal-stabilizer boundary check. Separate checker uses symmetric
coordinates, DFS and independent subgroup closure; it imports no producer.

Controls: 16 seeded global permutations of all 83 raw labels, applied to the
FULL corpus. These preserve all repeats, copies, overlaps and window relations
up to conjugacy; run precisely the same two analyses. They are invariance
controls, NOT statistical alternatives or independent confirmations. No
statistical claim is made. Known compatible/incompatible action fixtures test
sensitivity. No N44 unchanged-edge controls are counted as evidence.

Budget: one exact subgroup closure per component/scope/dataset, at most 15,625
group states; all unordered observed pairs tested. Fixed seeds SHA256 of
N77|20261030|role|index, first eight bytes big-endian. No optimizer, language
fit, native solver, HTTP, old executable dependency, exponent/class variant or
post-evaluation selection. A 120-second wall deadline per analysis returns
UNKNOWN, never exclusion; no result overwrite. Save exact inputs, source/code
hashes, all fixtures, subgroup sizes, all collision pairs and first deterministic
source-grounded membership certificate. Audit damaged certificate and missing
corpus-cell negatives. Add a ledger entry and reviewed ledger-only manifest
update, then run python -B verify.py. Full solving goal remains unfinished
unless an independently meaningful complete solution is actually recovered.

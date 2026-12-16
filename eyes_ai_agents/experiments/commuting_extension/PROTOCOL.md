# N76 — arbitrary finite hidden-carrier commuting extension

## Model, reason and falsifier (before computation)

N01 rejects constant powers of one83cycle; N04 rejects one common conjugate
of AGL(1,83). Neither alone answers whether extra unobserved states permit
commuting actions. Test ONE different, precise question: do three partial
raw-label maps extend to three pairwise commuting permutations on ANY finite
carrier containing distinct embeddings of all83 observed labels? Carrier size,
number of orbits, permutation orders and unseen states are unrestricted. This
is not a complete encryption model and assumes neither plaintext equality nor
that these constant maps arise from the historical cipher. No language/key fit.

Use exactly N01's three relations, zero-based/header-inclusive/half-open:
E2[39:71]->E2[74:106], E4[57:90]->E5[58:91],
E4[68:102]->W4[71:105]. Firstfloor(2L/3) of each is the primary prefix test;
full99 pairedcells are a separate retrospective diagnostic, not repair or
independent forecast. All target data/windows were previously exposed.
Do not add the historical E4/E5 map-change seam or scan other windows.

For each connected observed graph component, assign tree-path exponent
vectors g_v in Z^3. Every edge x--j-->y gives cycle vector g_x+e_j-g_y.
Let H be the integer span of those cycles IN THAT COMPONENT. Commutativity
forces two labels u,v equal if g_u-g_v belongs to H. An exclusion must supply
an exact INTEGER source-edge combination with zero net generator exponents
and boundary e_u-e_v. This is not a modulo83/125 calculation.

If no collisions, the quotient Z^3/H separates observed labels in that
component. Residual finiteness of finitely generated abelian groups permits
a finite quotient still separating this finite set; disjoint component orbits
then supply commuting finite permutations. Thus collision-free is an abstract
finite-extension existence result, NOT an identified key, minimum carrier,
unique action or Noita solution. No finite witness is claimed unless written.
Do NOT combine cycle lattices across separate components: orbit stabilizers
may differ. Failure of this exact model excludes only these fixed map premises.

## Algorithm, budget, controls and recovery check

Standard library only, no native cipher solver/old framework. Producer uses
deterministic BFS trees and exact extended-GCD integer row operations on the
3-column cycle matrix, retaining transformation coefficients. Examine every
unordered vertex pair within each component; retain all forced pairs and the
lexicographically first source-grounded collision certificate. No timeouts or
heuristic exclusion. At most83nodes/99sourceedges/3generators per actual case.
Auditor imports NOproducer; use independent DFS paths, rational rank and gcds
of integer minors for lattice membership; direct source-edge certificate sums.
Check basis/cycle equality, component independence, every collision pair,
scope/source/hash/selection. No nullspace sampling, carrier-size search, fitting
or target-driven coefficient/model changes.

Seed(role,i)=first8SHA256bytes big-endian of N76|2026103076|role|i.
Before target/control computation require all tests below to pass:

* 256 lattice fixtures: m=i%9 integer vectors3, entriesuniform[-5,5];16 test
  vectors uniform[-8,8] each. Cross-check all memberships against the independent
  rank/minor oracle; returned integer combinations must reproduce the vector.
* 128 supplied-group positives: cyclic5/7/25/83, (Z5)^3, Z4xZ6, (Z2)^4 in
  cycling order;3uniformtranslation vectors; shuffled labels; observe all
  states for eveni or max(2,n//2) random states for oddi. Include each restricted
  translation edge whose endpoints are observed. No replacement for sparse,
  disconnected or identity cases. Require NOcollision, and reconstruct every
  observed supplied-group coordinate difference from recovered tree exponents.
  This tests structural recovery, NOTblind historical key recovery.
* 16 canonical-nine-panel1036cell fixtures: fixed public window-coordinate
  constraints with supplied3Z83translations, random position-component offsets
  and random83label bijection. Require all registered edges in both splits
  satisfied and NOcollision; ordinary remaining cells retained. These calibrate
  overlapping-window extraction, not a full cipher, no-double policy or prose.
* 64 bounded finite-carrier oracles: first32 n3 and next32 n4;3partialmaps,
  random planted commuting permutation triple for eveni, random independent
  partial injections for oddi. Each map samples floor(n/2) source states.
  Exhaust all commuting permutation triples on SAME n. Any bounded SAT must
  survive universal test; no bounded solution does NOTexclude larger carriers.
  Record universal-survival/bounded-UNSAT gaps, not false universal failures.
* Eight real mutations: bad source edge, nonzero generator sum, wrong boundary,
  altered basis coefficient, false membership result, merged distinct components,
  bounded-UNSAT promoted to universal exclusion, and missing full corpus cell.

Then evaluate actual plus SAME16 pinned N44 count/context/copy-preserving raw
controls, both prefix and full; same algorithm/allpairs budget, no altered
windows/control fitting. 16 global83label permutations are invariance checks,
not independent statistical controls. Controls/split windows are dependent;
no p-value or positive mechanism signal from exclusions. Maximum34 actual/
control analyses+32global invariance analyses; no extra variants/roots/scans.

## Bindings and stop

data/corpus.json ONLYanalysiscorpus, FULL1036, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
N44 dependencies: results/conditional_gap.json SHA256
45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b;
results/joint_reserve_language.json SHA256
17d152eb9e0fbd85aec1bd332c23eb8690794eee4de29f0434f822061ff8a069.
Record exact protocol/code/input/control/certificate hashes and all failures.
Writers refuse overwrites. Any oracle/source/certificate failure=>INVALID_TEST,
not cipher exclusion. Report theorem premises separately from observations;
finish audit, results, ledger/reviewedmanifest/verify, then reassess full goal.
No HTTP, external-code execution, prior-report rewrite, plaintext fit or N75
retuning. A conditional commutation exclusion is not the puzzle's completion.

Pre-execution generation details: each fixture uses Random(seed(role,i)).
Lattice role='lattice': draw m vectors, then16 queries in that order.
Group role='group': draw3 shifts coordinate-by-coordinate, shuffle all n
coordinate indices to assign raw labels, then sample observed coordinate
indices. Product coordinates use lexicographic itertools.product order; emit
edges by generator then sorted observed coordinate index. Nodes sorted labels.
Overlap role='overlap': draw3increments83, shuffle83coordinate->label array,
then process all1036 (panelorder/cellorder) position roots; choose random83root
offset and propagate constraints with BFS/increasingedgeorder. Remaining cells
are singleton roots; no rejection/resampling. Bounded role='bounded': eveni
chooses uniformly from lexicographically enumerated commuting permutation
triples; oddi draws3 independent uniform permutations; then each generator
samples floor(n/2) source states, emitted in sample order. Global invariances
role='global': shuffled83label array. Controls exactly pinned N44 regeneration.
Preflight counts/statuses, fixture/key/raw hashes and its exact dependencies
are persisted before target computation; standalone final audit rederives all.

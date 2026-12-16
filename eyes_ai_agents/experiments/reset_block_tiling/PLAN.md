# N830: mixed two/four-output cancelling blocks, unknown boundaries

Frozen before full computation/target evaluation. This is a separate derived
family, not a rescue/reinterpretation of N829's rejected two-output framing.
N828 proves many length4 words also cancel all swaps, including crossed/nested
edge orders. Test the broader possibility that every plaintext symbol uses a
length2 OR length4 Naugam input word with net update R^L. Fixed83 cards,D!=0,
fixed D/S/read window and initial neighbour ordering shared across messages;
arbitrary initial deck rotations allowed. No fixed input alphabet size or
dictionary is fitted. No PT word equality or language. D0 outside scope.

Necessary map condition: one fixed83-cycle P sends each card to its D-neighbour.
Each length2 output XY requires P(X)=Y. For a length4 output ABCD with no
adjacent doubles, at least one matching is necessary:
(P(A)=B AND P(C)=D), (P(A)=C AND P(B)=D),
(P(A)=D AND P(B)=C). This must be proved before target fitting, not guessed.

Proof preflight: normalize nonzero D to1 and remove rotations; enumerate ALL
83^4=47458321 four-edge words on the83-cycle. Compare literal identity of the
resulting permutation with the exact two-transposition factorization criterion:
(a=b,c=d) OR(a=d,b=c) OR(a=c,b=d,edges a/b disjoint).
For every identity word without adjacent equal outputs, verify the necessary
three-pairing condition. Independent Python enumerates the union of structural
identity words, physically swaps full decks, verifies counts/conditions; small
cycles also brute-force all edge words. Rotation/label gauge arguments extend
the finite83-cycle check to all nonzero D, any S/window. No graph-hash grouping.

CNF is a NECESSARY relaxation only: P is any fixed-point-free permutation,
proper multiple cycles allowed, so no full83-cycle/physical head-window/dictionary
constraint is fitted. Whole panels are tiled by length2/4 blocks with unknown
positions and matching choices. Allow independently0..3 external prefix and
0..3 suffix cells, but no interior drops. DAG path variables enforce one complete
contiguous tiling between the selected boundaries. All1036 actual cells loaded;
omitted boundaries explicitly decoded. This covers fixed2, fixed4 and mixed
length interpretations with arbitrary macro alphabets, under one common P.

Falsifier: verified UNSAT of this relaxed map/path condition excludes only the
stated cancelling-block family and boundary allowance. SAT gives a permutation/
tiling witness only, not a physical key or plaintext. Stop at that status;
no later cycle/window/phase tuning to force rejection. UNKNOWN/timeouts exclude
nothing. General Naugam and occasional resets remain outside any exclusion.

Preflight CNF versus independent enumeration of every derangement and possible
tiling on120fixed small3/4/5label instances with2..3rows/lengths8..12 and boundary
allowances0/1. Two fresh full physical positive sources830000/1 with37fixed macro
inputs: one length4-only (19crossed/18nested cancelling words), one mixed
(12length2/13crossed/12nested). p83,D33,S8,K41; random common keys; panel external
prefix length index mod4, optional trailing0..3 physical single inputs. Match
all raw lengths. No coverage filtering/resampling. Every completed macro's
literal full-deck net rotation verified. Encode complete supplied P/path/AMO
Boolean extensions and check EVERY clause; these are semantic controls, not
unknown-key recovery or statistical nulls.

Same solver/selection budget on full sources and actual: existing upstream
Kissat4.0.4 binary from N824, default options/default seed, --time=60, --no-binary
DRAT proof output, external90-second guard,1CPU/32GiB container. This is a small
proof-producing constraint test, not a full-key single-worker retry. SAT models
must satisfy every clause and decode to a valid full P/contiguous path. UNSAT
requires DRAT-trim VERIFIED within60s/90wall, plus independent CNF regeneration
and tiny truth checks. If a control fails/incomplete, actual UNRUN. If actual
SAT, leave this family unresolved; no changed model or recovered message claim.

Independent audit checks normalization/proof coverage, exact input/key/code/CNF/
solver/proof/checker hashes, all source physics, all clauses in known extensions,
source and target decoded SAT witnesses or target UNSAT proof, phase/boundary
semantics, terminal status and runtime limits. No forecast from this necessary
condition; full actual data previously exposed. Budget120s per proof preflight,
60s producer construction, plus fixed native/check budgets above.

Sole actual analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates raw zero-based/header-inclusive/half-open, every tile explicit.
Record concise ledger and run baseline verify after terminal audit.

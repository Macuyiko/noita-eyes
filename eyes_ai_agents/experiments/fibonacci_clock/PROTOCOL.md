# N141: exact Fibonacci-mod83 clock necessary screen, arbitrary panel offsets

Frozen2026-11-04 before target evaluation. Motivation: N132cached WAY_FORWARD
mentions Fibonacci-style two-number-primer Gromark alongside progressive clocks.
That is an abstract community lead, not an executable Noita recipe or creator
clue. This is OUR explicit modulus83 subfamily. N27tested only fixed-step clocks;
N62screened all periods<=83 at cap30, not all higher-period recurrences. We will
independently enumerate this recurrence's state cycles before asserting a gap.

Model: q is any shared83symbol permutation; ordinary first cells at t0;
q(c_m[t]) = p_m[t]+beta_m+k[t] mod83, independent arbitrary beta_m per panel,
all p in ONE contiguous residue window of width<=41. The window origin is
absorbed into beta, so set p in0..40; cap41 retained from N27, not tuned here.
Clock k0=a,k1=b,k[t+2]=k[t+1]+k[t]mod83, all6889primers(a,b). It resets to the
same primer at every panel. Unknown plaintext slot/letter identities; no cribs.
Noncontiguous supports, arbitrary output homophones/extra operations/header
semantics and other clock laws remain outside scope.

For fixed primer, per-panel domains D_m[c]=intersection_t([0:41)+k[t])mod83.
The unknown beta_m simply translates ALL q slots in that panel, so emptiness
or impossibility of an injective matching is invariant under beta_m. Test each
panel separately with missing labels having full domains. Any one panel's
empty domain/Hall failure refutes that primer for EVERYq/beta. A primer passing
all panels is only UNKNOWN_FULL_SHARED_KEY: separate panel matchings need not
agree on one q. No fit, support witness called key, or language selection.
Each rejection records panel, label and ALL original t positions for an empty
domain, or a complete Hall subset; independently verify each certificate.

Finite budget: enumerate every6889primer for actual prefix and16globalraw
renamings (seed141100+i), same finite scan, panel order canonical, labels by
decreasing occurrence count then raw label, stop that primer on first failing
panel. No solver/time cap or adaptive parameter/model changes. Controls preserve
all equalities and are exact equivalents, NOT statistical negatives or evidence
for another cipher. No inflation of independent replication count. A surviving
primer is UNKNOWN, never full compatibility or recovered plaintext.

Preflight: enumerate ALL83^2recurrence states into disjoint cycles;32degree5
two-panel cases,16fresh generated/16arbitrary, ALL25primers and120q permutations,
plus all5beta values per panel to check necessity/exact panel matching.32fresh
full-size known-key positives seed141001+i, random sharedq/per-panelbeta/41code
window. Force first positive primer(0,0), others random/no retries/coverage
conditioning. Validate true per-panel slots and full1036code roundtrip, not
blind recovery. Check true primer survives necessary screen. Independent scalar
clock, physical cyclic array, literal domains and each stored rejection.
Reject damaged primer/time/Hall/domain witnesses before claiming exclusion.

Constant-forcing corollary frozen before evaluation: if x[t+2]=x[t+1]+x[t]+e,
then k=x+e obeys homogeneous Fibonacci. Replace beta by beta-e. Thus arbitrary
constant forcing is already covered by arbitrary beta/primers, not an added
post-evaluation model. This does NOT cover general affine coefficient pairs.

Corpus sole actualinput data/corpus.jsonfull1036 SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Constrain688prefix[0:floor(2*n/3));348suffix unused. Coordinates zero-based,
header-inclusive,half-open. Actual data exposed; retrospective finite proof.
Record all input/key/source/protocol/code hashes. No foreign code/old framework.

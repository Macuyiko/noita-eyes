# N188: arbitrary-reserve IV reduction and conservation validation only

Before new computation. Do not enumerate type1+81 next as though N48/N49
had not warned about narrow cycle-by-cycle negatives. N187's fixed-stride
exclusion does not cover arbitrary unequal reserve permutations. N49 validated
ordinary-first general-permutation semantics and N50 failed a120s native
recovery gate; neither establishes a key or resolves this IV/cap30 scope.

Model: common arbitrary83-card deck C, top u. First raw h swaps into top,
identity allowed, NO reserve update. Body selects a non-top rank from one
shared set of<=30, emits/swaps selected/top, then applies one common arbitrary
permutation R of82 reserve positions, leaving top fixed. ALL cycle partitions
allowed; no plaintext/language/crib/known key claim. All operations reversible.

Reduction to validate: attach initial token x to each initial non-u card.
IV transfers h's token to u; each body swap transfers selected token to old
top. Ownership is determined by raw and u, independent of R/C order. Let q(x)
be initial position, G=q^-1 R q, A=q^-1(S). Body t requires G^t(x_u[t]) in A.
G is a permutation on all82 non-u token labels; A size<=30. Conversely supplied
u/G/A can use canonical C=[u]+sorted(other labels), induced physical R and S,
and replay every constrained prefix exactly. Arbitrary order is a gauge, not
an additionally recovered key. Membership M[t,x]=1[G^t(x)in A] obeys
M[t+1,x]=M[t,G(x)] and sum_x M[t,x]=|A| at EVERY time, not justt0.
This is model-conditional conservation, not a ciphertext observation.

Question/falsifier: any failure of token/permutation conjugacy, inverse canonical
replay, recurrence or constant sum stops admission. No fitting is authorized.
Validate all decks/R/supports/IVs/length3 active selector words for degrees2..4;
check membership matrices even with empty support (no nonempty ciphertext then).
All cycle partitions are included, not only canonical rotations.

32 fresh full-size mechanical sources188001..188032: random deck C, arbitrary
random reserve R,30 random distinct active positions, nine original lengths,
random IVs and iid uniform active choices. No rejection or coverage conditioning;
inactive cycles/limited token coverage allowed and reported. For each source
one188101+i global card relabeling transports G/A/u; all original and related
full1036 streams replay. This is supplied-key validation, NOT blind recovery,
decision capability, source-language evidence or new independent replications.

Coordinates zero-based/header-inclusive/half-open. Full corpus data/corpus.json
SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all1036 cells loaded. Future fit split679 full[1:floor(2*n/3)), t=fullpos-1,
348 suffix not used as fitted constraints. All actual data already exposed.
This validation runs no actual/control q/G/support search, SAT call or target
CNF. Only all83 heads' token streams and finite geometry are hash-bound for
later work; no model feasibility/exclusion follows. No control-score experiment.

Independent checker imports no producer/codec/historical framework. Reconstruct
token ownership/literal card moves/induced canonical deck, exact source RNG,
all tiny records and every source original/global cell/membership matrix.
Reject malformed G, token outside non-u domain, extra IV update, damaged
membership conservation and wrong canonical key replay. Record hashes/keys/
coordinate scope in results and ledger. No native runtime/recovery claim.

Next possible use is an independently validated encoding with cardinality
constraints on every membership layer, exploiting conserved sums. That is
UNRUN here; it needs its own frozen source decision gate and process budget.

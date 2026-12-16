# N38 — coordinated independent-set assignment recovery capability

## Why this is a new method, not a repaired N36run

N36's local-swap entropy search fails all known keys. N37certifies that every
selected wrong key is a STRICTlocal maximum even under all3,403natural quotient
swaps; missing anchor swaps do not repair those points. Preserve both records.
N38tests a genuinely coordinated multi-label assignment algorithm on FRESH
plants, keeping the cipher and original entropy objective unchanged. It is
not more N36temperature/seeds/budget, a new support penalty, or a rescued gate.

Model: shared arbitrary83permutation q, previous raw label0reset per panel,
`d_i=q(c_i)-q(previous_raw) mod83`, one distinct nonzero increment for each of
26English letters. Include first symbols. Normalize q0=0,q1=1. No homophony,
header/phase exception, plaintext alignment, language score or letter map.
This remains a hypothesis, not a Noita mechanism or language fact.

## Original objective and exact acceptance

Training uses each synthetic panel's first floor(2*n/3)cells,688total, with
reset edges. Keep N36's S(q)=sum n_d*log(n_d). Compare objective values exactly
by P(q)=prod(n_d**n_d), zero-count factors1. Accept a proposed qONLYif Pstrictly
increases. No temperature, downhill acceptance, tie walk, score reweighting or
support penalty. Keep the original<=26increment validity gate afterward.

No Noita q/translation/language fit is authorized, EVENif capability passes.
Load all1,036canonical symbols only for integrity/shape checks from sole Noita
analysis corpus data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates zero-based/header-inclusive/half-open. All target data were exposed;
synthetic calibration is not an untouched historical holdout or solution proof.

## Coordinated proposal, frozen before implementation

Let W_xybe weighted TRAININGdirected raw-edge counts, including0->first.
Make its undirected adjacency graph: x,yare adjacent if either directed edge
occurs. At each proposal, uniformly shuffle the free raw labels2..82, greedily
take vertices having NOedge to previously chosen vertices, and stop at8or
when the list is exhausted. Do not resample a small block; record its size.
This produces a raw-graph-independent set B, not a claim of maximum size.

Sort Bby raw label, and sort its current occupied positions V={q(b):b inB}.
For each b inBand candidate position v inV, form the EXACTinteger cost

    C[b,v]=prod_(x->b) (n_((v-q(x))mod83)+1)^W_xb
           *prod_(b->y) (n_((q(y)-v)mod83)+1)^W_by.

All neighbors x/yare OUTSIDE Bbecause Bhas no internal raw edge. Thus for a
simultaneous assignment of positions Vto labels B, the product of these costs
is the exact conditional transition weight on affected edges, with current
Laplace-smoothed weights n_d+1. Smoothing1is fixed and used ONLYto construct
the proposal so previously zero increment bins are not forbidden. It is NOT
a change to P(q), a learned hyperparameter or a criterion tuned after evaluation.

Maximize prod_b C[b,assigned(b)]over ALLbijections B->Vby a bitmask assignment
DP. Ties: lexicographically smallest sequence of assigned positions in sorted
Brow order. DPmust be checked against complete small permutation oracles.
The proposal is a CONDITIONAL-WEIGHToptimum, NOTnecessarily the entropy-optimal
block permutation, because increment counts change jointly. Recompute actual
P(q')and accept only strict improvement of the ORIGINALobjective. No claim of
monotonic entropy from the smoothed assignment alone is permitted.

Blocks may move3–8labels together and bypass a single-swap maximum. Neither
N37nor this algebra guarantees an improving block or eventual key recovery.
The method is a restricted coordinated neighborhood, not global optimization.

## Search, reproducibility and hard budget

8restarts x1,000block proposals per plant. Fresh uniform initial
q=[0,1]+permutation(2..82). One PythonRandom(restartseed)stream first draws that
initial permutation, then one free-label shuffle per block. No suffix selection.
Within a restart exact acceptance is strictly monotone, so final qis its best.
Select highest training Pover8restarts, ties earliest. No best-key rescue using
oracle truth.600second safety checked BEFOREeach restart; incomplete fits
UNKNOWN, never exclusions. Preserve all incumbent/restart records.

Maximum8fullfits/64restarts/64,000block proposals. Each block has<=8vertices:
<=256DPstates and<=1024DPtransitions; totals<=16,384,000states and65,536,000
transitions. Record these counts, actual block-size/accepted-move histograms,
initial/final keys/products and full ordered proposal-stream digest. These
proposals cost more than swaps; do NOTcompare proposal counts as equal effort.

Seed2026102838. Plantkeys base+100+i; fit seedbase+500+i; restartseed+1000*r.
No alternative initializers, block sizes, proposal smoothing, acceptance rules,
extra runs or source replacements after evaluation.

## Fresh plants and recovery gate

Use cached N06English-letter source, not a language scorer: Gutenberg1661hash
922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0;
normalized hash3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331.
Eight new disjoint1,036character passages at normalized offsets419000+1200*i,
outside its frequency-training prefix and N34/N36passages. Preflight ALLlengths.
Canonical panel lengths99,103,118,102,137,124,119,120,114. No unavailable-input
replacement or carrier retry. English is only the calibration-language hypothesis.

Per seed, q=[0]+randompermutation(1..82), then26distinct increments from1..82;
encrypt the fixed source with reset0per panel. Known truth never enters search.
Require full83raw-label coverage or UNKNOWN_COVERAGE/no fit, no resampling.
Record prefix coverage/unidentified qlabels rather than silently assuming them.

Require EVERYplant to finish, recover true normalized qEXACTLYon all83labels,
use<=26training increments and give>=90%frozen suffix membership in observed
prefix support. Membership is NOTletter/key accuracy. If any fails, no target,
translation or control optimization. Even if all pass, a separate calibrated
injective translation/informative-control protocol is required before Noita.
Do not arbitrarily assign unseen increment-to-letter entries (N34lesson).

Preregister no-refit oracle diagnosis: true-versus-selected objective products/
nat gaps on both splits, all split histograms/supports, exact qagreement and
actual suffix membership. These are checked only after freezing selected q;
no oracle-based restart/map/source selection. Canonical source/key hashes and
all failures/UNKNOWNs remain recorded.

## Preflight, controls and independent validation

Before full fits:64positive-integer assignment matrices of sizes2..6checked
against allm!permutations, plus16size8matrices;100independent-set graph/key/
assignment fixtures checking conditional-product separability versus full
edge scoring;16deliberate internal-edge negatives rejected.32short complete
block-search trajectories independently replayed, exact acceptance/cache/count
checks and an explicit3x7=21proposal budget fixture. Freeze fixture seed/data
recipes before evaluation; no inference tuning to repair a failed gate.

16global raw-renamings FIXINGreset0per plant, with transformed q/increments:
check literal full mechanical replay, raw equality/copy preservation, code-bin
permutation and exact entropy invariance. These are invariance controls, NOT
statistical nulls, optimizer-trajectory equivariance or positive Noita evidence.
No fitted controls exist in this synthetic-only capability stage.

Independent checker imports no fitter/producer/assignment DP. Separately
implement the assignment solver/replay, regenerate fixed inputs, verify all
proposal-stream digests, raw-independent blocks, exact conditional optima,
acceptance/products/DPbudgets/selection, physical-wheel source/invariance
decoding, frozen suffix/oracle diagnostics and every admission/UNKNOWNdecision.
Replaying the SAMEfrozen streams is verification, not additional selected fits.
Document any coverage limitations if all-step replay cannot be achieved.

Preserve original N36/N37artifacts; record exact input/key/code/resource hashes,
coordinates and outcomes, append ledger and run python -B verify.py. The full
goal remains historical mechanism/key/meaningful9panels/distinguishing replay;
a completed capability test, higher entropy score or local move is not a solution.

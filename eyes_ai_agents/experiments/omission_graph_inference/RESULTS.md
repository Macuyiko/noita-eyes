# Graph-compatible reading inference fails the context-order gate

N301 proved that complete nominal reading pairs must form one Euler trail.
This experiment enforces that global constraint during non-oracle pair inference
and requires a physical order before counting recovery. No actual Eyes fit is
performed because all four synthetic recovery cases fail the frozen gate.

## Pipeline and exposure

Search states are connected, even-degree pair graphs, initialized from random
83-slot rank maps and cyclic card orderings. Swapping two endpoints preserves
degrees; changing two equal endpoints together preserves every degree parity.
Disconnected proposals are rejected. This closed-graph representation can
represent every physical omission key by setting its first card's unused lower
candidate to the last rank-map value. It is not a rejection of N301's valid
open-trail nominal maps; the unused entry is a representation choice.

The language objective remains N299's exact four-gram Viterbi followed by a
monogram KL prior on the selected path. It is not joint KL optimization and
still permits independent choices at occurrences during this first stage.
Four starts x100000 proposals select the highest688-prefix objective, freeze
the pair key and its training-only predicted text, and then run exact context
reconstruction. No other restart is tried if reconstruction fails.

Reconstruction chooses the order and each pair's orientation together. At a
card's placement, all earlier previous-cipher labels select its lower reading;
all later previous-cipher labels select its upper reading. Adjacent cards must
share the required rank-map value, and first ordinary outputs use upper. The
DFS is limited to1million nodes/30seconds. A SAT key would be frozen and used
for physical1036-cell decoding. Admission requires both plants per language to
recover90percent of348 reserve characters with physical decoding, plus complete
searches. A surrogate path or nominal-map witness alone cannot pass.

Four fresh C/F/carrier keys use the EXACT four already exposed N300 plaintexts.
The texts are not new, secret or cross-author; their source books' model-training
and calibration portions remain separated as previously recorded. The new
unknown fitter receives ciphertext, language arrays/alphabet and seed only.
True key/readings/plaintexts are absent from its arguments. Supervisor code
knows truth; no process/human blinding is claimed. English37/Finnish40 scoring
alphabets include digits and spaces and are not Noita alphabet claims.

## Outcome

| Case | Relaxed reserve correct /348 | Physical context reconstruction |
|---|---:|---|
| English0 |34|UNSAT for selected map + predicted prefix;2 nodes|
| English1 |30|UNSAT for selected map + predicted prefix;3 nodes|
| Finnish0 |32|UNSAT for selected map + predicted prefix;5 nodes|
| Finnish1 |83|UNSAT for selected map + predicted prefix;6 nodes|

All16 saved restart-best maps are nominally realizable: they are connected and
even-degree. But none of the four selected predicted prefixes is realizable
with its selected complete pair map and any card order/orientations. Independent
complete searches find the same contradictions in2,3,5,6 states. Their complete
order-prefix trees are retained in check.json. These are exact exclusions ONLY
of those four learned-map/predicted-text conjunctions. They do not reject the
omission family, the actual Eyes, or a text under another map with repaired
unused entries. There are no context-search timeouts in these four cases.

All four fits finish four starts (about11seconds each). Across1,600,000 proposed
steps:536862 skip,749 disconnect,1062389 receive language scoring,174986 accept.
The two proposal types are attempted800783/799217 times. This is optimization
with asymmetric proposals, not a posterior sampler or convergence guarantee.
No comparison with previous methods is cost-matched and no global-optimality or
nonidentifiability conclusion follows. Both languages fail admission; actual
Eyes and matched-control fits remain UNRUN. No extra seed/budget/move variants.

This distinguishes nominal key structure from contextual decoding consistency.
The graph constraint successfully prevents the impossible nominal maps from
N299/N300, but the surrogate language paths still fail physical replay. A further
inference method would need to carry shared-order constraints while selecting
plaintext, rather than expect these frozen relaxed paths to extend afterward.
That is a design implication within the candidate model, not evidence that
Noita uses it or a demonstration that such inference will succeed.

## Verification

Before fits, explicit connected/odd/disconnected graph fixtures and nine tiny
n3..5 context cases compare DFS against brute order/orientation checking,
including impossible-text negatives. All four full-shape physical encoders
roundtrip. A256-proposal native trace is checked independently by BFS graph
conditions, source-Counter/backward-DP objective scoring and every Metropolis
decision/state/best-key transition. Both proposal types occur. The trace contains
NO disconnected proposal; the rejection predicate is covered by explicit
fixtures, but production disconnection rollback is not separately traced.

The final audit validates all16 saved best keys, initial keys, objective scores,
budgets/statistics/selection, all prefix/full relaxed outputs and reserve counts,
source/model/input/key/code/plan/prior hashes, the256 trace, and four independently
exhausted context trees. It constructs16 nominal C/F witnesses using the small
hash-bound N301 helper and verifies them with direct rank formulas. Language
terms are independently counted from source text (2740 English/2593 Finnish
used four-grams). Forward tie replay and dense language-model building are shared
current helpers; backward optimality and scalar Counter scoring are separate
from the optimizer. Not every1.6million proposal is audited. All checks pass.

The sole full data/corpus.json is loaded/hashchecked unchanged; synthetic inputs
are separate explicit calibrations, not substitutions. All1036 shapes/cells,
688train/348reserve, ordinary first cells in this hypothesis. Raw coordinates
are zero-based/header-inclusive/half-open; order-prefix tree indexes are separately
named. All target data were previously exposed. No p-value, blind historical
prediction, actual key/plaintext/language, mechanism or solution is established.

Result SHA-256: `c4ac3902ed5f2a4e7ee44626892074d87bbc31e91c95ca25e1de1bcc589f75d9`.
Checker SHA-256: `0b8b6c1fc8cdf8beb8af8dfcfe109dee40c5ea8d727c833d9cd573c7fe1d22dd`.
Verification: `uv run --no-project --with numpy==2.3.5 --with numba==0.62.1 python -B experiments/omission_graph_inference/check.py`.

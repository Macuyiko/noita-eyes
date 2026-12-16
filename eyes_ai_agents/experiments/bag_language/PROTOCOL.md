# N170: hard bag-valid static homophonic English recovery capability

Frozen before source generation/search. N06 static homophonic language tests
did not constrain without-replacement rounds; N169 found arbitrary prefix pools
but failed prediction. New inference: retain exact bag validity throughout
letter-map language search, with whole-pool letter swaps as coordinated moves.
Neither historical failure changes. No N169 fitted pool/key is inherited as true.

Hypothesis: ONE map F83 -> English26letters, pools are its nonempty inverse
images. Empty letter classes allowed. Each panel/pool has an arbitrary initial
partial round then arbitrary permutations every refill, as N120/N169. All first
cells ordinary; no header alternatives here. q/numeric order/cribs not assumed.
Score is unchanged N06 en_letters order3 interpolated Markov logprob minus
N*KL(monograms||resourcep1), trained on first70% of cached Gutenberg1661.
No bag-likelihood weighting or suffix score enters selection. Bag validity is
hard: each proposed new/expanded pool has some valid prefix initial phase.

Sole actual data/corpus.json all1036 loaded unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Train full[0:floor(2*n/3))688 cells, original suffix348 not fitting input.
All actual data and generic book resource previously exposed; no untouched
historical target. Coordinates zero-based/header-inclusive/half-open.

Two fresh book passages at final20% resource offsets24000/25500, length1036,
no replacement if unavailable. Allocate at leastone of83 raw labels to each
letter, remaining57 greedily by full-passage frequency/(allocated+1), ties
ascending letter; shuffle rawlabels seed170001/170002 and assign pools in
letter order. For each panel each pool: random permutation, initial partial
length uniformly0..L-1, take that prefix; replenish by new uniform permutations
on exhaustion. Actual plaintext selects which pool is drawn. No no-double
rejection, coverage conditioning or source retry. Rawglobalconjugates use
seeds170101/170102. Record generated source key/phases and all hashes.

For each prefix compute N169 exact first partition at cap26 under its original
50000state/200000predicate/10millionquery/120s budget; initializer UNKNOWN closes
gate. This is a data-derived arbitrary starting partition, not supplied true
pool information. Each restart randomly injects those pools into26 letter labels
using PythonRandom(170700+r).8restarts x250000attempts each; NumPy MT seed170900+r.
Same seeds/budgets across original/conjugate, neither key transported into fit.
Per attempt draw kind by uniform:60%single-glyph reassignment,20%two-glyph
assignment swap,20%whole-letter-class swap. Glyphs/letters uniform, distinct
second glyph/letter selected via offset. No-ops count; no extra proposals.
Reassignment needs only expanded destination checked (removal hereditary);
glyph swap checks both resulting classes; whole-class swap preserves validity.
Full LM score recomputed for each valid proposal, no incremental cache. Metropolis
temperature15->0.5 geometrically per restart. Best strict TRAINscore per restart,
then best score/earliest restart, no suffix or true-key choice.600s safety between
restarts; incomplete results UNKNOWN, not success/exclusion. No budget changes.

Before fitting:1024 small random map/stream fixtures compare compiled bag checks
against independent block segmentation; first source256proposal trace checked
independently for all operations, hard constraints, full scalar LM scores,
accept/reject decisions and best state. No recovery tuning on these fixtures.
Generic resource sanity check must beat constant/unigram baselines as N06.

First source ORIGINAL and CONJUGATE fit/freeze BEFORE either truth/suffix is
evaluated. Require BOTH>=90% train and suffix character accuracy plus no frozen
suffix bag violations at smallest valid prefix phase. This is a recovery gate,
not support-membership success; record unobserved glyphs/exact source map matches.
If either fails, second source pair and ALLactual/control fits UNRUN. If first
pair passes, fit/freeze/evaluate second pair identically; ALLfour must pass.
Compare known truth vs selected TRAINscore only after freezing; no rescue refit.

Only after four passes: target and all16 unchanged N44 matched per-panel controls
from N165 inputs, SAMEinitializer/search/selection budgets. Retain complete
outputs, no target rank if any control UNKNOWN. Freeze F and smallest valid
prefix phase per letter/panel before suffix language and bag checks. A credible
lead must generalize, show independently coherent full9panels, and have an
independent mechanical replay; score alone never solves. Label-invariant global
conjugates are invariances, not independent negatives. Matched controls preserve
bothsplit histograms/pinned contexts/equality/nodoubles, not meaningful English.

Independent checker imports no fitter/producer: scalar Counter LM from N06,
literal phase segmentation/source bag draws, first-partition initializer via
N169 independent greedy-path audit, all saved initial/best/final keys and
selection/counters/source/model/key/input/runtime hashes, ALL256trace decisions
and1024fixture answers; three damaged real fitted source artifacts rejected.
It need not replay all2million compiled attempts; this limitation is explicit.
Append concise ledger and baseline verify. No source fetching/game/external code.

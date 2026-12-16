# N36 — q-only increment-entropy recovery capability, not a target fit

## Model and reason for reopening

N24's deterministic-increment mixed-alphabet autokey solver returned UNKNOWN
on every known-compatible full plant. N23's broader two-key language/PTattack
also failed recovery. Preserve both. N36tests a substantively different
q-ONLYhistogram method, not a larger solver timeout, alternate N24hint, more
N23temperatures or reinterpretation of any failed output.

Same ordinary deterministic-increment family for the English-letter case:

    d_i=(q(c_i)-q(c_(i-1)))mod83=s(plaintext_i)

q is a shared83permutation; previous raw label resets to0in each panel; all
first symbols included. s assigns each of26English letters ONEdistinct nonzero
increment. No homophonic variants, phase/header exception, realignment or
plaintext/isomorph equality. English and this cipher remain hypotheses, not
Noita facts. Nonzero increments mechanically forbid adjacent raw doubles.

The unknown alphabet ordering can be affine-normalized to q(0)=0,q(1)=1;
nonzero scaling merely permutes increment labels. Search only these normalized
q. A correct q exposes the character distribution up to substitution. N36
tests structural qrecovery BEFOREany letter/increment translation or target fit.

## Objective, search and explicit budget

Load all1,036canonical Noita symbols unchanged only for shape/integrity checks;
sole analysis corpus data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates zero-based/header-inclusive/half-open. No Noita qsearch is allowed
in this experiment, even if stage1passes; translation needs a separate protocol.

Use each synthetic panel's first floor(2*n/3)cells,688total, including reset
edges0->first. Build the weighted directed raw-edge counts, with counts n_d
for each decoded difference. Maximize

    S(q)=sum_(d=1..82) n_d*log(n_d), with 0*log0=0.

Equivalent to minimizing empirical increment entropy; no language/resource
score, Fmap, semantic crib or suffix information enters selection. This is a
heuristic objective, NOTa likelihood/identification proof or exact support
minimizer. It can favor a wrong key; preregister truth-versus-selected scores
on BOTHsplits after freezing every selected key, with no oracle-based refit.

8restarts x250,000explicit qswaps per plant. Every start is a fresh uniform
permutation of2..82with q0=0,q1=1. Uniformly swap two DISTINCTraw labels from
2..82; preserve the gauge. Temperature10->0.05geometrically per restart.
Use NumPyRandomState/MT19937pre-generated first-label indices, offsets to a
distinct second label, and acceptance uniforms, in that order. Perturbation
types/temperature/initializers will not be retuned after evaluation.

Only edges incident to the two swapped labels change histogram counts. Check
the incremental entropy cache against literal complete decode/count scores.
Retain first strict best per restart; select highest TRAININGscore, ties
earliest restart. Always finish the fixed proposal budget unless600second
safety checked BEFOREa restart is exhausted; incomplete fits UNKNOWN.
Max8fullfits/64restarts/16million proposals. No target/control optimization
or language fitting is authorized; do not treat positive recovery as a solution.

## Fixed plants, recovery gate and oracle diagnosis

Existing N06English-letter Gutenberg1661resource SHA256
922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0;
normalization SHA256
3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331.
Eight disjoint new calibration passages at normalized offsets
302023+75000+5000*i, length1036, outside the first70percent language-training
prefix and outside N34's frozen passages. Preflight all lengths, no replacements.
The normalizer/resource is reused, but no language model enters this objective.

Each seed generates q=[0]+randompermutation(1..82), then26distinct increments
from1..82, then encrypts the fixed passage with reset0per panel. Match canonical
panel lengths exactly. Record every plaintext/raw/source/key hash, actual
prefix/suffix support and full/prefix raw coverage. No carrier retries.
If full raw alphabet coverage is missing, UNKNOWN_COVERAGE/no fit or input
replacement, as in N24's exact83key-recovery scope. Unseen prefix labels must
be explicitly reported; do not silently assume their qpositions identified.

Normalize true qby inverse(q(1))mod83. Require EACHof8plants to complete,
recover true normalized qEXACTLYon all83labels, and put>=90%frozen suffix
differences in its FROZENtraining support. Training support must be<=26for a
structurally admissible deterministic-letter witness. Suffix support membership
is not character accuracy; no language mapping is recovered here. If any gate
fails, stop without Noita/translation/control fits. No new sources/seeds/gate
repairs. Unknown/failure NEVERexcludes the cipher, English or the true key.

After fitting, record exact planted/fitted qagreement, all split code
histograms/entropy scores, true-minus-selected objective gaps, and actual suffix
membership. Oracle truth is used ONLYfor this frozen diagnosis and recovery
gate, not search initialization or selecting a different candidate.

## Preflight, controls and evaluation

Before full fits:64tiny n5graphs with exhaustive normalized qenumeration
(q0=0,q1=1), verify histogram/score and optimizer optimum at the fixed tiny
budget of3restarts x1,000proposals each, same temperature endpoints. Include known-positive walks and explicit self-loop/support-cap
impossibility examples; a heuristic failure remains UNKNOWN, not exclusion.
1,000random accepted/rejected swap-cache comparisons;32short independent
Metropolis replays; explicit3x37=111proposal/restart-count fixture. Any failed
preflight stops capability testing until an implementation defect is documented
and repaired BEFOREevaluation; do not tune inference parameters to pass.

16global raw renamings FIXINGreset0per fixed plant. Transform/canonicalize q
accordingly and verify full mechanical replay, raw equality/copy structure,
modular code relabeling and entropy invariance. These are exact invariance
controls, not statistical nulls/p-values. This synthetic-only gate authorizes
no claim that Noita is distinguished from structure-preserving negatives.
Any eventual target experiment must separately specify informative controls
with matched fitting budgets and explicitly matched prefix/suffix support.

Seed2026102836: plantkeys base+100+i, fits base+500+i, restart seed+1000*r;
tinygraphs base+10000+i, cache fixtures base+20000, shortreplaybase+30000+i,
invariance permutations base+40000+100*i+j. Full target values previously
exposed; these synthetic splits are not an untouched historical holdout.

Independent checker imports no fitter/optimizer: regenerate exact sources and
plants, physical-wheel decode, gauge/invariance proofs, literal histograms and
scalar entropy scores for every restart key, budget/selection/suffix gates and
oracle diagnosis. Record exact code/input/key hashes and failures/UNKNOWNs,
append ledger and run python -B verify.py. The complete solving goal remains
historical mechanism/key/meaningful9panels/distinguishing independent replay,
not completion of this capability experiment.

### Pre-fit implementation details

Starts use PythonRandom(restartseed), independently of the proposal RandomState.
The weighted-edge cache updates only incident edge codes/counts; score is re-summed
from cached bins in ascending1..n-1order using a fixed k*log(k)lookup table, avoiding
cumulative floating-score drift. No objective rounding or change of temperature.
Tiny0is a reset self-loop; tiny1is an explicit20edge complete directed n5walk,
whose support is4under every qand so cannot satisfy cap2. Other tiny0..31cases
are seeded two-panel length12no-double walks;32..63use seeded true qand
cap1..4nonzero increments. Cache/replay fixtures are three seeded no-double
rows of lengths18/19/20; short replay degrees cycle5/7/83. These details are
fixed before preflight/full evaluation and add no inference variant.

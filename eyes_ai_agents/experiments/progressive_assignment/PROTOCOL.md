# N151: coupled progressive support / whole-permutation assignment recovery

Frozen before generation/fitting. Prior N134blindBoolean search failed; N135
supplied-S oracle identified keys; N136independent timing-cover relaxation lost
shared q/base coupling. NEWmethod retains q83bijection and all panel bases in
one objective. Unlike N70freeclock/letter/slot fits, clock is fixed+1 and no
language, letters, supplied support, assumed alignments or old pins are used.
N134/N136failures remain unchanged, not rescued by this separately frozen test.

Model c_m[t]=C[(p_m[t]+beta_m+t)mod83], q=C^-1 arbitrary permutation,
all p in arbitrary unknown S, |S|<=37. All first symbols ordinary, time resets
per panel. Gauge q[0]=0,beta[0]=0; source and selected keys normalized likewise.
Not an established Eyes mechanism. Reversible for supplied C/beta. Compatibility
alone does not recover a historical key or meaningful plaintext.

Fit only688prefixcells [0:floor(2*n/3)); freeze before348suffix. Fit input contains
prefixes/n/cap/seeds only, not source support/keys/code/suffix/plantseed. Full
data/corpus.json1036 loaded only for nine names/lengths/hash; no actual fits,
even on calibrationpass. All actual target data previously exposed.

For EACH fixed support sizeK1..37 run8restarts,32sweeps each. Initialization:
random q fixing0,random bases fixingpanel0,uniform random Ksubset S. Single
fitseed151, RNG draws restart order Kascending/restartascending. Each sweep:
1 exact whole q assignment given S/beta, minimizing prefix out-of-support cells,
via scipy.optimize.linear_sum_assignment on82x82 with q0pinned. Preserve q if
its cost ties optimum; otherwise accept native optimal mapping.
2 panels1..8 ascending, evaluate all83bases exactly, choose minimum; preserve
current base if tied, else smallest residue. This is exact conditional coordinate
optimization, not simultaneous/global optimum.
3 count decoded residues; choose topK counts, ties prefer current-support bins,
then smaller residue. This is exact fixed-cardinality S optimization. No escape,
temperature, additional seeds, adaptive size-grid, truth-guided ranking or refit.
Always32sweeps; retain best state after EVERYstage by (errors,K,q,beta,S)
lexicographic prefix-only order. Save all296restart winners and final-sweep q
input S/beta, optimum assignment cost and resulting q; count all9472assignments,
75776phaseblocks/6289408phase candidates/9472supportblocks percompletefit.
If runtime exceeds300s at sweep boundary, stop UNKNOWN_INCOMPLETE, not exclusion.

Fresh4sources seeds151001..151004, support sizes26,37,26,37. Uniform support
codes except remove code that repeats preceding raw output; no retries/coverage
conditioning. Prepare4global output-renaming conjugacies seed151100+i, transport
and regauge source q/S/codes; betaunchanged. These preserve allrawstructure and
are exact equivalences, not independent statistical negative controls. Same fit
budget/seed for originals/conjugates. Run firstoriginal and itsconjugate, then
stop remaining6fits if either fails. Gate requires EXACT normalized q/beta/S
and ALL348suffixcodes, not high membership, lowprefixerrors or compatible key.
No letters/meaning/targetmodel selection occurs here.

Before fits:32tiny n5/q0pinned cases independently brute-force all24qassignments
for q-block, all5bases for phase, allKsubsets for support; compare every block
cost. Tiny full trajectories checked for monotonicity, not globally recovered
keys. Known source physical wheel replay for all8datasets/full1036 each.
Audit all296savedrestartwinners and final-sweep qinput costs with independent
scalar code and exact Hungarian dual-certificate derivation (no scipy optimizer
in auditor), all phase/support final costs, source RNG/conjugacy/gauges/coverage,
prefix-only selection/frozen suffix keys, plus3damagedkey/cost/input artifacts.
Not all9472intermediate native calls/rejected tie choices/global optimum.
Record exact input/key/code/runtime hashes and incomplete status if any.

Solecorpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
zero-based/header-inclusive/half-open. No source lookup, foreigncode execution,
oldworkspace executable dependency, actualcipher fit or generalfamily exclusion.

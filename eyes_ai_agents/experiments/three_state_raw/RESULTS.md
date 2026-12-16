# Minimal-state construction test, without passage equalities

The unrestricted three-state/37-input model remains **UNKNOWN**. A separate
structural proof excludes at most three states **if** adjacent repeated
ciphertext is universally forbidden by the construction. No plaintext,
language or key has been recovered. The proof does not change the timeout
into a rejection of the unrestricted model.

## Full-corpus feasibility search

The model has three states, a common reset, at most37 inputs, one state
permutation per input, and injective ciphertext readout at each state.
Every canonical symbol, including position0, is ordinary output. There
are no word ties, cribs or input assignments. All1036 cells are fitted.
This differs from the tied four/five-state models in N511/N512.

Search the reduced decoder: each used (state,ciphertext) pair has one exit
state. Its entry/exit bipartite multigraph has maximum degree37. This is an
exact feasibility reduction: proper bipartite edge coloring supplies at
most37 input codes, each a partial state permutation. Pad degree deficits
to a37-regular graph with unused per-state output labels, then remove37
perfect matchings to construct complete permutations and readout tables.
The converse follows from local readout injectivity and input-permutation
injectivity. Thus input-color naming need not be searched.

Each of three cases received120 seconds,16 workers,seed762, no hints or
restarts. Timings include a small native overrun:

|Case|Status|Elapsed seconds|Search began|Branches|Conflicts|
|---|---|---:|---:|---:|---:|
|Physical planted key|SAT|1.790|0.26s|448638|22810|
|Actual corpus|UNKNOWN|120.297|0.30s|3898151|370855|
|Frozen conditional control0|UNKNOWN|120.336|0.33s|97952|20|

Every case passed presolve and started search. The last branch/conflict
statistics are CP-SAT's reported counters, not a sum of every portfolio
worker. Actual/control timeouts provide no separation or exclusion.

The planted example uses all83 output labels, all1036 cells and avoids
observed adjacent doubles by selecting admissible inputs. The source
key was hidden during fitting. The returned complete compatible key is
independently decoded forward and replayed backward through inverse
permutations for all1036 cells. This proves physical compatibility and
checks the reduction; it does not identify the source key or predict
unseen text. No actual/control key was produced.

Control0 is the frozen N759 seed759000 ensemble member, preserving panel
histograms/bigrams/first4/last, repeated4grams, protected literal paths
and the E4/W4 anchor. Its exact content/hash is retained. One control is
descriptive; no significance or randomness/uniformity claim. In particular,
different CP portfolio branch counts are not evidence of cipher structure.

## Separate universal no-double obstruction

This question was declared in NO_DOUBLE_ADDENDUM.md after the general
actual timeout; original models/budgets/results remain unchanged.

For symbol c, let D_c be the states where c is available. A deterministic
decoder has next-state function f_c on D_c. If the construction forbids
adjacent c,c for every valid input pair, each f_c(s) lies outside D_c.
With at most three states, f_c has constant image: a one-state domain has
one argument; a two-state domain leaves only one destination; a full
three-state domain is impossible. Thus every symbol has a fixed exit
class g(c), independent of its entry history.

An observed bigram c,d requires g(c)!=g(d): d is available at g(c), but
cannot be available at its own exit class g(d). Consequently the undirected
ciphertext bigram graph must be three-colorable. These six raw bigrams
form a four-clique and refute that requirement:

|Pair|Observed directed pair|Panel positions|
|---|---|---|
|0,22|22,0|E2[77:79)|
|0,40|0,40|E1[32:34)|
|0,78|78,0|W4[42:44)|
|22,40|40,22|W3[101:103)|
|22,78|22,78|E3[99:101)|
|40,78|40,78|E3[9:11)|

This exact obstruction needs neither common reset, alphabet cap37,
reversible input updates nor passage equalities. It DOES require a
deterministic next state from (current state,ciphertext) and universal
avoidance of adjacent identical outputs. It is not an unconditional
state-count bound from the observed zero doubles. Plaintext restrictions,
an exceptional marker, additional hidden memory, or lack of local
decodability can change the scope.

Independent enumeration of all nonempty partial functions with the
no-double property finds0,2,9,40 possibilities for1,2,3,4 states. All
three-state cases have constant image. At four states, a symbol available
at states0,1 can exit respectively to states2,3: the key lemma no longer
applies. This is a boundary example, not a complete four-state Eyes key.

The obstruction is also present in this bigram-preserving control. It
tests a construction's possibility, not something unique to the Eyes.
There is no automatic four-state solver extension in this experiment.

## Evidence and limitations

Producer inputs and code hashes are in result.json/no_double.json; exact
source key, candidate key and input hashes retained. The independent
checker imports neither producer nor OR-Tools. It verifies physical keys,
inverse replay, input identity, control histogram/bigram preservation,
all six raw clique edges and a differently enumerated partial-function
lemma. Both audits PASS. No native infeasibility claim or proof tree.

Full sole data/corpus.json unchanged. All data previously exposed; this
is full-corpus feasibility, not a holdout/predictive test. Coordinates
zero-based/header-inclusive/half-open. No old-workspace dependency.

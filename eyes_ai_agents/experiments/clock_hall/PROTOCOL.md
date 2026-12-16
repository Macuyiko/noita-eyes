# N61 — two-anchor Hall certificates for the unchanged shared clock family

## Exact family and new question

Keep N30/N31/N32's EXACTfamily: ONEarbitrary bijection qof83raw labels onto
Z83, arbitrary shared synchronousK[t], (q(c_m[t])+K[t])mod83in[0:30), all first
symbols ordinary. No per-panel phase, alignment, noncontiguous carrier support,
plaintext equality, language or changed alphabet cap. N30degree max55does not
exclude cap30. N31budget defect and N32failed prediction gate remain unchanged.

New exact necessary constraints, not a longer SAT/local search:
Build the co-column graph on the688prefix cells. Every edge has circular
distance<=29. Each closed neighborhood N[u]maps within the radius29ball at q(u).
For candidate displacementdof u,v, their COMMONclosed-neighborhood labels need
distinct positions in B(0,29)intersectionB(d,29). If the intersection has fewer
slots than |N[u]intersectionN[v]|, that displacement is impossible. Also reject
degree>58or any edge displacement exceeding29. Retain all remaining displacements
as D[u,v], symmetric under reflection, with D[u,u]={0}.

Choose root by largest graph degree, numeric tie. Pin q(root)=0and for each other
labelv(numeric order) test geodesic distance d=1..41(ascending). Rotation and
reflection are exact structural symmetries: a valid key with negative q(v)can
be reflected for THATindependent test. Never combine the positive orientations
of different vinto one purported key. Cases disallowed by D[root,v]are exact
STATIC_REJECT, not matching calls.

For each remaining case, variablexhas domain
    D[root,x] intersection (d+D[v,x]) mod83.
Additionally, every training column containing BOTHanchors must fit a30window
covering0andd. Intersect each label in such columns with the UNIONof all30windows
covering those anchors. Single-anchor column projections are already implied
by the edge constraints. Columns with neither anchor are otherwise ignored.
Require ALL83variables, even unobserved labels, to take DISTINCTpositions.

Run exact finite bipartite matching. Feasible result is only a witness for this
RELAXATION; remaining pair/column constraints are not necessarily satisfied.
On failure retain a Hall set Swith |union_(x in S)domain(x)|<|S|. If ALL41distances
for some vfail via static bounds/Hall certificates, the original bounded family
is excluded. Stop at first such v. If every vhas some surviving relaxation,
UNKNOWN_SURVIVES_HALL, not compatible or recovered. One pass only: no iterative
refinement, other root or post-outcome anchor expansion.

## Falsifier, budgets and audit evidence

Falsifier for implementation: any supplied positive key loses its transported
true folded-distance assignment, any certificate invalid, or tiny exclusion
disagrees with an exhaustive full q/phase oracle =>INVALID_TEST/no actual test.
A target exclusion requires a verified complete distance-cover certificate,
not timeout, search cost or UNKNOWN. Common-neighborhood conditions are necessary
only; do not infer a full key/language from matching witnesses.

Hard cap4000MATCHINGcalls PERdataset, checked before each call (at most3362cases
by construction at n83). Static bounds do not consume matching calls but all
cases are recorded. A reached cap is UNKNOWN_BUDGETunless an already completed
anchor certificate proves exclusion. Matched datasets use identical root/case/
selection budgets. No native solver, wall/conflict-limit claim, optimization,
resource text, source/letter fit or new Internet acquisition. Every finite
augmenting-path matching terminates; record actual call/edge-visit counts.

Before target/control tests:
1.64n5tiny fixtures. i0triangle rowsA[0,1,2],B[1,2,0],L2 (known impossible but
  N30degree survives). i1..31Random(seed('tiny',i)), cap1+i%2,2rows length7uniform
  labels0..4. i32..63same RNGdraw q=sample5,Klength7uniform0..4then2rows of
  plaintext positions uniform0..cap-1. Exhaust ALL5!qand literal phase options
  per column, retain oraclewitness/UNSAT. Compare every certificate/true witness;
  surviving impossible fixtures remain UNKNOWN, no recovery claim.
2.128arbitrary tiny domain matrices n=2+i%6, RNGseed('matching',i), each edge
  included independently with probability1/2; compare matching feasibility
  against ALLn!assignments and independently validate matching/Hall witnesses.
3.32fresh full1036cell positive streams, sameL30model. Random(seed('positive',i))
  draw q=sample83,K[0]=randrange83, then jumps uniform30..53for max137columns;
  plaintext positions in panel order uniform0..29. These guarantee no doubles.
  No coverage/key/carrier replacements. Retain supplied keys, all raw/plaintext/
  keystream hashes and true-gauge checks. Require no false exclusion and every
  true folded-distance candidate to preserve the known q. This is proof-test
  calibration, NOTunknown-key recovery; a surviving graph excludes nothing.
4.Budget fixtures: empty co-column graph rowsA[0],B[0], n5,L2with limits0/1/7/8;
  first3UNKNOWN_BUDGET,8UNKNOWN_SURVIVES_HALL. Bad Hall/matching witnesses, omitted
  variables, wrong reflection, false full-key claim and wrong input hash reject.
5.16global label conjugations of positive0: transport q, preserve all ciphertext
  equalities/lengths/no-doubles. Check the transported true gauge in necessary
  domains; these are invariances, not independent null evidence.

Then test canonical corpus and SAME16N44named-count/context/equality-preserving
controls, each at4000calls. Controls preserve panel/split histograms, all534N15
pinned values and within-panel equality patterns; use original N44seeds, no
resampling. No significance/positive-cipher claim if controls behave alike.
No suffix values may choose constraints or roots; all1036loaded for integrity,
only floor(2n/3)perpanel688cells analyzed.348suffix reserved but historically
exposed, not used for key/letter prediction or a genuinely unseen holdout.

Seed(role,i)=first4SHA256bytes big-endian of N61|2026102961|role|i masked31bits.
Use dataset gzipJSONtranscripts with EVERYstatic/matching case, SATrelaxation
assignment or Hall certificate and counters; producer/checker refuse overwrite.
Independent checker imports no producer: set-based source-column graph, literal
phase/window projections, separate complete tiny oracle, every SATassignment/
Hall set, all exclusion-distance coverage, true-key gauges, counters/budgets/
controls/source/code/corpus/key hashes. No matching optimizer need be replayed
when literal witnesses/certificates suffice. No unknown-key/plaintext inference.

Sole analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
all positions zero-based/header-inclusive/half-open. Exact result/code/input/key
hashes recorded. No old workspace executable dependency. Add concise ledger
entry/review ledger-only manifest/run python -B verify.py. Full actual mechanism,
key, meaningful all-nine plaintext and independent distinguishing validation
remain required; no necessary-bound task substitutes for that objective.

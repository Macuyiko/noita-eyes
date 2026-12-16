# N49 — validate full arbitrary-reserve formulation before solver selection

## Model and falsifier

Shared unknown83card reset/top H, choose nonzero selector from a common set S
of size<=26, swap with top, emit, then apply a common arbitrary reserve
permutation R fixing output0. Ordinary first cells; no extra update, header
exception, panel-specific dictionary or supplied plaintext equality. All reserve
cycle partitions are allowed. This remains a hypothesis, not Noita fact.

For fixed H, derive token ownership from raw outputs. Initial reserve ordering
q can be absorbed into F=q^-1 R q and A=q^-1(S). The proposed EXACT condition
is F^t(b)inA for every observed token b/time t, F bijective on non-H tokens,
|A|<=cap. A solution should reconstruct a complete physical key for all
CONSTRAINED cells via canonical initial `[H]+sorted(non-H labels)`. Test both
directions; any physical/membership/CNF discrepancy fails validation.

This is a reformulation/encoding-validation experiment, NOT a search for an
unknown full-sized key. No SAT backend, target model build/fit, suffix selection,
language or recovered Noita text is authorized. N31 tested a DIFFERENT shared-
keystream family; preserve its INVALID_TEST and original budget defect.

## Frozen encoding

Let labels be sorted non-H tokens, m=n-1, T=max_panel_length-1.
P[b,j]one-hot means F(b)=j. Variable IDs row-major1..m*m.
C[t,b]means F^t(b)inA, IDs m*m+1+t*m+b for0<=t<=T.
Exactly-one P rows then columns, in increasing order: one positive long clause
followed by all increasing pairwise negative binary clauses for each row/column.
For each t=0..T-1,b,j increasing emit these recurrence clauses in order:

```text
[-P[b,j],-C[t+1,b], C[t,j]]
[-P[b,j], C[t+1,b],-C[t,j]]
```

At-most-cap on C[0] uses a deterministic threshold network D[i,k], for
0<=i<=m,0<=k<=cap+1, allocated row-major after P/C. D[i,k]means at least k
of the first i input bits. Emit all D[i,0]positive units, then D[0,k]negative
units for k>=1, then for i=1..m,k=1..cap+1 define y=D[i,k],a=D[i-1,k],
x=C[0,i-1],b=D[i-1,k-1] by four clauses:

```text
[-a,y], [-x,-b,y], [-y,a,x], [-y,a,b]
```

Finally emit [-D[m,cap+1]]. Then emit observed C[t,b]units in input panel/
cell order, keeping duplicates. All input panels reset t=0. Reject a proposed
H equal to a first output with its source coordinate; no selector0 exception.

Stream clauses without storing large CNFs. CNF hash convention: exact DIMACS
header `p cnf <vars> <clauses>\n`, then each ordered clause as decimal literals
separated by single spaces followed by ` 0\n` (empty clause `0\n`). Record exact
variable/clause/literal/byte counts and SHA256, including counter auxiliaries.
No numeric symmetry restriction or old ciphertext alignment is added.

## Fixed work and recovery/evaluation boundary

SHA256 seed namespace N49|2026102849|role|i|H, first four digest bytes big-endian,
masked to31bits. No resampling/replacement. All corpora below are explicitly
synthetic validation fixtures, never substituted for Noita's analysis corpus.

1.64degree5corpora from one Random(seed('tiny',0))stream: first32random initial
   decks/random reserve permutation fixing0/two active nonzero ranks/three12cell
   uniform input panels, in that RNG order; last32arbitrary no-double panels of
   that shape, first uniform0..4,later chosen excluding the predecessor.
   For EVERY H, exhaust all4!F permutations. Compute minimum required A by
   literal token powers, reconstruct canonical physical deck/base/selectors,
   and replay every cell. Compare against ALL4!initial reserve orders ×4!R
   bases under H, physically decoding and collecting minimum selector support.
   Include forbidden-zero failures. Histograms of support cardinality must agree
   after the24-fold q gauge multiplicity, not just one feasible answer.
2.On these tiny corpora, for every admitted H/F and ALL16A subsets (including
   over-cap negatives), build C/D deterministically and verify EVERY CNF clause.
   CNF satisfaction must equal physical selector support<=cap AND support subset
   A, cap2. Validate P/C semantics independently; no solver or supplied hint.
3.Exhaust all P Boolean matrices and C Boolean tables for m2/T2 and m3/T1,
   at every cap0..m. Compare CNF truth against literal permutation/recurrence/
   cap/observation semantics with observations (t,b)={(0,0),(T,m-1)}. Assign D
   via independent prefix counts. Separately exhaust16truth rows of the local
   y<->a OR(x AND b)gate and verify threshold-network unit propagation fixes
   ALL auxiliaries for every initial input bitmask/cap. Invalid P/C/counter/
   missing-occurrence or wrong-physical-key negatives must be rejected.
4.16fresh full-size known-positive plants, Random(seed('positive',i)): random
   initial83deck; random permutation of reserve positions1..82,top0fixed;
   26distinct active nonzero ranks; canonical nine lengths, uniform selector
   inputs. Check initial/selector pair hashes against N41/N42/N44/N45/N46/N47/N48
   and each other BEFORE key checks. Actual full key hash also binds R.
   Validate all supplied physical keys and q->F/A->canonical-key roundtrips on
   all1036cells and688prefix cells. Stream/verify/hash the full prefix CNF for
   EACH true assignment. Record all work; no unknown-key fitting is attempted.
   This is supplied-key model/encoding validation, NOT recovery or prediction.
5.16global raw-label renamings of first full plant, Random(seed('rename',i)):
   transport H/F/A and occurrence identities; reconstruct canonical physical key
   and verify all1036outputs. These are exact invariances, not statistical nulls
   or independent Noita replications. No full CNF rebuild is needed for them.
6.Load ALL1036canonical analysis symbols solely from data/corpus.json, SHA256
   6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
   Verify lengths/688prefix/348suffix counts and regenerate the unchanged16N44
   context/count/equality/copy/no-double controls for integrity ONLY. Do not
   derive target F, construct target CNF or fit/select target/control keys.

Hard finite work:64*5*24membership F cases;64*5*24*24physical geometry keys;
at most64*5*24*16tiny A assignments; Boolean primary assignments3*2^4*2^6+
4*2^9*2^6=134144;16full supplied-key CNF streams;16full relabeling checks.
Direct first-selector0rejections reduce actual work and are logged. No runtime
or conflict budget is implied: no native search runs. Code defects/failures
are preserved and must not become exclusions. No heuristic gate retuning.

## Independent audit, checklist and next authorization

Checker imports no producer/CNF builder. Use position-table physical updates,
inverse token attachment, literal permutation powers, independent canonical
conjugation and separately rebuilt clause/variable layout. Reconstruct every
source/RNG/key/CNF digest, counter, exhaustive case and negative. Verify local
gate truth plus uniquely forced auxiliary values, not just a favorable CNF
assignment. Validate all planned work and explicit zero target/control fits.

Retain original outputs, exact corpus/input/key/base/code/protocol hashes and
zero-based/header-inclusive/half-open coordinates. Append scoped ledger and
reviewed ledger-only manifest hash, run python -B verify.py.

Success here authorizes ONLY designing a separately frozen search/proof method
with demonstrably enforced limits and fresh full-size recovery/compatibility
gates before any Noita fitting. It does not establish a usable runtime solver,
historical mechanism/key, meaningful nine-panel text or distinguishing solution
validation. Those remain the unchanged active full-goal deliverables.

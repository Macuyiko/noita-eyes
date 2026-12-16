# N169: direct coupled shuffle-bag partition feasibility

Frozen before input generation/search. Reopen N120's unresolved exact family
using a different question/algorithm: search directly for ONE full partition,
not exhaustive enumeration of every individually valid pool followed by a dual.
N120's incomplete enumeration remains UNKNOWN and is not relabelled success.

Hypothesis: 83 raw labels are partitioned into <=30 nonempty static pools.
Each pool is drawn without replacement, refilled on exhaustion, with arbitrary
order each round; each panel/pool may begin in an arbitrary partial round.
No letter mapping, language or plaintext alignment assumed. Singleton pools
allowed; all pool sizes allowed. A pool is valid iff its projected panel stream
can be segmented into one initial partial block of length t in0..L-1 followed
by blocks of length L (last may be partial), with no block containing a duplicate.
Validity is hereditary under removing labels, enabling exact partition DFS.

Actual sole corpus data/corpus.json, all1036 loaded, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Two separately named policies: h0 all first cells included, search full
[0:floor(2*n/3))688; h1 one first cell external, search full[1:floor(2*n/3))679.
Suffix is original348 cells in both; all actual data previously exposed.

Exact search stores disjoint pools and remaining raw labels. Pair-incompatibility
prechecks are safe necessary conditions. At each node select remaining label
with fewest valid existing pool additions, tie by descending pair-incompatibility
degree then raw label. Branch over EVERY valid existing pool (largest pool first,
creation-index tie), then ONE new singleton pool if fewer than30. New pools are
unlabelled: first-creation order removes only pool-name symmetry. Cache pool
validity; no plaintext/phase/suffix information enters search. Complete UNSAT
tree must independently cover every allowed branch; SAT requires an explicit
partition checked literally. Partial trees/UNKNOWN never exclude the family.

Per case:50000visited states,200000NEW non-singleton pool predicates (including
fixed3403pair prechecks),10million total predicate queries,120s monotonic safety
between nodes. Same fitting/selection budget across all main cases. Stop at
first found partition; no optimization of number of pools, language or suffix.
No retries, cap increases, alternative partitions or suffix-based selection.

Freeze found partition and, for each panel/pool, the SMALLEST valid prefix
initial partial length t before suffix evaluation. Evaluate suffix streaming
under this same phase: report first duplicate within a block and all projected
suffix draws. Failed phase rejects only this frozen partition/phase witness,
not every possible phase or the model. This predicts bag consistency only,
not ciphertext identity, unknown letters, or meaningful plaintext.

Recovery/soundness checks:32 new n<=6 tiny row collections, exhaustive ALL set
partitions compared for cap1..3, plus explicit UNSAT and ambiguous fixtures.
Independent brute partition oracle and phase predicate before actual fitting.
Fresh full-length mechanics sources seeds169001..169004, K26/30 for each h0/h1;
shuffle83 labels, partition via26/30 nonempty groups by cyclic assignment of
the shuffled list, per-panel arbitrary partial initial round (random prefix of
a random pool permutation), then independent random permutation every refill.
Choose pool classes uniformly; no no-double rejection, resampling or coverage
conditioning. Header h1 is a fresh unrelated raw value. All supplied sources
must replay exactly; all FOUR prefix searches must return checked SAT before
actual fitting. A returned alternative partition is compatibility only; record
exact pool-set recovery and frozen suffix results, no blind key-recovery claim.
UNKNOWN or false UNSAT closes actual/control gate, not a model exclusion.

Actual/control cases run h0 then h1, within each [target,global,matched]. Global
raw relabelling seed169100 preserves this label-invariant model exactly, not an
independent negative/pvalue. Matched uses unchanged N165-prepared N44control0,
whose per-panel bijections preserve bothsplit histograms/equality patterns,
pinned contexts and no doubles; it breaks shared raw-label meaning across
panels. Same budgets, no significance claim from two controls. No statistical
replication from overlapping windows. Actual/control fits all run if gate passes,
regardless of target's result; no post-hoc count/rank objective.

Independent checker imports no solver/producer. Reconstruct source RNG and
physical bag draws, corpus/controls, all tiny exhaustive answers; validate
every closed proof node/remaining sets/partition transitions/branch coverage;
verify SAT witness and frozen phase/suffix checks, all hashes/budgets, and three
damaged actual artifacts (pool coverage/phase/branch or status). If gate closes,
use first source artifact for negatives and report no actual evidence. Exact
code/input/key hashes, coordinates, ledger entry and baseline verify afterward.
No full-data refit, letter recovery, external code/game execution or HTTP.

# One explicit opening crib, not recovered plaintext

N06's unconstrained static homophonic model found no plaintext; it did not
exclude the family. Revisit with ONE explicit hypothesis: every panel starts
with plaintext "the", under one fixed raw83symbol->English letter map.
All nine distinct full[0] values are pinned to t;66->h;5->e. These11 mapping
assignments and the shared first-word assumption are supplied CRIB hypotheses,
not ciphertext observations or recovered letters. No other opening is tried.

Preliminary conditional check: the first-symbol label set occurs93 times in
the full1036 corpus and has only three two-cell runs, no triples. Thus merging
it into t creates no immediate long-run objection. This does not support the
crib probabilistically or identify any first symbol as text rather than metadata.

Use the SMALL CURRENT N06 engine/language-resource code by pinned read-only
dependency, not the old workspace or large archived framework. Change annealing
only to initialize/hold pinned mappings and draw mutation positions from72free
labels. Original English-letter Markov3 minus monogramKL objective unchanged.
8x250000 proposals,15->0.5 exponential temperature,80percent reassignment/
20percent two-label swap, same source implementation. Fit full panel prefixes
[0:floor(2*n/3)] total688; freeze training-selected key before348suffix cells.
Everything actual/resource was previously exposed; retrospective, not blind.
Limit60s per fit checked between restarts; UNKNOWN on timeout, no extra seeds.

Two fresh planted keys, seeds224001/224002, from disjoint resource-final20percent
windows. Match full nine-panel lengths; replace first3plain chars of each with
the BEFORE encoding, explicitly synthetic source modification. Give t exactly
the9pinned header labels; every other letter at least2homophones, including
protected h/e labels. Allocate rest by fixed resource unigram weighting, avoid
adjacent identical raw symbols. The worker knows only the same crib, not keys.
Both frozen suffix recoveries must reach98percent; otherwise actual/control UNRUN.

One non-invariant control: preserve all pinned-value cells, every occurrence of
every repeated RAW4gram, and every registered data/relations.json window as
locked positions. Within each panel's training/suffix strata, perform2000seeded
random swaps of unlocked positions, rejecting any introduced adjacent identical
values. This retains full per-panel/stratum histograms, existing literal runs
of length>=4 and registered isomorphs/crib contexts. It does not preserve every
unregistered higher-order pattern or equality distance; no pvalue is claimed.
Use identical fitting budget; require>=40changed cells before fitting control.
Global label renaming alone would be a degenerate negative control for this
static-map model and is explicitly NOT used. Preliminary lock count leaves578
movable cells; lock policy was not tuned after language fitting.

Budget: two recovery fits then one actual+one control fit if gate passes. Falsifier
for a useful lead: no coherent complete text outside forced opening despite
the crib. Heuristic failure is NOT an exclusion of homophony/English/first-word
roles. No extra cribs, languages, objectives or budget extensions afterward.
Record corpus/source/dependency/input/key/code hashes and canonical zero-based
header-inclusive half-open coordinates; audit full maps, constraints, objective,
suffixes and controls independently. Add concise ledger; verify baseline.

# N153: fresh joint q/offset recovery failed

The distinct joint-update method fails its first fresh recovery pair. Both
workers complete their frozen budgets; six later fits remain unrun and no
actual Eyes fit occurs. N151failure and N152diagnostic remain unchanged.

| Case | Prefix violations /688 | Selected /true support | Correct suffix codes /348 | Exact key |
|---|---:|---:|---:|---|
| Original |86|36/26|9|No|
| Equivalent renamed case |95|37/26|6|No|

These sources differ from N151, so numerical error differences are not a causal
benchmark. Their known planted keys fit all prefix cells with zero violations.
All eight prepared datasets cover all83labels in their prefixes; missing labels
do not explain this failure. The selected ordering matches3/83and1/83true
coordinates, including the forced anchor. Both offset lists match only the
forced reference-panel offset. Membership in a wide support is not code accuracy.

Each update exhaustively enumerates83offsets for one panel and solves the whole
qpermutation for each, then optimizes fixed-size support. All support sizes1..37
receive2restarts/4cycles over8panels. Total393088native ordering assignments,
4736joint blocks and4736support blocks, in75.7086483/75.0912801fitting seconds.
No600s safety bound was reached. Fit input contained prefixes and budgets only,
not source support/keys/plantseed/codes/suffix or letter hypotheses.

Both selected states are now joint-block fixed points: every input/output in
the last full cycle is unchanged. Original selected cycle errors are
108,97,86,86; conjugate95,95,95,95. Independent complete alternative-assignment
certificates on that cycle prove no whole-q/one-beta change can improve them at
fixed support, and top-count support updates are optimal at fixed q/beta/size.
This is stronger than N151's separate-q/beta fixed-point result, yet the planted
keys remain better. More iterations of this unchanged update will preserve
these states. It is not a joint global optimum or a general recovery impossibility.
Further inference would need additional coordinated variables, a distinct
objective or independent identifying information, not these fixed points as keys.

The independent no-native-optimizer auditor checks all148saved restart winners,
1184selected last-cycle assignment optima and all1328alternative assignment
optima on the two prefix-selected final cycles (16890688dual inequalities).
It regenerates source RNG/physical mechanics/conjugacy/gauges,8288physical cells,
3840tiny exhaustive q/phase cases and support updates, prefix-only selection,
frozen suffix decoding and three damaged key/cost/input artifacts. Not every
393088native alternative call or intermediate state is replayed. Local blocks
are exact; the method is not an exact solver for allq/allbeta/S jointly.

The renamed dataset preserves all raw structure; it is an equivalent calibration
case, not an independent statistical negative or additional independent source.
No pvalue/language/meaning/cipher exclusion follows. Runtime NumPy2.5.4/SciPy1.18.1;
exact protocol/input/key/code/certificate hashes in sources/fit/audit JSON.

Sole actual corpusdata/corpus.json/full1036 unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only its complete names/lengths/hash are used for calibration. Positions are
zero-based/header-inclusive/half-open; prefix[0:floor(2*n/3)),suffix[cut:n).
Actual corpus previously exposed; no unseen actual prediction, historical key,
plaintext, language or solution is established.

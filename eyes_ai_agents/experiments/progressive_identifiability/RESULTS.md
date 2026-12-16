# N135: supplied support uniquely identifies the eight prepared keys

2026-11-04. Under the N134 fixed+1 progressive model, supplying the TRUE
normalized plaintext-code support S makes q and all panel offsets uniquely
determined by the688-cell prefixes in all eight prepared synthetic cases.
All eight recovered keys equal their supplied source keys and predict all348
suffix codes exactly. Six cases close at the root; plant1 requires10 nodes
and conjugate1 requires15. All eight searches together visit31 nodes and
85508 matching edges, far below each frozen10000-node/5000000-edge budget.
No budget extension, retry, native optimizer, hints or actual Eyes fit occurred.

This is an ORACLE identifiability diagnostic on previously exposed synthetic
datasets, NOT blind recovery. The search receives the exact true residue set,
including its normalization, but does not receive q, beta, source code sequence
or suffix cells. Source truth is compared only after the search. The source
sets were chosen at random in N134; they are not hypothesized Eyes alphabets.
The prior failed N134 blind gate remains unchanged. Neither run identifies
the actual Noita mechanism, language, support or meaningful plaintext.

For fixed S, every repeated output label c in panel m yields the exact relation
q[c]-beta[m] in intersection_t(S+t). Arc consistency of those difference
relations plus AllDifferent and bipartite perfect matching propagates most
variables immediately. Branching the remaining bases exhausts the finite
tree. At fully fixed bases, forbidding each matched edge checks whether any
second output permutation exists. No ambiguous complete key was found.
Global output-renaming conjugacies preserve the problem; their four successes
are invariance checks on the same four originals, not independent samples or
statistical negatives. No statistical significance or population success rate
is inferred from these eight runs.

Independent check.py imports no producer and no external package. It checks
all31 search-tree nodes with literal occurrence-by-occurrence difference
relations rather than the producer's aggregated intersection tables. It
verifies every branch is exhaustive, every rejected node actually inconsistent,
and each surviving matching has no alternating cycle (hence is unique).
It verifies all8288 original/conjugate output code cells and3840 exhaustive
tiny gauged q/base assignments over32 cases. Three damaged tree/key/domain
certificates are rejected. Preflight additionally checks an explicitly ambiguous
case and zero-node/zero-matching-edge limits returning UNKNOWN. The independent
checker verifies the stored zero-limit statuses; it does not rerun producer
budget accounting. Full native search is not involved here.

Audit status PASS_EIGHT_SUPPLIED_SUPPORT_UNIQUENESS_CERTIFICATES. Exact input,
support, producer, protocol, report and checker hashes are in report.json,
per-case results and audit.json. No imported historical framework/foreign code.
Commands: uv run --no-project python -X utf8 -B
experiments/progressive_identifiability/run.py and check.py.

Sole actual corpus remains data/corpus.json, hash
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Full1036 panel shapes,688 prefix348 suffix. Positions zero-based,
header-inclusive, half-open; first symbols ordinary in this hypothesis.
Actual data were previously exposed and no actual ciphertext was fitted.

This changes the next action: for these examples, full-key ambiguity does not
remain once S is supplied. A support-focused inference method can therefore
use this exact solver as a conditional completion/checking stage. Finding an
unknown S is still uncalibrated and may remain hard; this experiment does not
show it easier than joint inference or prove that S is the sole obstacle.
Any such method needs a new frozen blind recovery experiment before actual
Eyes fits; supplied-S success must never be presented as blind recovery.

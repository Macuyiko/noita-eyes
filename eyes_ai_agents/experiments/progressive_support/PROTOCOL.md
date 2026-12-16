# N136: blind support projection and conditional completion

Frozen 2026-11-04 before source generation/fitting. Hypothesis unchanged:
c_m[t]=C[(p_m[t]+beta_m+t) mod83], arbitrary permutation C and panel offsets,
all plaintext codes in one unknown arbitrary S of size<=37, ordinary first
symbols, reset index0. Gauge q[0]=0,beta[0]=0. No supplied plaintext/key pins.

Method: repeated raw c at times T within a panel requires a translate of
{-t mod83:t in T} inside S. Canonicalize each timing set under all cyclic
translations, discard singletons and duplicate patterns. These are necessary
conditions ONLY: different labels/panels may choose inconsistent translations.
Boolean support83bits and an OR of83 possible translation witnesses per pattern;
each witness implies all translated support bits. Minimize |S|, cap37. Break
translation symmetry only by S[0]=1. This does not force the true normalized S.

Initialize with8 deterministic greedy covers (seed136, largest patterns first,
random ties; each chooses a shift with minimal added residues, ties ascending).
Delete removable residues greedily in ascending order until stable. Choose
smallest cover, lexicographic tie. If within cap, hint all support/witness bits
using that cover; this is data-derived, NOT true-support information. Native
CP-SAT9.15.6755, one worker, seed136,60 seconds, no conflict/deterministic cap.
Parent120 seconds; no retry/time/seed or objective retuning. Best incumbent only,
or UNKNOWN if absent. A support smaller than planted truth proves only that
this necessary relaxation cannot identify the source by its minimum objective.

Freeze the selected support, test all83 shifts through the exact N135 conditional
completion solver, each1000 nodes/100000 matching-edge visits. Any UNIQUE or
AMBIGUOUS completion contributes its retained keys. Selection: smallest tuple
(q,beta,S), solely prefix information. Freeze before suffix/truth evaluation.
Incomplete conditional searches remain UNKNOWN; failed projection/completion
is not an exclusion of the full progressive model. A passing recovery gate
requires exact normalized planted q/beta/S AND all348 withheld codes.

Fresh four sources seeds136001..136004, support sizes26,37,26,37, canonical nine
lengths totaling1036. Uniform codes except remove the one causing adjacent
identical output. No retries or coverage conditioning. Four global raw-renaming
conjugacies seed136100+i, preserving every equality, same fitting budget.
These are invariance checks, not negative statistical controls or independent
samples. Stop subsequent fits on first original recovery failure. No actual
Eyes fit in this capability experiment, even on pass. A later actual study
requires separately frozen matched negative controls and meaningful decoding.

Preflight32 n=5 timing-projection cases: exhaustive all support masks to compare
feasibility/minimum; positive source code replay; greedy witnesses audited.
Explicitly test a projected-compatible but full-model-incompatible tiny example
if located within those exhaustive cases (absence is reported). Zero native
limit returns UNKNOWN. Independent audit all pattern extraction/canonicalization,
given selected support inclusion witnesses, source/key/code hashes and outcomes.
No foreign code/old executable framework. N135's own small completion module
is an explicit local dependency, hash recorded, not modified.

Corpus sole actual input data/corpus.json hash
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only full panel names/lengths used for synthetic sources. Prefix688[0:floor(2*n/3)),
suffix348[cut:n), zero-based/header-inclusive/half-open. All actual data previously
exposed; no actual unseen holdout or established language/support/mechanism.

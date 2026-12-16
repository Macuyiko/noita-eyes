# Audit the frozen N780 recipe before key inference

Question: are the sampled recipes uniquely decryptable from known initial
state, and do their reported strong isomorphs actually occur at the two planted
equal-input passages? This is a deterministic retrospective audit, not a new
parameter search, family exclusion, or unknown-key recovery experiment.

Freeze exactly N780's 16 seeds 780000..780015 and three rules (37-character
random-inner, 83-token random-inner, 37-character affine-inner), threshold65,
two-output avoidance with the specified fallback, trigger '5'/token35, uniform
header, same source generator and random draw order. Preserve the ignored input
at raw position0 as an explicit limitation; test decoding only body[1:).
Replay against the original encoder byte-for-byte. No new synthetic seeds,
cooldown adjustments, key selection, target fit, extra isomorphs or retries.
Helpers are current-worktree experiments, hash-pinned; no old workspace code.

At each visited pre-emission state enumerate all possible input symbols.
Unique decoding requires distinct emitted outputs; later divergence of successor
states cannot repair a same-output ambiguity for a message that ends there.
37 disjoint pools provide a constructive positive check; 83 possible inputs
with one forbidden output give a universal pigeonhole negative check. Save a
concrete reachable collision. Also decode the 37-character bodies with an
independent inverse-permutation implementation and compare every source input.
This is supplied-key roundtrip, not unknown-key recovery, and does not require
backward-invertibility of the counter/cache update.

For each frozen output measure bijection validity, fixed labels, and R=L-D
at precisely H3 E4[68:102)~W4[71:105) and H5 W1[29:57)~E2[34:62).
Report how often BOTH are valid, deranged, and R>=7, and jointly with exact
E1/W1[37:50) agreement. Compare with the already stored anywhere max-R count;
do not replace a failed planted check with a different discovered window.
These are source-recipe diagnostics, not likelihoods or universal exclusions.

Use sole target data/corpus.json, all1036cells, for the fixed observed reference
only; positions zero-based/header-inclusive/half-open. All target data and
N780 samples previously exposed. No statistical significance or untouched split.
Controls: same 48 frozen source cases, per-state constructive positive/negative
checks, exhaustive tiny 3/4/5-symbol no-repeat maps. No fitting budget on any
dataset; one standard-library pass. Budget <=120s; stop with exact diagnostic
results, not an optimizer. Independent checker validates input/code/key hashes,
all emitted-trace correspondences, inverse decoding, explicit first collisions,
anchor maps, summary counts and pigeonhole premise. Register scope afterward.

# N367 — coordinated character relabeling for learned digraph recovery

Frozen before fitting. N346/N347 recoveries failed although true keys scored
substantially above selected candidates. New coordination: transpose two
characters EVERYWHERE across the166 codebook endpoints in one move. This
preserves83-pair uniqueness and endpoint equality partition, and can change
many codewords at once. Neither single-endpoint/block swaps nor one-label
full-pair conditionals directly make this move. Not merely added starts/time.

Unchanged model: raw[0] external; each remaining raw label selects a distinct
two-character block from English37 (lowercase, digits, space), no overlap.
All1036 sole corpus raw cells retained;1027body blocks2054chars; train raw
[1:floor(2n/3))=679blocks1358chars, reserve348blocks696chars. Raw zero-based,
header-inclusive, half-open; expanded body offset2*(rawposition-1). Language
and codewords are hypotheses. Same cached first70% quad+KL heuristic as
N346/N347, NOT a normalized restricted-codebook/no-repeat likelihood.

Each fit:8 starts,16 sweeps. Each sweep first visits all83 labels in random
order using unchanged N347 full1369-option conditional heat bath (1287 legal),
then all666 unordered character pairs in random order with Metropolis global
transpositions. Use N347's exact temperature for each pair-label update;
the666 global moves use that sweep's last label-update temperature.15->0.5
over1328 label updates. No extra cleanup, endpoint moves, retries or tuning.
Save best/final and both stage-ending keys/scores each sweep. Training-only
selection, freeze key before reserved evaluation.600s between-start safety
guard -> UNKNOWN, never an exclusion or a partial fitted success.

Fresh calibration: N346 generator indices21000/21001, hence seeds367001/2.
Two unconditioned83-pool LM-generated sources, full9 panel shapes. No raw/code
coverage selection, replacement, source or key resampling. These diagnostics
use exposed language tables and are NOT natural prose/unseen source. Fit seeds
367100/367110. Both must finish and recover>=90% of696reserved characters
(>=627) before admitting actual367500 and unchanged N242control367600.
Failed recovery forbids actual/control fits. Full raw control preserves split
counts, bigrams, endpoints, repeat4gram multiplicities, not all higher contexts;
training raw3gram counters must differ for this objective. Same fit/selection
budget on actual/control; one comparator is not a p-value. All target data
previously exposed. Fragments are not cribs; a lead needs coherent full texts.

Maximum4fits32starts: each16*83*1287 legal pair scores plus16*666 global
proposals perstart. Larger work than N347, not an equal-work causal comparison.
Same number of starts/sweeps and existing pair updates; the declared additional
work is the global coordinated block move. No post-failure parameter variants.

Before fits: two complete666-global-delta vectors vs literal scalar rescoring,
pair uniqueness and zero-mass/inactive-character checks; pinned N347 conditional
routine is reused, not claimed newly audited. Preflight full source fixtures
encode/decode exactly. Independent checker imports no producer/optimizer,
reconstructs Counter language tables/hashes and source-pool/carrier randomness,
checks both global-delta vectors, all retained best/final/stage maps and scalar
scores, selection/freezes/full texts/metrics/admission/counters, exact hashes.
No claim every stochastic draw or global optimum. Record true-key training
score only AFTER frozen selection, no refitting. Append ledger; only ledger
manifest hash changes; verify.py. Old workspace unexecuted.

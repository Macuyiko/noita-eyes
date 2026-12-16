# N371 — complete whole-word candidate blocks for unchanged orientation model

Frozen before new fits. N370 was progress: calibrated failure with true keys
far above selected ones, leaving the model unresolved. Its random word proposal
does not select among alternatives using whole-key consequences. New inference:
for a selected span, enumerate EVERY source vocabulary word of that length,
apply each consistently to the shared type map, evaluate the full objective,
and sample a coordinated candidate from its scored set plus a no-op. This is
not additional N370 starts/sweeps or a new cipher/lexical-weight variant.

Model/resource/score EXACTLY N370: type2*raw+(rawposition%2), two shared83-entry
homophonic maps to English37 lower/digits/space, raw[0] external. Physical labels
observed, their role hypothetical; no PT window identities. Source/trie/0.9-0.1
word-spelling mixture/quadKL unchanged N369. No alternative period, chart,
phase, header, alphabet, source, weights or corpus. All1036 raw cells present,
1027 outputs; trainraw[1:floor2n/3)=679,reserve348. Raw0based/headerinclusive/
halfopen. All target/source prose exposed; retrospective, not blind discovery.

Each fit8starts16sweeps. Each sweep12500 local proposals,80%reassign20%letter
swap,200000local steps total T15->0.5 exponential. Then visit all9 training
panels in random order; choose word length uniformly1..12 and start uniformly
where space+word+space fits. Evaluate all dictionary words of that exact length
(same N369 proposal vocabulary), respecting one-way repeated-type equality;
reject inconsistent candidates and keys identical to no-op. Score every other
candidate by complete objective; include current key once. Sample weights
exp((score-max)/T), at this sweep's last local T. This is a restricted candidate
optimization heuristic, not posterior Gibbs inference on all keys. Retain the
best key across ALL evaluated valid candidates, not only sampled states;
selection budget includes those evaluations. No word frequency multiplier in
sampling beyond the unchanged lexical score. Save each end-sweep state plus
best/final/counters. No extra cleanup or parameter changes after outcomes.

Exactly144 word blocks/start; maximum candidate slots144*largest vocabulary
length bin. Max4fits32starts6.4m local calls plus finite dictionary enumeration.
600s between-start soft guard -> UNKNOWN, no partialkey as completed fit. Larger
word evaluations/different fresh keys than N370: not equal-work causal benchmark.

Two fresh natural-prose plants, unchanged final20 offsets33000/36000 and alias
allocation, fresh key/carrier seeds371001/2. Unconditioned perphase83 aliases,
minimum2 per occurring char, avoid previous raw value including random IV.
No resampling/source replacement/coverage filter. Same exposed resource/author,
not cross-author validation. Fit seeds371100/371110. Both reserve>=314/348 must
finish before actual371500/control371600 fits; otherwise both UNRUN_GATE.

Reuse EXACT N370 admitted phase-aware protected Euler control, already frozen
and independently audited; pin its file/checker/receipt/source hashes before
fits. It preserves perpanel/split phase histograms/bigrams and raw copies/counts/
bigrams/endpoints/repeat4gram multiplicities,363 cell changes, not every higher
dependency. No new draw. Same candidate/fit selection budget actual/control;
one nonuniform comparator is not p-value. Complete texts, not fragments, needed.

Before fits:2 full word-candidate vectors (all length2 dictionary entries) vs
scalar rescoring including inconsistent/no-op cases, compiled assignment path
tested directly. Known-key source inverse. Independent checker imports no
producer/optimizer; Counter lexical helper, perphase source/key/carrier seed
regeneration, every vector candidate, all best/final/sweep maps and scores,
freeze/selection/outputs/accuracy/counters/gate/control-hash bindings. Does not
replay all random candidate blocks or certify global optimality. Inspect true
key scores only after freezing selection; no refit. Ledger+ledgerSHA+verify.py.
Old workspace remains unused. Overall goal remains full verified puzzle solution.

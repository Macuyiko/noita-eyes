# Full-pair conditional updates for the unchanged learned-digraph hypothesis

Frozen before fits. N346 was progress (checked new-model failed recovery), not
a solution. Its true positive keys substantially outscore selected guesses;
single-endpoint moves and swaps among existing blocks do not directly propose
an arbitrary new two-character block. This motivates a genuinely joint update,
not more N346starts, endpoint proposals or a changed dictionary/objective.

UNCHANGEDmodel:83distinct two-character codewords drawn from1369English37pairs,
raw0external, concatenate without overlap. UNCHANGEDpinnedEnglish quad+KL
language-prior heuristic, not normalized codebook/no-repeat likelihood. All1036
sole corpus cells retained/body1027pairs2054chars/prefix679pairs1358chars/reserve
348pairs696chars. Rawzero-based/headerinclusive/halfopen; expandedboundary
2*(rawposition-1). All data, model and language resources exposed/retrospective.

NEWmethod: for one label, evaluate ALL1369pairs, excluding82owned by other labels
(1287valid). Compute exact conditional objective changes including all affected
quadgrams and character-count prior. Sample a full-pair heat bath exp(delta/T)
using stable max subtraction. Random label order each sweep,16sweeps/83updates,
temperature15to0.5exponential across1328updates. Eight starts perfit, initializer
sameN346training-bigram weighted unique83pairs. Keep highest prefix score seen,
freeze selected key before reserve/fulltexts. Save best/final and each sweep
key/score. No extra full-key swaps, endpoint moves, cleanups or parameter tuning.

This evaluates more alternatives per update than N346; it is NOT an equal-work
or causal performance comparison. Each fit scans8*16*83*1369candidate slots,
8*16*83*1287valid pair scores. Four fits exactly: freshN346generator positives
seeds347001/347002 (base.plant index1000/1001), actual, unchangedN242control.
All exploratory regardless diagnostic recovery, not an admission gate. Same
eight-start/sweep schedule and selection budget each. No coverage resampling;
LM-generated diagnostics not natural-prose/source-blind tests. Code reuse only
small current N346shape/generator/layout/scalar helpers, pinned; never call its
fit/main or write its directory. Old workspace remains unused.

Before fits: two full1369conditional vectors compared against literal full
scalar rescoring, including uniqueness and zero-mass cases; known-codebook
encode/decode source fixtures. All retained maps/sweep scores checked later.
Single compiled call bounded by16sweeps;600ssoft between-start guard, timeout
UNKNOWN/no partialkey chosen. No budget/model/seed/schedule variants after result.

N242preserves counts/bigrams/repeated4grammultiplicities but prefix raw3gram
Counters differ (recheck). Same fitting/selection budget; one control is not
a statistical null/pvalue. Fullactual/control strings reviewed, fragments not
cribs. Model-conditional deductions and hypotheses remain separate.

Independent checker reconstructs LM/generation (or binds already independently
checked identical helper semantics), checks all conditional-vector entries by
Counter rescoring, all best/final/sweep maps and scalar scores, freeze hashes,
recovery metrics and fulltexts. No claim all conditional draws or global optimum
replayed. No cipher exclusion from failures. Stop after the four planned fits.

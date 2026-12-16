# N382 — one natural-language BPE vocabulary with exact forward validation

Frozen before training/fixtures/fitting. N381 shows unrestricted learned grammar
replay is non-identifying. This stage supplies a real natural-text-trained
grammar and requires its actual ordered tokenization, not arbitrary83 strings.
It is a prerequisite/candidate test, NOT joint unknown-grammar inference or
exclusion of BPE generally. No two-row/holdswap work is reopened.

Conditional model: one shared static bijection from83 raw symbols to83 tokenizer
IDs. Raw[0] is external; all1036 canonical cells retained,1027 body tokens. Base
alphabet exactly uppercase English letters+space27 as an explicit test choice,
not established language/alphabet. Train tokenizer on first70% of N375's cached
normalized English prose (ASCII letters, all else space, collapse/strip). EXACT
56greedy adjacent-pair merges, weighted by counts in the continuous training
string, no pretokenization/word boundaries. Count overlapping pairs; replace
left-to-right nonoverlap; maximum count, lexicographic old-ID pair tie; fresh
IDs27..82. Freeze vocabulary/rules before planted or actual fits. Some tokens
may be unobserved in a fixture; never condition/resample coverage.

Build a smoothed token trigram LM from that tokenized first70%: p1 add0.5;
p2=(count2+20*p1)/(rowmass+20); p3=(count3+20*p2)/(rowmass+20). Proper probabilities
positive. Prefix score perpanel is logp1(first)+logp2(second|first)+sum logp3.
Also subtract20 per occurrence of a forbidden final parent pair: every chosen
merge's older parent pair must be absent in final output. This is a declared
optimization heuristic; forbidden penalties are NOT a normalized likelihood.
Full forward canonicality is checked separately, not inferred from this partial
necessary condition. No word lexicon, entropy term, crib or source passage fit.

Train raw[1:floor(2n/3))679tokens; reserve348. All target/material preexposed,
retrospective not blind. Each fit8starts250000 swap attempts, T15->0.5 exponential.
Start0 matches descending prefix raw frequencies to descending training p1
(tie lowerIDs); starts1..7 independent random83permutations. Swaps may change
only the bijective label map, not grammar. Retain initial,best(parentpair-legal
among ALLtested),final and25 checkpoints/score/violation count perstart.
Among ALLretained maps, expand and re-encode each training panel with frozen
merges; select highest heuristic score among EXACT canonical maps, tie first
retained. If none:UNKNOWN_NO_CANONICAL, not exclusion. Write frozen key before
reserved outputs/metrics. No extra cleanup, retries, candidate maps or tuning.
600s between-start guard UNKNOWN. Max4fits32starts8m nominal attempts.

Two fresh plants: encode full normalized final20% under frozen tokenizer, take
1027-token slices at TOKENoffsets10000/14000, split at nine body lengths, use
raw->token random permutations382001/2 and one random external raw cell/panel.
Do not remove adjacent repeats or require83 coverage. Each source panel must
re-encode exactly; if not, fail source gate without resampling. Fit seeds382100/
382110. BOTH>=314/348 reserve token IDs AND complete body canonicality required
before actual382500 and fixed N370control382600, identical budgets. This is
same-author held-out prose, not a novel-language/unknown-tokenizer recovery gate.
Evaluate true-key scores only after freezing; no true-key initialization or refit.

Control exact N370control.json, full shape, phase/count/bigram/endpoints/copied
4gram structure retained. Recheck counts/bigrams/repeated4grams and different
training3gram counters; one control not pvalue/independent replication. Initial
cells omitted consistently. Meaning requires coherent complete strings and
independent validation, never a score edge/isolated words/canonicality alone.

Before fits:32native/scalar tiny scores,16swap deltas, all83 dictionary expansion/
re-tokenization and no-forbidden-pair observations in training and plants. If
dictionary items alone are not canonical, record that and fail prerequisite;
do not patch token list/merge order. Independent checker imports no optimizer:
Counter merge trace/table hashes, source normalization/key/carrier RNG, score
fixtures, every retained map/score/violations/canonicality/selection/freeze,
complete output/reserve/gates and hashes. Not all stochastic proposals or global
optimality. Raw0based/headerinclusive/halfopen; expanded offsets separate. Exact
input/key/grammar/code hashes, ledger+onlyledgerSHA+verify.py. Goal unsolved.

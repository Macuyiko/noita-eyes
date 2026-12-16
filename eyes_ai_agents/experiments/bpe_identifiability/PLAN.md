# N381 — does ordered learned BPE grammar compatibility identify anything?

Frozen before computation. User reopened goal with construction2 potentially
new; N380 distinguishes it from old fixed token dictionaries. Do not redo
construction1 or old hold/swap work. First test a potential false-success mode:
unknown vocabulary/training text may let an actual learned ordered grammar fit
any stream. This is a NEGATIVE control for the proposed criterion, not an Eyes
cipher candidate or plaintext recovery. No language/key optimization.

Specified pair-merge algorithm: train on a list of tokenized word types with
positive integer frequencies; no adjacency across training-word boundaries.
Count ALL adjacent pairs weighted by frequency (including overlapping equal
pairs); pick maximum, lexicographic token-ID tie; replace occurrences left to
right without overlap by one fresh token. Encode target strings by the same
ordered rules. Word-boundary training is part of this explicit model, not a
claim about every BPE implementation or the historic Eyes construction.

Construction frozen independently of target: base symbols a,b;83 word types
w_i=a^i b,i1..83, weights3^(83-i). Train EXACT83 merges. Prediction: rule1
ab->c1; rulei a c_(i-1)->ci. Those rules produce ci from every w_i. Thus ANY
sequence over83 terminal tokens has a corresponding expanded a/b string which
re-encodes exactly. Total vocabulary85, not83, because two unobserved parents
are legitimate. The weights/training text are contrived, not natural language,
and no historical authorship or cipher explanation is inferred. Validate exact
winning frequencies at each step and prove domination algebraically.

Second diagnostic: fit weighted BPE on the SAME83word types using each dataset's
observed symbol frequencies, continue until every training word is one token
(<=sum_i i=3486merges). Map resulting unique token of wordi to rawi-1. This
uses all exposed counts, not a prediction. It tests whether self-training on
the encoded word multiset alone prevents arbitrary replay when grammar size/
pretokenization/meaning are unrestricted. Full-state witness compatibility ONLY.
No alternative codewords, word boundary schemes, weights or budgets after result.

Cases: full sole1036 canonical corpus raw[0:n) (all cells treated simply as
output tokens; no asserted header meaning); exact N370 conditional raw control
same counts/bigrams/repeated4grams; random full9shape stream seed381001 drawn
uniform0..82, including doubles, no rejection for counts/coverage. Same83-rule
fixed training and same3486 bound self-training on ALLcases; absent trainingword
weight in random case handled by PLUS1 smoothing ONLY for that second mode,
applied to actual/control too. Use count+1 for ALLself-training, no resampling.
If actual/control histograms equal, their identical self-training inputs must
be deduplicated, not called independent grammar recovery.

Recovery/control checks: alltarget expanded strings re-encode exactly under
frozen learned rules; decode final tokens back using grammar recursively, then
compare expanded bytes, including per-panel boundaries. Twelve toy sizes1..12
verify the algebraic chain at exact integer frequency; one deliberately damaged
rule order must fail a prespecified codeword aab. Independently check BOTH
complete merge traces via direct pair-count formula/word-list replacement,
all shared rule IDs/parents/vocab/encoded outputs/input-key hashes. Independent
target parser uses a-runs endingb; no producer/tokenizer imports. No claim every
possible grammar excluded or recovered, no cipher solution/meaning.

No train/reserve prediction: grammar1 independent of corpus; grammar2 explicitly
fits FULL exposed unigrams. This is a criterion/identifiability diagnostic, not
a useful language-decoding gate. All1036 retained; raw0based/headerinclusive/
halfopen, expanded character coordinates separately named. Do not let exact
replay become success. Record concise ledger, update onlyledgerSHA,verify.py.

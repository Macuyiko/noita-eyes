# An83-token common-pair English codec

NEW model: one unknown83! bijection maps each raw symbol to one known token.
Tokens are26 lowercase ASCII singleton letters plus57 highest-frequency
overlapping bigrams from the first70percent of normalized pinned Holmes text
(descending count, alphabetical ties). Greedy longest-match text encoding:
emit the next two letters when that pair is in the inventory, otherwise emit
the next singleton. All English letter strings are encodable. This is a
hypothesis, not evidence of compression or English in the Eyes.

Reason different from N58: that inventory forced all26 doubles including qq,
jj,xx to be used under the full observed83-label coverage; its four-plant
recovery gate failed and actual fitting was UNRUN. N217/N218 tested only
specified whole source fields, not a generic unknown token substitution.
Do not relabel N58 as valid or reuse its failed fits as support for this model.

Sole target data/corpus.json all1036, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All first cells ordinary; zero-based/header-inclusive/half-open raw positions.
Fit each panel full[0:floor(2*n/3)),688 rawtokens; freeze selected key, decode
full[floor(2*n/3):n),348 tokens. No ngrams crossing panels or split boundaries.
Decoded letter coordinates are separate because tokens have length1or2.
All historical target data exposed; retrospective reserve, not blind discovery.

Heuristic score: log10 conditional token-trigram probabilities from greedily
encoded TRAINING resource only, unigram0.1 smoothing and P2/P3 backoff mass5.
This is a token-language score, NOT a complete likelihood for the game or a
no-repeat-aware generative process. Select restart by training score only.

Exactly4 fits: actual, FIRST admitted N234 Euler control (seed234000, preserving
counts/bigrams/literalcopies), and two fresh keys encoding the first two
disjoint1036-token blocks of the resource's final20percent. Plants are ordinary
greedy-encoded English, not generated from the scored token Markov model.
Same8restarts x500000swaps plus<=50best-swap cleanup sweeps,120wallseconds/job.
Frequency initialization on restart0; other starts random permutations. No
dictionary/alphabet/header/tokenizer/search-budget changes after evaluation.

Recovery is DIAGNOSTIC, not an admission gate: run all four predeclared fits
regardless, seeking actual candidate text rather than making an exclusion.
Report reserved token recovery per plant; >=98percent is a limited positive
calibration, not general unknown-key identifiability. Failure/timeout means
UNKNOWN method, never cipher exclusion. Actual/control fit budget identical;
one control supplies no p-value. An incoherent selected output is not plaintext.

Small C# fitter adapted from current N223 only:83alphabet,3grams, skip -1
panel separators. Independent scalar scorer must validate saved keys/scores,
training selection, all decoded outputs and reserve accuracies. Direct delta
fixtures compare proposed swaps to full recomputation before fits. Source,
table, code, key, input and coordinate/split hashes bound. No old framework.

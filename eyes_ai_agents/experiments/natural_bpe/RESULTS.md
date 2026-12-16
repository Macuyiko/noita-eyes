# N382 — real BPE tokenizer, one strong recovery and one failed recovery

Both required recovery cases did NOT pass. Plant0 recovers339/348 reserved token
IDs and is canonical over every complete body; plant1 recovers0/348 and fails
complete-body canonicality. The frozen gate requires BOTH>=314/348 plus full
canonicality, so actual Eyes and matched control fits were NOT RUN. The BPE
family is unresolved, not excluded. No Noita plaintext/key was recovered.

This was one independently trained natural-text tokenizer, not a joint search
for an unknown historic tokenizer. Uppercase English+space27 is a conditional
test alphabet. First70% of cached normalized Holmes prose trains56 greedy pair
merges, giving83 vocabulary entries. Training is continuous, with no word
pretokenization. Rules, priorities and expansions were frozen before all fits.
All83 token expansions are canonical individually. Held-out final20% token
offsets10000/14000 supply fresh1027token natural prose across nine panel shapes;
random permutation keys382001/2. Neither coverage nor adjacent repeats were
conditioned. Both plants expose80/83raw labels in the679token training prefix.

The score is a smoothed token trigram likelihood plus a fixed forbidden-parent-
pair penalty. A merged older parent pair cannot occur in the final stream;
that necessary condition does not establish complete canonicality. Every retained
candidate is expanded and re-encoded through the actual ordered merges. Only
canonical training candidates are eligible for frozen selection. This is a real
construction constraint absent from an arbitrary token-to-string fit.

Eight250k swap starts per fit,25checkpoints plus initial/best/final maps
(28maps/start), frequency initialization in start0 and7random starts,
all complete. Selected plant0 train score-1661.843 vs true-1663.901; its slightly
higher-scoring errors remain errors, not an exact recovered key. Selected plant1
train score-3194.914 vs true-1631.448, a large optimization shortfall. Its18
canonical retained training maps do not predict correct/full-canonical suffix
output. The true keys were scored only after selection; no refitting or retries.
Both fixtures have18 canonical retained candidates, not independent successes.

Independent checker PASS: all56 merge choices/lexicographic ties and expansions,
Counter-reconstructed571787trigram probabilities/table hashes,32native/scalar
objective checks,16swap deltas,448retained map scores/violations/canonicality,
initialization and source/key/carrier RNG, frozen selection, complete output,
reserve metrics/gate,2072source raw cells and exact hashes. It imports no producer
or optimizer and uses marked merge replacement. Not every stochastic proposal
or global optimality. The fixed N370 control retains raw/split/phase structure;
raw counts/bigrams/endpoints/repeated4grams rechecked and training3grams differ.
One such comparator would not yield a pvalue. It remains unrun under the gate.

All1036 canonical cells unchanged;9external first cells+1027body tokens. Train
raw[1:floor(2n/3))679, reserve348, zero-based/header-inclusive/half-open. Expanded
characters are a different coordinate system. All target/source previously
exposed; same-author held-out prose, not an untouched-language/unknown-grammar
benchmark. Exact input/code/key/grammar/model hashes in result.json; result and
checker SHA in check.json. Producer session10227 reaped exit0; checker exit0.

No two-row/holdswap work rerun. This establishes a tokenizer/recovery baseline
and a concrete failure to solve one of two supplied-grammar tests. Unknown
grammar inference still needs stronger capability; the result does not justify
extra swaps/temperatures or actual fitting past the failed gate.

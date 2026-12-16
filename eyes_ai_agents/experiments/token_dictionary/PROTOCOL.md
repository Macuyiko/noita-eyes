# N58 — fixed 83-token nonoverlapping variable-length dictionary

## Model, novelty and falsifier

N06tested raw-symbol homophony to single characters. N52excluded nonconstant
stationary OVERLAPPING stride-one kblocks, not nonoverlapping variable-length
tokens. Test a different decoding granularity, not another N57deck optimizer.
One unknown permutation maps all83raw labels to83DISTINCTknown token strings:
26English singleton letters,26doubled letters, and31OTHERbigrams of highest
frequency in pinned Holmes first70percent, descending count/alphabetical ties.
No homophones, deck, clock, header exception, dictionary refit or source crib.
This inventory is a construction HYPOTHESIS, not authenticated Noita evidence.

Use the same normalized Holmes order3language p1/P2/P3/P4as N57. At each token
step with decoded character history h(last at most3letters), define weight
w_h(s)=product of character-language probabilities for token s. Select one of
the83tokens with probability w_h(s)/(sum_u w_h(u)-w_h(previous_token)), excluding
the previous token. At a panel start no exclusion. Emit its raw label and append
its1or2letters to h. This is a normalized finite-state generative model with
no adjacent raw doubles; the ordinary character-language weights alone are NOT
its likelihood. All first symbols are ordinary. Known raw sequence decodes
deterministically for a key; plaintext encoding may have several tokenizations.

Target key score is the sum of log probabilities above over prefix tokens,
resetting at each panel. The no-repeat denominator depends on the previous
decoded token and must change with the key. Parameters are only the83!key,
not per-panel keys, free lengths or fitted token strings. Raw->token permutation
is a compact414bit key BEFORE model/inventory/resource/selection costs.

Falsifier for this finite recovery pipeline: ANYof4fresh positives below90percent
correct TOKENIDs in BOTHprefix688and frozen suffix348, or any timeout. Require
both splits >=90percent for every positive. A failed recovery gate is UNKNOWN,
not a dictionary/cipher/language exclusion. A passing gate permits only the
declared target/control fits below; no automatic solution claim.

## Fixed data, calibration and exposure

Load ALL1036canonical cells solely from data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Nine original lengths/order; floor(2n/3)prefix tokens train (688),suffix348.
Zero-based/header-inclusive/half-open CIPHERTEXTcoordinates. Decoded plaintext
character offsets are separately named and derived; never equate them to raw
positions when a token has length2. Target data/resources were previously seen;
only new synthetic keys are domain-separated, no unseen historical holdout.

Seed(role,i)=first4SHA256bytes big-endian of N58|2026102958|role|i masked31bits.
Four positives Random(seed('plant',i)), i0..3: first draw raw->token key as sample
0..82. i0/1sample exactly the generative token model above in canonical lengths.
i2/3take a random start in pinned Frankenstein ASCIIletters, drawn after key,
in [0,len(source)-2072]. For each panel look ahead2nsource characters; compute
a nonempty1/2token segmentation with no adjacent equal tokens. Select length2
before length1when the remaining lookahead is segmentable; retain first n
tokens, advance source pointer by THEIRdecoded character lengths. Reset previous
token per panel; no source text gap. Doubled-letter tokens make repeated-letter
runs encodable. Failure to construct is UNKNOWN_INPUT, no replacement/retry.
Record full token truths/key/plaintext for independent audit ONLY; worker gets
prefix ciphertext and the fixed language/inventory model, not truth/source offsets.

Holmes bytes922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0;
Frankenstein bytes2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42.
Resources/passages may have appeared before; synthetic calibration is not an
actual source/language identification. No new network acquisition.

## Search budget and evaluation

Each fit:8restarts x250000pair-swap proposals (2million), T15->0.5nats geometric,
restart seed(role='fit-'+dataset_index,i=restart). All keys random permutations,
no true/frequency initialization. Propose two distinct raw labels uniformly;
swap their token assignments, update exact affected token likelihoods. A token
score depends on at most3previous raw tokens, since each emits>=1letter. Change
only affected [position:position+4)within its panel, deduplicating score entries.
Retain strict best training score, first tie, across all visited states/restarts.
Freeze before suffix evaluation. Save every restart best/current keys/scores,
acceptance and iteration counters and per25000proposal best/current checkpoints.
No hyperparameter/seed/pool/string/length/space/header change after outcomes.
Enforced900second parent deadline per fit after JITwarmup; kill/reap on timeout,
preserve partial worker artifacts but admit no partial candidate.

Before fits: enumerate normalization for all18279possible character histories
(length0..3)and84previous-token/sentinel choices; check all legal probabilities
sum1and previous-token probability0. Compare table probability against direct
character LMproducts on128fixtures.128random full/cached swap trials must match
independent literal concatenation/context/scoring for accepted and rejected
paths, including unequal token lengths and panel starts/ends.64small alphabets/
length1/2dictionaries exhaustive keys must match scalar scoring;64raw-label/key
conjugations invariant. Reject bad normalization, fixed no-repeat denominator,
char/token coordinate confusion, bad keys, forbidden doubles and suffix fitting.

After all4positives PASS and independent calibration audit BEFOREtarget fits:
fit actual full corpus PREFIXESand SAME16N44count/context/equality-preserving
raw controls, reconstructed with original N44seeds, pinned N15mask534cells.
Require controls changed/non-global-renaming and preserve named panel/split
histograms, all within-panel equality patterns, no doubles and every pinned
motif value. If control admission fails, UNKNOWN_CONTROL_DEGENERACY/no target.
Target and each control get identical2millionproposal/training selection budgets.
No controls/global-alphabet-renaming invariances mistaken for different nulls.

Target outcome: retain all9decoded plaintext strings and both token/character
lengths. A lead requires coherent meaning over ALLpanels and training-selected
suffix loglikelihood better than all16controls; a score rank or substring alone
does not recover meaning. No extra language/source matching or post-fit editing.
Interpret controls as preserving registered contexts, not all possible motifs.

Independent checker imports no new producer, reconstructs inventory/LM/generators/
controls, replays every retained restart score/key, checks cache fixtures,
selection/counters/evaluation/bindings and original prefix-only worker inputs.
It does not claim every discarded full-size child was replayed or global optimum.
Keep failures/UNKNOWNs/results byte-preserved; separate audit artifacts. Append
one scoped ledger entry/review ledger-only manifest/run python -B verify.py.
The full actual mechanism/key, meaningful nine-panel plaintext and independently
distinguishing validation remain the objective, not a green capability report.

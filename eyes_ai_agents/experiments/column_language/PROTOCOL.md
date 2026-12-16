# N68 — joint column-equality language recovery, synthetic only

## Hypothesis and distinct recovery question

In an INJECTIVE synchronous substitution, same-column ciphertext equality is
exactly same-column plaintext-letter equality. This holds for the N30shared
q/Kclock with an injective26letter->slot map, and more generally arbitrary
per-position substitutions. It does NOThold with random homophonic carriers.
N33's scope limitation stays intact. No cipher/language is established here.

New approach: eliminate q/Kfrom inference and jointly optimize all9plaintext
rows under column-equality/inequality constraints and a frozen English language
model. Each whole-column update is a weighted injective assignment of at most
9classes to26letters. Unlike N23/N55/N66it need not discover the wheel while
language context is still unknown. This is a RELAXATION, not another fitted
historical mechanism or an excuse to repair previous failed gates.

Falsifier: wrong equality scope, letter scores/caches, assignment, input leak,
counter or recovery claim =>INVALID_TEST. Failure to recover planted text is
method UNKNOWN, not cipher/English exclusion. No q/Kor Noita fitting authorized
by this record EVENif language gates pass; mechanical recovery needs a separate
frozen test. Generic column constraints alone cannot authenticate a clock key.

## Frozen model and inference

Alphabet ASCIIa..z; normalized order3Markov model trained on FIRST70percent of
N06pinned Holmes ASCIIletters. File SHA256922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0;
strip Gutenberg wrappers/NFC/lowercase/a..z; full normalized SHA256
3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331.
Count ALLcontiguous1/2/3/4grams within that training text; add0.1to every
next-letter count and row-normalize for each order. First0/1/2positions per
panel use order0/1/2respectively; later use order3. No KL/word/source score.

Fit uses ALL1036synthetic ciphertext cells transductively, NOTa frozen-key
348cell prediction. Truth never enters fit/selection. Each column's raw labels
are reduced to equality classes by FIRSTappearance in canonical panel order;
arbitrary per-column renaming leaves this input exactly unchanged. Worker
inputs contain ONLYthat class grid, lengths, frozen LMweights and fit seed,
not raw values, plaintext/source offsets/q/K/letter-slot keys or test labels.

Eight restarts,100complete sweeps over ALL137columns per restart. PythonRandom
seed(role='start',dataset, restart)assigns distinct random letters to classes
in each column. Each sweep uses NumPyRandomState(seed('fit',dataset,restart))
permutation of137columns, then one kx26uniform matrix per visited column.
Use G=-log(-log(clip(U,1e-12,1-1e-12))). Temperature4->0.01geometric over100
sweeps. Whole-column letter weights sum every affected current/future LMterm
(up to3future cells) in each class's rows. Maximize weights+T*G via one
scipy rectangular linear_sum_assignment on NEGATIVEweights, all classes distinct.
This perturb-and-MAP is a HEURISTIC, NOTexact Gibbs/posterior/Hastings sampling.

Update ngram-index caches exactly. At every sweep end rebuild full indices and
score in canonical row/position order. Retain FIRSTstrict best sweep-end state
per restart; select highest independently recomputed score, ties earliest restart.
Initial states are recorded but NOTeligible selected states; no proposal-level
or truth-based selection. Retain each restart's initial/best/final state, all100
sweep scores, counts and RNGschedule hashes. No extra seeds/refinement/early stop.
Max109600native assignment calls per dataset;8datasets/876800calls total.
No wall/conflict/nativecipher solver cap. Compilation/preflight not fit budget.

## Plants, controls and full-recovery gate

Seed(role,i,r=0)=first4SHA256bytes big-endian of
N68|2026102968|role|i|r masked31bits. dataset IDs0..3positives,4..7their controls.
Four fresh keys Random(seed('key',i)):q=sample83; s=sample(0..29,26);
K[0]=randrange83,then136increments randint30..53mod83. This phase separation
mechanically prevents adjacent raw doubles without altering plaintext. Plaintext
slots are injective, not homophonic. Keys are independent of source/fit seeds.

Positives0/1: generate each panel from the EXACTnormalized LMabove with
Random(seed('plain',i)), fresh panel start/order0then1/2/3. No retries.
Positives2/3: Frankenstein ASCIIletters, same normalization, pinned file
SHA2562b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42,
normalized332392letters/SHA25663244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433,
consecutive1036letter passages at offsets200000and210000. Split canonical
lengths99,103,118,102,137,124,119,120,114. Resources exposed previously; these
are new keys/passages, not new authors or unseen historical data.

Controli+4: shuffle EACHpositive panel's firstfloor(2n/3)and suffix separately
with Random(seed('shuffle',i)), then encrypt under SAMEq/s/K. Retain panel/split
histograms, shape and no doubles, NOTciphertext motifs. Synthetic dependence
controls, not Noita nulls. Every one of8datasets receives identical full budget.
Finish all8even after a failed positive. No language/model/hyperparameter changes.

After freezing each selected state report FULL1036accuracy,688prefix/348suffix
accuracy only as diagnostic partitions, truth/selected LMscore, constant baseline,
input/source/key/plain/raw/state hashes, all failures/unknowns. Require ALL4
positives >=90percent FULLcharacter accuracy AND >constant baseline on BOTH
partitions. This is transductive plaintext recovery, not held-out prediction or
full mechanical-key recovery. No target fit follows automatically from a pass.

## Preflight and independent checks

Before full fitting:128small direct-vs-cached block cost and update fixtures;
32tiny assignment optima exhaust all injective assignments;16short complete
perturb/update/selection schedule replays; exact independent scalar normalization
checks for ALLLMrows and retained-state scores; budget and zero-length guards.

Mandatory relaxation boundary: n5/cap2raw rows A=[0,1,2],B=[1,2,3]are clock-
compatible, while A=[0,1,2],B=[1,2,0]are not, yet column equality classes are
identical. Exhaust all120q/directphase choices to verify both claims. This
prevents column-decoded prose from being called q/Krecovery or clock evidence.
Sixteen per-column raw renamings preserve full worker inputs; no redundant fits.
Negatives reject equality/inequality violations, wrong LMscore/cache, suffix-as-
holdout promotion, incorrect input scope/call budget and relaxation-as-key.

Independent checker imports no fitter: regenerate normalized sources/LM/plants/
controls, literal full scores and equality patterns, every retained initial/best/
final state, sweep-score selection/counters/schedules and true accuracies; audit
worker NPZkeys/hashes/contents/no plaintext or cipher keys. Exact tiny optima and
short replays check optimization mechanics. It does NOTreplay every full native
assignment, prove global LMoptimality, authenticate meaning or prove no possible
side channel. Record numeric library versions/binaries and dependency failures.

Sole canonical analysis corpus data/corpus.json FULL1036/SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
loaded ONLYfor integrity/shape. ZEROtargetpattern/letter/key fits. Coordinates
zero-based/header-inclusive/half-open; all Noita data already exposed. Preserve
original results/failures/writers; ledger/reviewedmanifest/verify afterward.
Actual mechanism/key, meaningful nine-panel text and independent distinguishing
validation remain the complete active goal, not replaced by this relaxation.

Pre-execution tiny-fixture details: Random(seed('tiny',i))draws300uniform letters
of alphabet5, then2+i%3raw rows with lengths5+(i+r)%5and uniform labels0..4.
Initial states use seed('tiny_start',i), columni mod max-length, then new distinct
letters from the same tiny RNG. Assignment fixtures0..31use those inputs and
NumPyRandomState(seed('assignment',i))uniforms with temperature1. Short replays
0..15use2restarts/3sweeps with seed('short_start',i,r)/seed('short_fit',i,r).
These synthetic alphabets test kernels only; they never replace the full corpus.

# N70 — blind joint wheel/slot/phase/text block-assignment calibration

## Model, question, and separation from earlier tests

No Noita mechanism, key, language or plaintext is established. Under the
hypothesis q(raw_m[t])+K[t]=s(letter_m[t]) mod83, q is a permutation of83,
s injects26letters into [0:30), and K is an arbitrary shared137phase table.
All first symbols ordinary, same time origin. No homophony or panel resets.
N68 ignored q/s/K; N69 tested GIVEN texts only. N70 instead fits UNKNOWN text
AND q/s/K jointly by whole-variable-block assignments. It does not revise N68's
failed gate, turn N69 into blind recovery, or retune N32's support predictor.

Question: can this particular jointly coupled blind method recover synthetic
text AND an exact compatible mechanical key? Wrong results/UNKNOWN do not exclude
English or any cipher family. All evaluation is transductive over FULL1036cells,
not prefix-frozen prediction. Previous sources/corpus already exposed; fresh
seeds/passages below are not unseen authors or historical holdouts.

## Frozen objective and algorithm, before any new fitting

Use N68's exact normalized order3 English Markov model, loaded from the frozen
results/column_language_model.npz (index-pinned SHA256108af03...; full hash in
N68 result). N68's completed independent model audit is an inherited trust
dependency, not new evidence for English. No retraining, dictionaries or cribs.

P is the nine-row unknown letter grid, respecting EXACT column equivalence:
same raw in a column -> same letter, different raw -> different letter. Let
d(z)=min(z mod n,(-z) mod n). D=sum d(q(raw)+K-s(P))^2 over every cell. Exploration
uses F=LM(P)-lambda*D, a SOFT circular-distance relaxation of exact mechanics,
not a new physical cipher. q and s are always injective and bounded as above;
only residuals are relaxed. Exact compatibility requires ALL residuals zero.

Eight restarts,120sweeps each. lambda=.001*(2/.001)^(sweep/119), temperature
4*(.01/4)^(sweep/119). Each sweep, in order:
1. Whole q update: n-by-n assignment maximizes -lambda*D + T*G, with one G per
   raw-label/position pair. Costs sum current P/K/s residuals at all occurrences.
2. Whole s update:26-by30 injective assignment similarly using current P/q/K.
3. Random column permutation. For each column: choose K[t] among ALL83 by
   minimum lambda*columnD-T*G; optimize ALL column-class letters jointly by
   rectangular assignment of affected LMterms(current through3future) minus
   lambda*mechanical residuals plus T*G; then choose K[t] again with fresh G.
G=-log(-log(clip(U,1e-12,1-1e-12))), U from NumPyRandomState(fit_seed).
Assignment is scipy linear_sum_assignment; K ties use lowest index. This is
perturb-and-MAP HEURISTIC, not Gibbs/MH, exact posterior or global optimization.

Each initial state uses PythonRandom(start_seed) drawing q=sample(n,n), then
s=sample(cap,alphabet), then K uniform n for every phase, then each column's
distinct class letters sample(alphabet,k) in first-panel-appearance class order.
RNG order each sweep: q noise, s noise, column permutation, then per visited
column K-before noise, class-letter noise, K-after noise. Record schedule digest
of all uniform arrays/order as little-endian float64/int64 bytes.

Rebuild all ngram indices and literal energy components every sweep. Retain
FIRST strict best sweep-end state by FIXED final objective LM-2*D, NOT changing
anneal energy or truth. Retain initial/best/final q/s/K/P and120history entries
(LM,D,mismatches,fixedscore); initial is ineligible. Select highest recomputed
fixedscore, earliest restart tie. No truth/candidate re-ranking or N69linear
repair after selection. No additional refinement/restarts/hyperparameters.

Per dataset8*120*(137+2)=133440assignment calls and263040phase enumerations;
8datasets total1067520assignments/2104320phase enumerations. Each enumeration
examines all83phases, not83native solver calls. Explicit counters, no assumed
native time/conflict limit. No external cipher solver. Complete all8datasets
even after positive failure. Worker receives ONLY raw grid, lengths, frozen
LMarrays, n/alphabet/cap, seeds and sweeps, not truth/q/s/K/source offsets/labels.

## Fresh fixtures, controls, evaluation and falsifier

Seed(role,i,r=0)=first4SHA256bytes big-endian of
N70|2026102970|role|i|r masked31bits. IDs0..3positive,4..7paired controls.
KeyRandom(seed('key',i)):q=sample83,s=sample30of26,K0=randrange83,then136
increments randint30..53mod83. This prevents raw adjacent doubles, not a fitted
phase-generator prior; fitting K remains arbitrary. No retries or support gate.
Positive0/1: sample each panel from the frozen exact LM with PythonRandom
seed('plain',i), order0at each new panel then1/2/3. Positive2/3: pinned
Frankenstein source (SHA2562b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42),
strip Gutenberg wrappers/NFC/lowercase/a..z, normalized332392letters and
SHA25663244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433,
consecutive1036letters at offsets220000/230000, canonical nine-panel lengths.
Control i+4 shuffles EACH panel prefix floor(2len/3) and suffix separately with
Random(seed('shuffle',i)), then encrypts under SAMEq/s/K. Same budget/selection.
These preserve labeled plaintext split histograms and mechanical model/no
doubles, NOTciphertext motifs. They are synthetic language-dependence controls,
not matched Noita nulls. Keys/seeds independent of source/worker stream.

Gate requires ALL4positives: selected >=90percent of1036characters, strictly
better than the dataset's constant-most-common-letter baseline in BOTH688/348
diagnostic partitions, AND zero exact mechanical residuals for selectedq/s/K/P.
No exact physical-key uniqueness claim (global gauges/unusedslots may remain).
After freezing selection, compare normalized q against supplied truth only as
diagnostic, and score truth under the same fixed objective. NOoracle rescue.
No Noita fits are authorized EVENif gate passes; target model/prior and controls
would need a new protocol. Failure does not trigger a longer budget or variant.

Falsifier: source/hash/scope leak, wrong block objective, bad costs/cache/phase,
noninjective key, ignored cells, wrong accuracy/budget/selection=>INVALID_TEST,
not a cipher exclusion. Preserve any failure and separate explicit resolutions.

## Preflight and independent audit

128tinyfixtures:n7/alphabet3/cap4,2+i%2panels, lengths5+(i+r)%3.
Random(seed('tiny',i)):120uniform letters3for LMtraining, then uniform rawlabels7
in row order. Build add.1normalized order0..3 LM. Initialize with seed('tiny_start',i).
For t=i%maxlen compare EVERY q/s/class/phase cost against literal full-state
residual or score changes. Test cached replacements and full score, as well as
injective/class guards. First32fixtures exhaust all7!qassignments, all4P3slots,
all3Pkclass letters and all7phases with fixed seeded random perturbations to
verify block optima, not joint global optima. No fixture replacement/retry.
Sixteen short2restart/3sweep runs use tiny inputs and seed('short_start',i,r),
seed('short_fit',i,r); independently replay full schedules/counters/selections.
Eight artifact negatives: qduplicate, slotduplicate/out-of-cap, wrong phase
residual/LM/component score/class inequality, truth-bearingworkerinput, wrong
budget. Sixteen global raw-renamings transport known keys and verify mechanical
cost invariance only, not refits or independent recoveries.

Checker imports NOproducer. Reconstruct sources/keys/controls, validates frozen
NPZarrays/worker keys and no truth fields, literal every initial/best/final score,
key/residual/class/coordinate, budget/history/schedule/selection and fullaccuracy.
Independent scalar tiny costs/fullshort replay check optimizer mechanics. Final
audit does NOTreplay every full native assignment or prove global optimality,
no possible side channel, semantic meaning or historical authenticity. Libraries
and used source/native modules bound. Same-agent independent implementation,
not independent human replication.

data/corpus.json sole canonical analysis corpus, full1036/SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
loaded ONLYfor integrity/shape. Positions zero-based/header-inclusive/half-open.
All exact input/model/key/state/code hashes recorded. Experiments outside core;
old workspace read-only, no delegation/HTTP/OS changes. Writers refuse overwrite;
ledger/reviewedmanifest/verify afterward. Fullactualmechanism/key, meaningall9
and independently distinguishing validation remain unfinished unless proven.

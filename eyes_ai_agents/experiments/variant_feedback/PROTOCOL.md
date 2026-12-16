# N25 — fixed variant-Beaufort ciphertext feedback, full-corpus recovery

## Source, model and distinction

UC Davis's2019Vigenere-tableau handout distinguishes variant Beaufort:
encryption subtracts key from plaintext (standard Vigenere decryption), so
decryption adds key. Cache that public one-page source with a receipt/hash.
It is classical-algorithm motivation, NOT authenticated Noita construction.
Its HELLOWORLD/ECSECSECSE/DCTHMEKPTZ example is a mechanics check, never a crib.

Freeze ONE numeric83-state ciphertext-feedback recipe, previous raw label0
at each panel start, all first symbols included:

    code_i = (ciphertext_i + ciphertext_(i-1))mod83
    plaintext_i = F(code_i)
    forward: ciphertext_i = (code_i - ciphertext_(i-1))mod83

F is ONE unknown83entry character map. No unknown cipher ordering, initial
phase/state search, header/IV exception, sign/coefficient search, skip, plaintext
alignment, or added alphabet layer after N17. N23/N24failed recoveries remain
unchanged and do not exclude this independently specified fixed transform.

This is NOT a reparametrization of N07delta83: edges0->1 and1->2 have equal
difference1 but sums1and3; no single difference-code renaming produces the
sum partition. Standard Beaufort with ciphertext key would instead give the
negative difference and be redundant with N07; it is NOT an additional test.
N21's fixed-position clock is also unchanged. Raw numeric order remains a
hypothesis, not a recovered key.

No-double raw data do not follow from this transform alone. At every position
after the first, avoid code=2*previous(mod83) in the carrier. Use at least2
carriers per occurring plant character so that a legal choice always exists.
This construction choice is fixed BEFORE evaluation, not a repair of N21's
unavailable singleton plant. Some rare-character code entries can remain unused;
do not claim full83entry-key recovery from character accuracy.

## Data, split, objective and exposure

Sole analysis corpus data/corpus.json, all1036symbols unchanged, no headers
discarded. Coordinates zero-based, header-inclusive, half-open. Decode complete
streams retaining previous raw symbol across the scoring boundary; fit first
floor(2*n/3)positions per panel (688total), freeze highest-training-score key,
then evaluate348suffix characters. N-grams stay within panel/split boundaries.
All Noita values were previously exposed; this is retrospective, not blind.

Unchanged N06EN/FI space/letter alphabets, pinned resources and first70%language
model, Markov-plus-KL score,8restarts×250000proposals,temperature15->0.5,
80%reassignment/20%map-entry swap,600second safety timeout UNKNOWN per fit.
Same budget/selection on all admitted real and control fits. No posthoc variants.

## Calibration and controls

Preflight ALL modes' full1036character passages before fitting: final20%source
band offsets1500and4500. New starts, earlier full sources already exposed;
normalization modes can share words and are not independent source replications.
No unavailable-text replacement, truncation or retry of keys/seeds.

For each plant allocate83code labels among occurring characters:minimum2each,
then greedily maximize frequency/(count+1), adding only while count<frequency.
The initial minimum can exceed a singleton character's frequency; unused
carriers are explicitly allowed, not forced into an impossible coverage gate.
Shuffle labels once. Choose code uniformly from a character's pool except
code=2*previousraw after the first symbol. Invert the recipe exactly. At most
100carrier draws must observe all83RAW labels (not all83codes); otherwise
UNKNOWN_CARRIER, no replacement. Record observed code counts/attempts/key hashes.

Both fresh plants per mode must finish, recover>=90%training AND suffix
characters and beat constants on both splits. Unchanged N06language-sanity
test must pass. Failed gates forbid Noita/control fitting for that mode;
heuristic failure excludes neither this cipher nor any language.

16global raw-label permutations fixing0, shared across modes, drawn BEFORE
fitting. They preserve ALL literal copies, equality/isomorph patterns, lengths,
histogram shapes, full alphabet and no doubles. Permute BEFORE applying codec.
Each actual draw must change the derived stream AND not be absorbed by one
global code relabeling on observed cells; stop UNKNOWN_CONTROL if degenerate,
do not resample. Scalar multiplication fixing0 is a class invariance; arbitrary
nonlinear raw renaming is not generally one. These are retrospective numeric-
structure sensitivities, not p-values. Full copies/overlaps are not replications.

## Verification, budget and stop

Seed2026102724;modes add10000*index;plant/fit100+i;sanity200;targetfit300;
rawcontrolpermutation base+400+i;controlfit500+i. At most8gate+4target+64control
fits=76fits/152million proposals. No other feedback coefficient/step/header/
language-source variant after evaluation, no isolated fragments as plaintext.

Before fitting: cached N06mechanics tests,100full-sized random codec/inverse/
reset/split checks, published26alphabet example, exact sum-vs-difference partition
counterexample, all resource/plant preflights and16control invariants/nonglobal
code-equivalence checks. Independent checker imports no optimizer: construct
the full83x83tableau by cyclic row rotation, decode by lookup and encrypt by
inverse row lookup; regenerate all sources/plants/controls; verify frozen
keys/text/scores/constants/recovery/UNKNOWN/admission/seed/budget records with
the scalar N06Counter model. Preserve original reports after evaluation.

A lead requires coherent COMPLETE language output AND frozen-suffix score
above ALL16same-budget controls, then independently evidenced historical/key/
meaning/prediction validation. Score, source analogy or calibration alone is
not a solution. Record input/source/code/model/key hashes and nominal83log2(L)
map cost before source/carrier/selection costs; append ledger and run python -B
verify.py. Full puzzle recovery remains the active goal, not a narrowed test.

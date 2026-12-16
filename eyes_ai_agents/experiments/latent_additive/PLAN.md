# N364 — one-register latent additive feedback

Frozen before fitting. Motivation: the user's simple hand-operation / small-state-machine
prior, not a supplied recipe or authenticated construction clue. No mechanism, language,
alphabet, or plaintext is established. N07/N123 use previous ciphertext; N25 uses
current plus previous ciphertext. This model instead feeds back the decoded latent code.

## Model and falsifier

Over F83, decode z_i = c_i - z_(i-1), then store z_i. A shared unknown
83-entry homophonic map F sends z to a character. Inverse: c_i=z_i+z_(i-1).
For h0, reset z_previous=0 and process every raw cell. For h1, raw[0] is a
transmitted latent primer: initialize z_previous=raw[0], then process raw[1:].
No unknown primer/order, coefficient, phase, sign, clock, dictionary crib, or
extra transform search. Different h framings are two declared hypotheses.
One-register arithmetic is the entire state mechanism; F is stationary.

No-adjacent raw cells are NOT guaranteed for arbitrary plaintext/carriers. For
planted encodings choose a code whose emitted raw cell differs from previous raw.
For i>=2 this forbids z_i=z_(i-2). At most one code is forbidden, including the
h1 first-cell comparison with the transmitted primer. Two aliases per occurring
character suffice. No all-83 coverage conditioning, retries, or resampling keys.

A coherent full text plus consistent frozen suffix behavior is a lead, requiring
separate validation. Incoherent outputs park this bounded decoder/search, not a
formal model or language exclusion. UNKNOWN and failed calibration are not exclusions.

## Budget, recovery, controls, split

Sole corpus data/corpus.json, all1036 raw cells. Coordinates raw zero-based,
header-inclusive, half-open. Each panel's training raw range ends at floor(2n/3);
carry state into suffix. h0:688 train characters; h1:679; both348 reserved.
The whole corpus and source prose were previously exposed: retrospective validation.

Unchanged N282 EN37/FI40 models (letters, digits, space), first70% cached source;
not alphabet/language evidence. Eight plants: two keys/carriers per language/framing,
prose from final20% at offsets21000 and24000. Full nine-panel lengths; h1 primer
is random per panel. Minimum two aliases per occurring character, then frequency
allocation to83. Fresh fixed seeds364001+10000*language+100*h+index. Plant fit
seeds364100+10000*language+100*h+10*index. No planting from target outputs.
Both plants must recover >=90% of348 reserved characters to admit actual/control
fits in that language/framing. This calibrates text recovery, not all map entries.

Every admitted fit:8 restarts x250000 nominal annealing moves, same N282 objective,
temperature15->0.5,80%replacement/20%swap. Select on training only, write frozen map,
then score/display suffix.600s fit safety limit -> UNKNOWN. Maximum16fits,
128starts,32million nominal moves. Actual seeds364500+10000*language+100*h;
control adds10. No additional variants after evaluation.

One globally shared raw permutation fixes0, shuffles1..82 with seed364201.
It preserves every raw equality/copy/isomorph, histograms up to relabeling, lengths,
and no adjacent duplicates. Scalar raw multiplication is a gauge of this model;
verify this permutation is not scalar, and that its derived streams cannot be
absorbed by one global latent relabeling in either framing. Stop if degenerate,
no resampling. Control does not preserve every derived nuisance; one comparator
is sensitivity analysis, not a null distribution or p-value. Equal budget/selection.

## Checks and stop

Before fitting: exhaustive small-field inverse checks; independent closed-form
alternating-sum checks; additive-feedback versus previous-ciphertext counterexample;
all source lengths and carrier/no-double conditions; control checks above. After:
independent alternating-sum decoder (no producer import), pinned Counter-built dense
language model hashes and scalar scores for all restart maps, frozen selection within
1e-6 tolerance, exact outputs, source offsets in corpus order, inverse plants,
carrier allocation and seed regeneration, key/input/code hashes. No claim to audit
every annealing proposal or global optimality. Read all complete admitted outputs.
Record terminal statuses and ledger entry, update only ledger manifest hash,
run python -B verify.py. Old workspace remains read-only and unexecuted.

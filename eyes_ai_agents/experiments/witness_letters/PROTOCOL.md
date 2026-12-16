# N34 — frozen B03witness, unknown bijective English letter assignment

## Why this candidate, scope and falsifier

B03's complete26-operation witness has not been shown to have plaintext meaning.
Audit the ACTUALretained key before more model variants. Its bytes match the
archived `first_26_verified.json`, SHA256
b6f3b1c950d62f5523f3394a20126da6fe248b419c5407555946c5edde641932.
The old table verifier derives selectors from current deck positions and checks
full replay; it does not recover letters or authenticate the table's author.
The retained key includes clipboard_sha256
513ff22bf0bcb5822e3f8cc28463e03f82515e304240f9f426ff4d2daa1cb216,
but the original pasted bytes and authenticated source are not supplied here.
Its source remains "user-provided community table; authorship unverified". No documented absence
of earlier crib use or full-corpus selection can be established. Old code is
read-only provenance evidence, NEVERan executable dependency.

Freeze EXACTLYthat shared26-operation/identity-reset key. For each canonical
ciphertext derive selectors by current required-card position matching the
distinct operation heads, apply the selected permutation, emit its top card.
Check independent full forward replay against data/corpus.json, not a substituted
witness copy. No operation/deck fit, completion, header exception or key retuning.
Hypothesis: one UNKNOWN BIJECTION from these26selectors to English lettersa-z
makes all nine panels meaningful. English/letters-only is a single hypothesis,
not established language/alphabet. No space/header/language variants afterward
to rescue a failed evaluated candidate. Failure is not a language/deck exclusion.

Falsifier: supplied-key/substitution plants fail recovery, or the actual frozen
candidate yields incoherent full text or no distinguishing conditional language
generalization. A high score, fragment or compatibility replay is insufficient.
Even coherent text would still require provenance and separately distinguishing
historical-mechanism evidence before calling the overall goal solved.

## Language resource and objective

Existing N06cached Gutenberg1661English source SHA256
922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0.
Use N06`en_letters` normalization (hash
3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331),
first70percent302023characters, frozen order3backoff Markov scorer and monogram
KL penalty as implemented in the small92-line N06language.py. Model hash
9c1d7dd7a1940577214f599c1739480704e170f4383e36df09b2c881c92baad0.
Reuse this pinned resource builder only, not a large old research framework.
Independent scalar scorer/resource-count reconstruction must match it.

Only first floor(2*n/3)selectors per panel fit the letter assignment,688total.
Freeze the best training-only assignment before evaluating348suffixes and all
full texts. Cuts are zero-based/header-inclusive/half-open. ALL1036canonical
Noita symbols are loaded unchanged, including first cells. The B03key ALREADY
fits the entire corpus; this suffix split tests ONLYthe additional letter map,
not historical/GAKkey prediction. Entire target was previously exposed; all
evaluation is retrospective/post-selection, never a blind decryption validation.

## Explicit search budget and fixed initialization

8restarts x250000uniform distinct-selector swaps per fit; temperature15->0.5
geometrically. Start0pairs descending training selector counts with descending
language unigrams, ties smallest index. Later starts apply12seeded uniformly
chosen distinct-selector swaps to that same frequency-ranked map. Annealing
inputs are generated with NumPyRandomState/MT19937, bounded arrays; increment
exactly once per proposal. Retain first strict best per restart; select highest
training score, ties earliest. No suffix-selected key or early first-place exit.
600second safety checked BEFOREeach restart, not a hard in-kernel timeout;
incomplete fits UNKNOWN, not exclusions. Exact maximum25fits/50million proposals.

Seed2026102834. Plant keys base+100+i, plant fit base+500+i, targetfit base+600,
control permutations base+400+i, controlfits base+700+i, restart seeds+1000*r.
Perturbation PythonRandom; annealing RandomState generates first selector,
offset1..25for second, acceptance uniforms, in that order.

## Recovery gates

Eight fresh1,036character English-letter passages at normalized offsets
302023+5000+7000*i, outside language training. Preflight all source lengths.
Each gets26fresh random83permutations with DISTINCTNONZEROheads and identity
reset, plus a random bijective character-to-selector map. Nonzero heads forbid
raw doubles. Decode selectors from the generated ciphertext using the supplied
mechanical key, then recover ONLYthe unknown letter assignment. It is NOTan
unknown-GAKkey recovery test. Do not replace seeds/texts/missing alphabet labels.
Require >=90%character accuracy on both training and suffix in EACHplant before
any target/control letter fitting. Exact full-map recovery is diagnostic only.

Before full fits:64tiny actual-deck inverse/forward roundtrips and impossible
head negatives;100random swap delta/cache versus direct scalar score checks;
32short independently replayed Metropolis schedules; explicit restart/proposal
budget fixtures and model resource/scalar checks. Keep all failures/UNKNOWNs.

## Matched conditional controls and limitation

16independent panel-local selector bijections. Preserve EVERYwithin-panel
equality pattern/overlap, sequence length and histogram shape. They admit the
EXACTsame raw ciphertexts/context values under corresponding panel-local row
reindexings of the frozen mechanical operations. Thus this is a test of a
COMMONletter assignment to the fixed global row identifiers versus panel-local
assignments, not random raw messages or newly fitted shared GAKkeys. The raw
Noita corpus itself is unchanged. Check literal replay for every control.
These controls are CONDITIONALdecoded-stream comparisons, NOTa generative null
or validation of the original key's full-corpus fitting/selection history.
Do not use global renamings as statistical nulls; verify their exact joint
map/score invariance separately. Apply same maximum fitting/selection budget
to every admitted control. Report suffix scores/rank descriptively, not p-values
or a solution. Inspect ALLnine target texts, not selected fragments.

## Evidence

Record key/corpus/selector/resource/code/schedule hashes, operation-use counts,
unknown provenance/crib exposure, full texts, budgets, every gate and control.
Independent checker imports no fitter/optimizer: separate inverse-position
decoder, forward deck replay, scalar Markov scoring, source/plant regeneration,
all restart keys/selection/budgets and control row-reindexing replay. Append
ledger and run python -B verify.py. Full goal deliverables (historical key,
meaningful nine-panel plaintext, distinguishing independent replay) remain
unachieved unless each is actually supported; do not equate this subtest to them.

### Pre-full-fit implementation repairs

The first preflight exited1during Numba compilation: a generator expression
inside `sum` was unsupported (`use of yield in a closure`). No full-sized fit
or target evaluation had run. Replace that initial monogram summation with an
explicit26iteration loop, without changing objective, search, seeds or budget.
Rerun the entire preflight; do not count the failed compilation as a passed gate.
The provenance note was also corrected before fitting: clipboard_sha256IS
present, while its original pasted bytes/authenticated source remain missing.
A second preflight exited1while compiling the zipped cache array comprehension
(`Unsupported iterator found in array comprehension`). Preallocate and fill
that same cache explicitly. Again no fit had run; all semantics/budgets remain
unchanged and all preflight gates must rerun cleanly.

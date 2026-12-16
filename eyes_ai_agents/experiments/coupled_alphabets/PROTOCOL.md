# N28 — two coupled self-modifying alphabets, fixed numeric cipher order

## Classical source, exact model and gauge

Moshe Rubin, Chaocipher Revealed: The Algorithm (2010), describes two evolving
alphabets and a published26letter test vector. Cache the primary paper with
URL/hash, never execute its code appendix. Classical-source motivation is NOT
evidence that Noita used this method. No matching experiment exists in ledger
N01–N27. This is not a clock/phase/support repair of N27or an N26memory variant.

Freeze ONE83symbol adaptation. At each panel reset cipher(left) and code(right)
lists to[0..82]. All first symbols are included. At each ciphertext raw c:

1. r=index of c in left; emit code=right[r]; plaintext=F(code).
2. Rotate both lists left by r.
3. Left: remove index1and insert it at index41.
4. Right: rotate left once more; remove index2and insert at index41.

F is one shared arbitrary83entry character map. No free cipher ordering,
phase, reversal, nadir, memory length, header/IV exception, crib/alignment or
additional state. Index41=floor(83/2)is a predeclared ODD-alphabet adaptation,
not a property of Byrne's original26letter system. The26letter mechanics test
uses the original nadir13and published initial alphabets.

Any permutation of initial RIGHT labels can be absorbed in F, since all state
updates depend only on positions, not right-label arithmetic. Prove/test this
equivariance before fitting; fixing right identity loses no character-map
generality. Fixing LEFT numeric order is instead a real unverified restriction;
no arbitrary-key exclusion or recovered historical wheel can follow.

Forward encoding chooses a code from F's preimage, locates it in right, emits
left at the same index, and performs the same update. The code/raw transform
is reversible for fixed initial wheels. No-double raw streams are NOT automatic;
the carrier must avoid the code currently aligned with the previous raw label.
Minimum2carriers per occurring character always leaves a legal choice.

## Data, inference, exposure and falsifier

data/corpus.json remains the sole analysis input, all1036symbols unchanged,
positions zero-based/header-inclusive/half-open. Decode complete streams,
retaining both states across scoring boundaries. Fit first floor(2*n/3)cells
per panel (688total), freeze highest-training-score F, then evaluate348suffix
cells. All target values were previously exposed: retrospective, not blind.

Unchanged N06EN/FI space/letter alphabets/resources, first70%language training,
Markov-plus-KL score,8x250000proposals,temperature15->0.5,80%reassignment/20%swap,
600second safety limit per fit. Identical budget/selection for every plant,
target and control. Timeout/capability failure is UNKNOWN, not exclusion.

Both fresh plants per mode must finish, recover>=90%training AND suffix
characters and beat constants on BOTH splits; unchanged N06language-sanity
gate also required. Otherwise no target/control fits for that mode. No larger
budget/alternate key/source passage after evaluation. A lead requires coherent
COMPLETE messages AND frozen suffix score above ALL16same-budget controls,
then independent historical/meaning/prediction validation. Scores or fragments
alone do not recover a solution.

## Plants, controls and budget

Preflight all8full1036character passages BEFORE fitting: final20%resource band
offsets16500/19500. Prior full resources were exposed; normalized modes can
share words and are not independent source replications. No truncation/text
replacement. Allocate83code labels: minimum2per occurring character, then
greedily maximize frequency/(count+1), adding while count<frequency. Unused
code entries are allowed. Shuffle labels once; choose uniformly from each
character's pool after excluding the one code aligned with previous raw.
Try at most100carrier draws to visit all83RAW labels; otherwise UNKNOWN_CARRIER,
no replacement seed/key/text. Record observed code counts and attempts. Accuracy
is not full83entry-key recovery.

Draw16global raw-label permutations BEFORE fits, shared across modes. Preserve
all literal copies, equality/isomorph patterns, lengths, histogram shapes,
alphabet coverage and no doubles. Apply before the coupled-wheel codec, with
the same fixed numeric initial wheels. Each actual draw must change codes and
not be absorbed by one global code renaming on observed cells; otherwise
UNKNOWN_CONTROL/no resampling. These are numeric-initial-order sensitivities,
not p-values. Overlapping windows are not independent replications.

Seed2026102727; mode adds10000*index; plant/fit100+i; sanity200; target300;
raw permutation400+i; controlfit500+i. At most76fits/152million proposals.
No changed insertion/nadir/initial-cipher ordering/orientation/header variant
after evaluation. Report map cost83log2(L), before source/carrier/model costs.

## Independent verification and stop

Before fitting: published26alphabet example;100full-sized random raw/code
roundtrips and prefix/reset checks; independent glyph-to-position update
implementation vs runner's rotate/pop/insert lists; right-label permutation
gauge tests including adjusted F; all8resource/carrier replay/status checks;
16actual control non-equivalences; unchanged N06score/cache tests.

Independent checker imports no optimizer: position-array wheel updates,
inverse lookup, resource/plant/control regeneration, frozen F/key/text hashes,
scalar Counter scores/constants, accuracies, seeds/restarts/budgets/admission
and control ranks. Preserve original reports. State UNKNOWN separately, inspect
every admitted complete target output, append ledger and run python -B verify.py.
The actual full solving objective remains mechanism/key/all9meaningful panels
and independent distinguishing validation, not success of this experiment.

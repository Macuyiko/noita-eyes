# N53 — exact known-source mixed-autokey recovery capability

## Model, reason and falsifier

N23/N24/N36/N38failed blind unknown-alphabet recovery; preserve those failures.
Test a substantively different method using known-source plaintext candidates,
not another neighborhood, timeout increase or revised entropy objective.

Hypothesis: q is an arbitrary shared permutation0..82, q0=0,q1=1; each English
letter has a distinct nonzero increment s[0..25]. At each ordinary cell:
q(current)-q(previous)=s(letter)mod83, previous RAW label resets0each panel.
All nine panels are consecutive chunks of one1036letter passage in a source
book. These are hypotheses, not Noita facts. The affine gauge loses no keys.

This experiment is CALIBRATION ONLY: recover hidden source offsets and unknown
q/s on new synthetic encryptions. The pinned Frankenstein book is an available
cross-author method resource, NOT an alleged Eyes plaintext source. NO target
or real-control fit is authorized even if calibration succeeds. It does not
reopen N16's rejected whole-game-field source policy or N51's source-audit budget.

For a source-offset candidate, every raw label's first occurrence supplies its
q-coordinate as a linear form in s: sum of letter increments from panel start.
Repeated labels equate those forms; q0=0,q1=1 supply fixed-value constraints.
Thus only26unknowns remain. Reject an inconsistent system exactly. Also reject
if two observed q-coordinates, two s-values, or an s-value and0are FORCED equal.
Survivors with free forms remain LINEAR_UNKNOWN, not compatible/excluded. No
enumeration of free assignments. A candidate with determined all83q-values and
determined used s-values gives an actual frozen key on its learned support.

## Resources, fixed candidates and exposure

Use existing exact Frankenstein bytes at
experiments/reserve_plaintext/resources/frankenstein.txt, SHA256
2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42.
Use the N44normalization: decodeUTF8sig, remove Gutenberg START/END wrapper,
NFC lowercase, retainASCIIa..z. Expected332392letters/hash
63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433.
Scan EVERY1036letter start0..331356inclusive, increasing, including duplicates.
No clipping/padding/alternate normalizer/candidate selection by suffix.

Four negative-source plants use the existing Holmes source
experiments/homophonic_language/resources/en.txt, SHA256
922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0.
Normalize by the SAME wrapper/NFC/ASCII rules. New keys and passages, but source
resources and some text were exposed in earlier calibration; no unseen-author
or unseen-language claim. These negatives are genuine cipher encryptions from
another book, NOT cipher exclusions or randomized destroyed-context controls.

## Training/evaluation and plants

Canonical nine lengths99,103,118,102,137,124,119,120,114; panel order
E1,W1,E2,W2,E3,W3,E4,W4,E5. Only firstfloor(2n/3)raw/source cells per panel enter
equations (688total); source candidate indices retain the gaps for348suffix
cells. Freeze the FIRST surviving source offset, no suffix tie breaking and no
retry if its key is ambiguous/wrong. Decode suffix increments using frozen q/s;
unknown learned support must be reported, not filled from source suffix text.

Seed(role,i)=first4SHA256bytes big-endian of N53|2026102953|role|i masked31bits.
Each plant Random(seed('plant',i))draws q=[0,1]+sample(2..82,81), then26distinct
nonzero increments sample(1..82,26), then its source offset via randrange:
positive i0..7 from the FULL Frankenstein range; negative i8..11 from the FULL
Holmes range. No resampling/replacement. Generate all1036cells by coordinate
running sums and qinverse, resetting raw0per panel. Retain exact full key,
raw/plaintext/source/offset hashes and prior-exposure limitations. Verify key
hash uniqueness within new plants before fitting. A random namespace alone is
not independent historical provenance.

For all8positives require selected true offset, exact all83normalized q,
exact s for every prefix-observed letter, all determined qdistinct0..82 and
nonzero distinct determined s, >=90percent suffix CHARACTER accuracy with
unknowns counted wrong, and complete budget. Missing prefix raw coverage yields
UNKNOWN_COVERAGE/no fit; absent letters' increments remain UNKNOWN. Any failed
gate stays failed; it forbids a later target fit under this record regardless.
Negative-source plants get the SAME complete source scan and first-survivor
rule; report any survivors, not a mandatory negative success assumption.

## Exact work and implementation checks

Maximum400000source offsets PER plant; actual planned331357per fit, at most
12fits/3976284candidate tests. No solver/wall/conflict cap is claimed: finite
offset count and finite26variable elimination per test bound work. No restarts,
extra plants, alternate ordering, source windows or hyperparameters after results.
Use NumPy2.5.4/Numba0.68.1if needed, recorded binary/source hashes. The scanner
must check every candidate; no early return on the planted/source-known offset.

Producer: fixed forward-pivot modular row elimination, constraint rows in panel/
cell order. Independent checker: reverse variable pivot order plus independently
derived equality rows from a direct107variable q/s linear system, not imported
scanner logic. Both must agree on ALL candidate survivors and rejection totals;
checks are additional verification, not selected search attempts. Record their
work separately. Recover keys/letter predictions independently by actual wheel
coordinates, not only matrix agreement. Unknowns are not exclusions.

Before full scans:128tiny random GF5systems match exhaustive solutions;64known
small-modulus mixed-autokey/source-candidate cases match exhaustive permutations/
increments at degree5/alphabet2; invalid budget0/1/exhaustion handling, source
hash/schema, zero/duplicate increments and qcollision fixtures. Include source-
suffix changes proving training-only equations/selection. Failure means preserve
preflight and run zero full fits. Preflight initially uses only independently
constructed cases, no Noita equations.

## Outputs and full-goal boundary

Save preflight, all raw/source/key inputs, selected/frozen keys, exact candidate
counts, elimination/rejection/survivor summaries, complete selected outputs,
independent audit and limitations. Validate data/corpus.json hash/full1036shape
ONLY: sole analysis corpus unchanged, zero-based/header-inclusive/half-open,
zero target/control equations, fits or plaintext claims. Append scoped ledger,
review only ledger manifest update, run python -B verify.py.

This is neither full unknown-language recovery nor evidence for a Frankenstein
Eyes plaintext. Even a pass needs a separately justified source hypothesis and
frozen experiment before real source fitting. The active full objective remains
historical mechanism/key, meaningful complete nine-panel plaintext and
independently distinguishing validation, not merely this calibration task.

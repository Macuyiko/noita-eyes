# N41 — conditional reserve-cycle key recovery by whole-deck assignment

## Purpose and model

N40 excludes long output-position cycles under cap30, but does not exclude a
base FIXING output position0 and cycling the82reserve positions. Test an actual
recovery algorithm for that surviving architecture, not a larger N38budget or
an interpretation of a surviving bound as a key. No historical model is assumed.

Each panel resets one unknown83card deck. Select nonzero rank h=1..82, swap
positions0/h, emit the new top, then move EVERYreserve card one position forward
cyclically, fixing top0. There are26distinct active selectors, one per English
letter. Same initial deck/active set for all panels; all first cells ordinary.
No extra updates, homophones, exception, plaintext alignment or supplied words.

This FIRST capability stage supplies the true initial TOP CARD H to the fitter.
That is a genuine partial mechanical key, not an observed Noita fact. Recover
the other82positions conditional on it. Even perfect success does NOTauthorize
Noita/unknown-H/translation/language/control fitting. Such work needs a separate
full-key calibration/protocol. Failure remains recovery UNKNOWN, not exclusion.

## Exact token reduction and gauge

Initially attach token c to every raw card c except H, and no token to top H.
At time t, observed non-top card c owns some initial-reserve token b. The current
selector is `1+(q_b+t) mod82`, where q_b is that token's initial reserve index.
Transfer token b to the old top card, remove it from c, and set top=c. No other
token changes. Thus ciphertext plus H determines every token/time pair BEFORE
unknown reserve positions are fitted. A top-equal output requires selector0 and
is incompatible with this nonzero model; reject explicitly.

Training gives per-token time-residue multisets. Choose anchor token with most
DISTINCT residues, then most occurrences, then smallest raw label. Fix q_anchor=0
by a common cyclic shift of all reserve positions AND active selector indices.
This is a gauge, not a fitted plaintext label. The anchor's residue set A MUST
be included in the normalized active set U. If |A|>26 return UNKNOWN_BOUND/no fit.

## New global block algorithm and hard budget

Use8restarts x50alternations per fit, even after zero training error. At restart
r, Random(fitseed+1000*r) chooses uniformly26-|A| extra residues from the sorted
complement of A; include every anchor residue. No language/score-based starts.

Given U, cost C[b,p] is the number of TRAININGoccurrences of token b whose
`(p+t) mod82` falls outside U. Force anchor->0 and solve the entire remaining
81x81minimum-cost bijective assignment using SciPy1.18.1linear_sum_assignment
(NumPy2.5.4). Backend tie choices are frozen by the pinned version, not a
lexicographic-optimum claim. All costs are exact small integers.

Given that complete q, choose U containing A plus the26-|A| remaining residues
with greatest decoded training counts, ties smaller residue. This exactly
minimizes training errors conditional on q and A. Each of the two steps must
not increase errors relative to the preceding feasible state. Ties/plateaus
are permitted; this is not N38's entropy or strict-ascent algorithm. No support
penalty, temperature, fitted weight or suffix selection. Freeze the state with
fewest errors, ties earliest restart then earliest iteration.

Keep every iteration's q,U, assignment/error counts, matrix/histogram hashes
and ordered stream digest. Maximum64restarts/3,200global assignments across8
plants. These are not effort-equivalent to swaps or8labelDPblocks. A600second
safety check BEFOREeach restart preserves UNKNOWN and all partial records.

## Fresh conditional plants and frozen gates

Seed2026102841. Use the pinned N06English source (raw SHA256
922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0;
normalized3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331).
Fresh1,036letter passages at200000+1200*i, i=0..7; preflight all lengths.
This is within the already exposed source/training text, NOT a language holdout.
No language model is loaded or scored; source letters only generate new keys/
rank streams. No source replacement or key/carrier retry.

Per plant Random(base+100+i): uniform initial83card permutation, then26distinct
selectors from1..82. Use canonical panel lengths and reset the same deck per
panel. Supply H plus RAWPREFIX ONLYto fitting; never supply letters, selector
set, reserve ordering, suffix or oracle keys. Require full raw83coverage or
UNKNOWN_COVERAGE/no fit. Record prefix coverage and all unobserved tokens.

Train on each panel's first floor(2*n/3)cells (688total); freeze selection before
suffix diagnosis. Gate ALL8: finish; zero prefix errors; recover ALL82normalized
reserve positions EXACTLYconditional on supplied H and the anchor gauge; at
least90%of348suffix selectors lie in frozen U. High membership is not key/text
accuracy. Require independent full iteration replay/audit. An exact q does not
establish a letter map, unseen selector meaning or historical mechanism.

Record no-refit oracle q/U training and suffix histograms/errors, exact agreement,
true training support and selected mask coverage; no oracle rescue. No target
fit EVENif every gate passes. Canonical Noita all1,036cells is loaded unchanged
only for integrity/shape checks from data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates zero-based/header-inclusive/half-open. All target data were exposed.

## Preflight and independent validation

Freeze these fixtures before evaluation; no method repair via changed seeds.

- Degree5: all120initial decks x4^4nonzero selector words length4 =30,720cases;
  verify literal deck vs token/clock decoding every cell. Sixteen selector0/
  top-equal negatives are rejected, not silently coded as nonzero.
- Random(base+20000):128nonnegative integer matrices, sizes2+i%5, entries0..20.
  Exhaust all assignments and compare selected objective to exact oracle.
  Independently certify optimality via integer difference-graph dual potentials.
- Random(base+21000):128degree9fixtures, random initial deck,3active nonzero
  selectors,3panels of length12; verify token tables, every cost entry and
 8random q/mask direct error counts, plus the anchor gauge and locked set.
- Random(base+22000):32degree11fixtures, random deck,4active nonzero selectors,
 3panels length25.3restarts x7iterations with fitseedbase+23000+i; independently
 replay every global optimum, mask step, monotonicity, selection and digest.
 First fixture separately checks exactly3x7=21global assignments with seed
 base+24000, plus zero-deadline UNKNOWN preserving zero work. No wall cap on
 these short checks. Fixed fixtures generate deck, active set, then inputs.

Independent checker imports NOproducer/fitter/Hungarian code. Regenerate plants
with position tables; maintain inverse token ownership; construct costs directly
from occurrence lists; verify each stored global assignment's exact optimality
using Bellman-Ford difference constraints and an integer dual equality, rather
than trusting backend ties. Recompute every histogram/mask/error/selection and
full digest. This validates the SAMEfrozen stream, not extra selected fits.
Sixteen full raw renamings per plant transform H and the supplied physical key;
verify full mechanics/copy equality up to bijection, not optimizer equivariance
or a statistical null. No fitted controls exist in this synthetic-only stage.

Record exact input/key/code/dependency hashes and every failure/UNKNOWN. Preserve
N38/N40. Append ledger and run python -B verify.py. Conditional structural
recovery/calibration/green tests are not the overall goal: historical full key,
meaningful nine-panel plaintext and independently distinguishing evidence remain.

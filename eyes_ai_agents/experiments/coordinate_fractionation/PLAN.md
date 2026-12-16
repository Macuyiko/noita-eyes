# Direct three-coordinate fractionation gate

Model: treat each canonical symbol as its literal three base5 digits.
In each block of p tokens, transpose the p-by3 coordinate matrix:
mix=read columns then regroup in triples; unmix=read row-major stream
as three length-p columns then form triples. Test both directions and
each of six permutations of the incoming coordinate axes. Last blocks
use their true lengths. One common p and rule across all panels.

Both first-symbol-ordinary and external-position0 conventions are explicit.
Periods1..137 cover every distinct positive block length because no panel
exceeds137 tokens. Total2starts*2directions*6axes*137=3288 profiles/dataset.
Plaintext uses one injectively labeled subset of the125 possible triples,
size<=37. A plaintext cube's letter names need not be known for a support
bound; no homophones, arbitrary ciphertext chart, feedback, block-offset
key, dynamic period, row reordering, crib or passage equality is fitted.

Falsifier: every profile needs>37 distinct inverse symbols over the full
corpus. That excludes only this literal-coordinate/direct-alphabet family.
Passing the support bound is necessary, not a key or plaintext recovery.
Unknown global uniform five-digit naming is irrelevant: its bijection
commutes with digit rearrangement and preserves decoded support size.

Budget: one exhaustive pass per dataset,120 seconds total producer cap.
Datasets: actual; first4 N759 controls (all the same scan/selection budget);
one fresh37-cell planted fractionation source, seed764000, period13,
ordinary-first, mix/identity axes. Plant plaintext uses full9-panel lengths,
source ciphertext may use0..124; never substitute it for the83-symbol corpus.
Plant and controls saved before scoring. No sampled search or solver.

Evaluation: full-corpus support for exact scope, all target data exposed.
Additionally select the minimum-support profile using first6 panels only,
tiebreak enumeration order, then freeze its decoded alphabet and count
last3-panel outside-alphabet cells. This is retrospective panel evaluation,
not genuinely unseen data. Plant must pass the37-support criterion and
frozen alphabet continuation; does not require original axis/key identity.
No tuning after results. Independent checker implements index permutations,
repeats all scans and direct synthetic forward/inverse replay. Record exact
input/plan/code/key hashes, canonical zero-based/header-inclusive/half-open
coordinates and explicit external-position0 cell count.

Motivation is the directly observed three-coordinate glyph representation,
not evidence of a historical Trifid-family mechanism. N326's whole-token
native-column route and N447's separable state shuffles are different scopes.

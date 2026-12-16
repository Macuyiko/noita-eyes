# Short common-pivot pair cipher: illustrative construction, not an Eyes fit

Thirteen distinct cards occupy positions0..12. Position0 is a pivot.
An input chooses two nonpivot positions i<j. Emit an eye labeling the
unordered pair of card identities at those positions, then cycle the
pivot and those two cards:

```text
emit pair_label[{state[i],state[j]}]
state[0], state[i], state[j] = state[i], state[j], state[0]
```

There are66 possible input head-pairs and78 possible output identity-pairs.
Distinct head-pairs decode uniquely from the known state and pair-label
chart. The update is a three-cycle, with an explicit inverse. One emitted
card moves into the excluded pivot, so the same output pair cannot occur
on the next pair input. No arbitrary per-letter permutation table is needed.

To reach83 output types, the prototype adds five static auxiliary labels,
each with its own identity-update input. Those inputs decode uniquely.
Two consecutive identical auxiliary inputs DO emit the same eye; the
prototype does not guarantee universal no-doubles for those five inputs.
This is a material limitation, not something silently conditioned away.
Uniform test inputs include such auxiliary doubles (nine in the recorded
first traces); none are pair-branch doubles. Natural spacing/punctuation
would be a plaintext hypothesis, not an established remedy.

Fixed position updates imply that two initial card permutations stay
related by one vertex relabeling under any common input word. That induces
one relabeling of all78 pair eyes while fixing the five auxiliary labels,
so the complete output strings are perfectly isomorphic. This guarantee
does not make arbitrary observed isomorphs repeated input words.

All common-pivot three-cycles generate A13. A three-cycle(a,b,c) not using
the pivot can be expressed as(0,a,b)(0,b,c); inverses of a primitive update
are obtained by repeating it twice. Large group order therefore does not
require a complicated algorithm. A37-input instance can restrict to the
first32 lexicographic head-pairs plus five auxiliaries. Those pairs include
a connected star on the twelve nonpivot positions, sufficient to generate
A13. This is an available size, not a recovered language alphabet.

The full71-input prototype in pivot.py is checked on16 fixed-seed random
charts, two starts each and500 unconditioned inputs:16000 known-key steps.
It verifies forward inverse-read, backward state recovery and equality-
pattern isomorphism. audit.py independently reproduces all outputs through
identity-to-position maps and a numerical triangular pair-rank formula.
These are post-result illustrative mechanics checks, not a preregistered
target recovery experiment or unknown-chart calibration.

For an actual fit under the four selected word hypotheses, the five static
auxiliary eyes must come from the13 labels fixed by every observed map:
{1,2,14,27,28,32,35,36,39,48,52,58,82}. No five are selected as actual
auxiliaries. CHART_PLAN.md tests a simple packed pair-index chart (pair
indices0..77,auxiliary indices78..82) under all affine mod83 relabelings.
None qualifies: the candidate set contains no five-term arithmetic
progression modulo83. Arbitrary keyed pair-label charts remain open.

No initial state, output chart, input-to-character map, actual ciphertext
fit or plaintext has been recovered. The earlier N612-N615 endpoint/graph
recovery failures are unchanged. This example answers the construction
question and gives a particular short update rule to calibrate if a
substantively better chart inference becomes available.

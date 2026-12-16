# Testing source text against the Eyes’ repeated cards

The three-slot tree makes a direct prediction about plaintext. Between
consecutive appearances of one ciphertext card, at least one of the two
endpoint inputs must recur in the intervening text. This survives
homophony if every code has a fixed character meaning and each character
uses one code per occurrence. It needs neither a specific attachment
chart nor any equal-input interpretation of an isomorph.

## Complete source scan

The scan examines every full-panel contiguous excerpt of the cached
English Grimm, Finnish Grimm, Sherlock Holmes, King James Bible and
Crawford Kalevala texts. Three profiles keep letters only, normalized
word spaces, or visible text with original case, digits and punctuation.
The analysis allows independent source offsets for every panel and starts
the physical model at raw 0, 1 or 3. See the [scan receipt](result.json)
for exact source hashes, normalization hashes, and offset counts.

**E3 and W3 each have zero placements** in all five texts, all three
profiles and all three framings, even using only the condition that allows
homophones. Choosing a separate book for each panel would leave both
uncovered. The result concerns these fixed editions and contiguous
excerpts under this cipher rule. It gives no language identification.

The separate E2 test assumes the 30 proposed input equalities in H1.
Some Bible and Holmes placements reproduce the 30-character repeat at
distance 35 on its own. None also pass the endpoint rules for E2. Across
the five books, the best placement that passed the endpoint constraints
matched at most nine of the 30 H1 pairs.

## The one injective placement and its exact failure

Assuming one code per distinct character, the exact six-cell pattern
catalogue and the component-capacity bound retained one distinct source
placement. It is the visible-text King James Bible at normalized offset
2,541,054 for E5 raw 1, or offset 2,541,056 for raw 3. These refer to the
same alignment. This excerpt uses 34 distinct visible characters in the
raw-1 view. The component test allows the projected groups to merge.

An exact replay model excluded this placement in both framings even with
an arbitrary chart and entry deck. The matched synthetic word passed in
both framings. Short return windows could fit in isolation. In the same
placement, a **20-cell contradiction at E5 raw `[6:26)`** suffices.
Both immediate 19-cell trims fit under explicit physical keys. A second
encoding that tracks the entire deck's slot contents independently
proved the 20-cell contradiction. [Exact replay receipt](replay.json) ·
[Reduced interval receipt](cert.json)

The [audit](audit.json) independently enumerated source offsets, replayed
the saved physical keys, and checked the reduced interval with the second
encoding. The 18 embedded controls include both an injective reading and
a fixed many-to-one recoding of each N1003 word. The sole target corpus
has 1,036 symbols. All observations and source candidates were previously
exposed. Ciphertext coordinates are zero-based and header-inclusive.

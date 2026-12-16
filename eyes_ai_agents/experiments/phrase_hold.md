# N2214. Exactly which single cells the three-panel template determines

All W1, E2 and E1 body cells, zero-based raw 1 to end. Template from N2212 and N2213, selected with all panels already exposed. This is a retrospective identifiability test. No new ciphertext or independent forecast. It says nothing about a particular real plaintext unless the assumed template and cipher properties apply.

## Result

Hold the template fixed. At each of the 317 cells hide its value and supply every other value. The cipher reads one fixed position per input then applies its fixed permutation, from a common initial deck. Require every emitted card to go outside the readable set.

* 72 cells in the shared first 24 body positions are determined by identical input prefixes and common reset.
* 69 more are determined by an equal input interval in which the other occurrence returns to an earlier or later card. Identical slot operations preserve the correspondence between cards, so the target must return to the corresponding card too.
* The remaining 176 have explicit second keys. Each reproduces the other 316 values unchanged and changes the designated cell. W1 has 51 such cells, E2 has 66 and E1 has 59. There are no additional single-cell predictions, including from the hidden S(6)=37 relation with the maps allowed to refit.

These are 317 separate tests. They do not imply that multiple cells can change simultaneously or that all alternative values are possible. Even the 141 determinations reuse the same passages and are not independent confirmations.

## How to verify

phrase_predict checks equal substrings and folds equal slot locations across common forward and inverse actions. Twelve small generated reversible controls check the predictions. Failure of propagation alone cannot prove ambiguity.

phrase_alt and phrase_twin explicitly establish ambiguity. Start from the N2213 21-head key and the second stored variable-head example, respectively. Within each set, fix the exact input tapes for all three messages, the same deck and the same readable positions, even though the template alone would allow more choices. For the latter, all 37 positions occur, there are no adjacent identical inputs, and 17 heads always apply the same one-step rotation. The other 20 permutations may be refitted. These are flexible keys chosen for the construction. No claim is made for simple or seeded shuffles or all nine panels.

The N2213 map equations eliminate seven of the thirteen permutations. Express each required pair as a path in the six remaining permutations U,G,S,N,I,A and their inverses. Merge forced endpoints of equally labeled outgoing and incoming edges. Prefer the reference solution's intermediate values when completing the remaining vertices, then extend each partial bijection and rebuild the physical deck transitions. Test up to 82 alternate labels per site, stopping at one verified change. The construction search is heuristic, while each positive certificate is directly checkable.

Run python -B experiments/phrase_hold.py to audit the saved keys without invoking the map search. It independently reconstructs the template, enumerates prefix and repeat reasons, inverts the slot permutations, checks every possible landing against the readable set, and compares all outputs of 352 counterexamples and two references. JSON records coordinates, reasons, digests and coverage. To regenerate from the N2213 saved keys run phrase_predict.py, phrase_alt.py, phrase_twin.py and phrase_hold.py in that order.

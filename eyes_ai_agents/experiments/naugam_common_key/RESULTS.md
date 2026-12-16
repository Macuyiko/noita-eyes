# Common reset and compact affine initial order

The shared-reset guided search used the supplied fixed
parameters D=33, S=8, K=41. It evaluated each identical
ciphertext prefix only once and imposed no Caboose ties.
Every start fit the first 16 reads of each panel. At the
last calibration stage the selected keys had forbidden
heads on 94/688 distinct edges with raw0 included and
90/570 with raw0 external. The planted controls had
74/688 and 62/570, so full synthetic recovery was not
demonstrated. Neither target key passes the calibration
or frozen reserve. Independent literal per-panel replay
verified all scores, selected keys and prefix lengths.

A separate exact search imposed a compact initial order:
the slot of eye x is a*x+b modulo 83, where a is nonzero.
It enumerated all fixed D,S and all affine deck keys in
both framings, with the largest universally no-double
window for each offset. No target key fits the first
16 reads of all panels. The exact maximum common prefix
depths are five with raw0 included and seven with raw0
external. Both topology-matched affine plants recover the
true parameter tuple and extend through the full panels.
A separate enumeration with explicit starting phases
and literal rotated decks confirms both target maxima.

Allowing arbitrary read-head sets and dropping the
universal no-double rule still requires at least 82
distinct heads for every affine initial order and fixed
offset pair, in either framing. The exact minimum is
attained. The smallest contiguous circular window is
also exactly 82. Requiring a nonzero swap offset leaves
the distinct-head minimum at 82, while fixing D=33 and
S=8 raises it to all 83 heads. Both affine plants have
minimum 41. A separate panel-by-panel exhaustive scan
confirmed the target support minima and literal replay
checked the minimizing witnesses.

These exact bounds concern affine numeric starting
orders. A general permutation as the initial deck
remains open. All 1036 cells were loaded and previously
exposed. Coordinates zero-based, header-inclusive and
half-open. Result files retain exact input and code
hashes. No corpus-wide decipherment or language mapping.

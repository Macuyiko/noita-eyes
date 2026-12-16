# N387. At most two switched input symbols

Use the unchanged N386 four-read cases and N384 full equality list.
The four exceptional input classes must be assigned to at most two symbols.
Enumerate all eight assignments up to renaming for each of 32 orientations.
Merge the classes assigned the same symbol, tying their update permutations.
Every output in a merged affected class must occupy physical slot A or B.
Propagate equal slots through tied updates as in N386. Propagate A/B domains
when a distinct card in the same state already occupies a candidate slot.
Check every slot collision and an empty domain. A survivor is a relaxation
result because a free gate and unresolved A/B domains may remain.

All 256 cases, at most 128 sweeps each. No new fits, no larger exception
counts, no other model changes. Reversible four-card plant and a forced
empty-domain negative. Use one preselected actual case under full label
renaming for invariance. Independently replay anchor, transport and domain
justifications and verify each terminal result. Full 1036 raw cells, raw
zero external by hypothesis, zero-based header-inclusive coordinates.
All inputs exposed, no statistical claims or predictions.

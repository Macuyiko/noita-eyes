# Fixed trigger landing slots and a forced E4/E5 boundary

**At width 27, the proposed common E4/E5 trigger shape forces a
trigger at raw 35 for normal strides 29–35 or 48–54.** This
placement holds for any fixed trigger permutation in that scope.
For strides 29–35, the trigger permutation cannot send the
emitted head-zero label to slot `2s`, where `s` is the stride.

The eight cells E4/E5[32:40) give the contradiction. Label 79
occurs at raw 32 and raw 36. Both columns are heterogeneous,
so neither can share a trigger. A four-step normal translation
for the stated strides makes the two ordinary slot windows
disjoint. The only common-output column between them is raw 35,
which emits 54 and must trigger. Raw 36 and raw 37 are ordinary.
If the trigger carries 54 to slot `2s`, it arrives at head zero
at raw 38. Both panels emit 48 there, so that column cannot trigger.
After the additional ordinary rotation, 54 lies outside the read
window at raw 39, where it must be emitted. The local certificate
starts from any common deck, regardless of earlier history.

For those same stride ranges, raw 38 is itself forced to trigger
whenever `(d−3s) modulo 83` is outside heads 0–26, with `d` the
landing slot and the seven inconsistent combinations removed.
The 54 emitted at raw 35 could otherwise reach raw 39 only by
three ordinary rotations. Direct enumeration of all masks in
the local eight-cell window verified the seven exclusions.

## Full parameter projection

The relaxation allows an arbitrary new deck after every trigger,
with the sole constraint that its previous head-zero label must
appear at the same slot `d` after every trigger. Each ordinary
segment uses one fixed stride. Slot matching and alternating paths
give the exact supported landing slots for a segment. The dynamic
program intersects those supports along complete paths.

| Width | Strides surviving the previous paired-shape test | Landing combinations before the new test | Surviving combinations |
|---:|---:|---:|---:|
| 27 | 26 | 1,456 | 1,449 |
| 37 | 11 | 506 | 506 |

Each of the nine full panels and both shared opening pairs can
have its own arbitrary initial deck in this projection. A retained
stride and landing slot show necessary compatibility with these
separate paths, with no common key or fixed reset map established.
At width 37, neither opening pair has any mandatory trigger
position under this relaxation, even for a fixed landing slot.

The audit independently checks all 462 projections and 906,401
segment alternatives. It explicitly forces 19,580 slots on sampled
segments, exhausts 96 small examples, and retains both planted
landings across all full-panel and shared-opening controls.
Intersecting all paths and removing individual trigger vertices
agree on all 179,860 opening-flag checks. The two planted trigger
landing slots are 59 and 41.

The full 1,036-symbol Eyes corpus was loaded. The nine raw-0 cells
are external by premise. Positions are zero-based, header-inclusive
and half-open. All target data were previously exposed. No language,
plaintext or key is inferred.

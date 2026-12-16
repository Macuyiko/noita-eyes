# Matching Eyes symbols can coexist with different deck states

In the N1193 two-anchor fit, the deck orders stay different through every
matching read in four early forks. The two branches nevertheless use the
same read slot for each matching symbol in scope. The common operation
permutes both decks the same way and preserves the number of slots on
which they disagree.

| Pair | Compared matching reads | Slots that differ throughout |
|---|---|---:|
| E1/W1 | Raw `[29:33)` | 11 |
| E1/W1 | Raw `[37:45)` | 19 |
| E4/E5 | Raw `[25:28)` | 12 |
| E4/E5 | Raw `[29:32)` | 15 |

The second E1/W1 run continues to raw 50 in the ciphertext. The saved
prefix fit covers only raw `[1:45)`, so the table checks eight of those
thirteen matching reads. This is one fitted key with observed physical
states, not a reconstruction of the original deck.

## Exact local rejoin tests

Keep the adjacent anchors 0 and 1, fixed anchor per readable slot, and right
rotation by one. Up to 37 scattered slots are readable, excluding slots
1 and 2. For each isolated test require an arbitrary common deck when
the ciphertext first differs, then compare both full decks at the proposed
join. Those local tests impose no constraints on how that entry deck arose.

| Pair | Divergence | Full join immediately after divergence | Full join after one, two or three matching reads |
|---|---|---|---|
| E1/W1 | Raw `[25:29)` | Infeasible | All three fit |
| E1/W1 | Raw `[33:37)` | Infeasible | All three fit |
| E4/E5 | Raw `[21:25)` | Infeasible | All three fit |
| E4/E5 | Raw `[28:29)` | Infeasible | All three fit |

If the first matching read leads into equal decks in any of these local
cases, the two read slots must differ. Otherwise the same fixed invertible
operation would act on both decks, which would imply they were already
equal before the read. Their anchors agree because the shared emitted
card ends in its anchor's landing slot in both decks. Thus a literal match
can be either a shared input or a different input, even within this fixed
reversible rule. Which conclusion follows depends on the deck equality
hypothesis.

The first two delayed joins can coexist through the intervening common
ciphertext in each pair, with a single local deck and policy. The
[extension plan](JOINT_PLAN.md) then attaches the actual shared opening
and the rest of the common run after the second join. The E1/W1 plant
entered search at 3.93 seconds and timed out, leaving its target unrun.
The E4/E5 plant fit in 39.17 seconds, and its target entered search at
3.00 seconds before timing out. The two longer target cases remain
unresolved. [Joint receipt](joint.json)

All 1,036 cells were loaded from `data/corpus.json`. Ranges are zero-based,
header-inclusive and half-open. All target data were previously exposed.
The exact encoding agreed with exhaustive enumeration over 1,440 tiny keys
on 36 cases. The [independent audit](audit.json) checks exact case coverage,
key transport in physical slots, log hashes, and the N1193 example.

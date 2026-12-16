# N2162. What stays synchronized after a fork?

Raw body from 1, all nine rows of data/corpus.json. All openings
previously exposed. Retrospective refinement of N1154. No assumed
plaintext, header meaning, update rule or numeric card chart.

At each split below, use the child groups in fork_offsets.json.
Keep E1/W1 together and E4/E5 together to avoid scoring their already
known stutters. Compare the sets of distinct observed labels across
each sibling pair at each time. A match copied by several descendants
within one group contributes once. Count both directions at nonzero
offsets. The earlier position lies in one of three consecutive
12-cell windows from each split. The latest lookup is raw 68.
The simulation buffers raw [1,74) and never scores the later suffix.

| Split | Same-time matches in first 12, by raw position and label |
| --- | --- |
| 3 | 10 (42) |
| 6 | 13 (48), 14 (67) |
| 10 | 20 (47) |
| 21 | 22 (21), 24 (1) |
| 25 | none |

First control (seed 2162) renames each child subtree from the leaves
up, fixing all labels in the prefix before its split and conditioning
on distinct first-label sets between siblings. This keeps whole-panel
repeat locations and both stutter masks. Reference checks recompute
all counts directly on 40 simulated trees plus the actual one.

| Window from split | Same time / mean | One step / mean | Steps 2?4 / mean | Steps 5?8 / mean |
| --- | --- | --- | --- | --- |
| [0,12) | 6 / 1.45 | 5 / 3.11 | 6 / 9.52 | 15 / 16.96 |
| [12,24) | 5 / 3.47 | 5 / 5.10 | 17 / 17.41 | 20 / 22.60 |
| [24,36) | 7 / 4.56 | 7 / 7.18 | 17 / 24.31 | 24 / 33.53 |

Only 74/20000 controls reach six early simultaneous matches. However
the one-step count also rises. For twice simultaneous minus adjacent
the upper count is 428/20000. Later simultaneous counts are reached
by 4619 and 2841 draws respectively.

Second control (seed 2163) keeps each panel's exact multiset in every
first window, permuting columns inside the common subdivision by all
window starts and ends. Descendants sharing a prefix move together.
Reject doubles and changes to split boundaries. Keeping the two stutter
equality masks as well, mean 3.03265, 1244/20000 reach six. Without
those masks, mean 3.0581, 1288/20000. These permutations change
within-panel repeat timing. Neither control family preserves everything.

The early alignment is interesting but sensitive to local label reuse.
There is no established duration of shared state. Comparison windows
and shared branches overlap, and only the complete-tree scores are
compared across controls. The 12-cell width was a working choice on
exposed data. No prospective probability or family identification.

Run uv.exe run --no-project --with numpy python -B experiments/fork_offsets.py
and likewise fork_columns.py. Companion JSON files contain hashes.

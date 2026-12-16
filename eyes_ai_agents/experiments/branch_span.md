# N2224. How far can the repeat-supported matches extend?

Use N2223 throughout. All nine panels, zero-based raw header-inclusive positions, bodies [1,end), common reset, 83 cards, fixed distinct input slots, output then apply the permutation assigned to the input. Each emitted card must land outside the readable set for every possible next input. Select an ordinary permutation and count uses of any other permutation. No limit on the number of permutations for the lower bound. All data exposed, no prediction split or language claim.

Fill in only the positions between the outermost repeated ordered pairs in each N2223 window. These are hypothetical equal inputs at 60 repeated offsets plus 63 interior offsets.

| Window | First | Second |
|---|---|---|
| H1 | E2[39,63) | E2[74,98) |
| H3 | E4[68,101) | W4[71,104) |
| H5 | W1[30,52) | E2[35,57) |
| W1S | W1[34,60) | W1[64,90) |
| H6 | W1[64,82) | E2[74,92) |

Eleven exceptional uses remain necessary by N2223 and sufficient by replay. At eleven, at least one of the next four W1S input pairs must differ. Any three can be retained together.

## Why

By N2223 at most three uses are available in E1, W1, E2 from raw 25 on. One must separate W1 and E2 by 27 and one must occur in W1[60,69) or [90,99). The latter follows from the different returns after 59 and 89.

By N2220 the four moves W1[30,34) and [60,64) must have different products. W1[38] and [68] read the same slot after four matched moves from 34 and 64. Undo those moves. If the preceding four moves also had equal products, card 21 before 30 and card 64 before 60 would occupy the same slot. The former is being read, the latter just emitted at 59 and hence unreadable.

If [60,64) is ordinary, an exception in [30,34) costs a second one at E2[35,39) by H5. With the two already required this exceeds three. So the gap has an exception. A second one there or in [90,94) would use up the budget along with the early split. If W1 paid for that early split then E1 and E2 never separate. If E2 paid then the 55/56 return contradiction at E1[42] and E2[47] in N2223 applies unchanged. Thus exactly one gap move is exceptional and the four moves at [90,94) are ordinary. Equal inputs cannot select different moves.

## Checks and limitations

Of the 7767 placements from N2223, equal move flags leave 4854. Ordinary slot propagation with a common state at 25 in the trio leaves 1884, 471 per gap date. This necessary screen forgets exceptional transitions. The same set survives global label renaming. Adding each of the 30 other trio offsets individually leaves some placements each time. H3's last offset lies outside that screen. Counts are neither odds nor verified keys.

A layout-first attempt up to five million trials failed. A joint layout and card assignment search succeeded. For each date try nine schedules (E2 at 25..27 and E3 at 10..12), at most 128 starts of 35000 iterations total per date per condition, ordinary permutation with two cycles and specialized departures. Save keys first for the 123 matches alone and separately with three extra W1S matches excluding the chosen date. All eight keys pass the screen and replay all 1027 cells using 37 distinct inputs and eleven exceptional uses. The four second-round keys each fail only the chosen pair among the four. The flexibility of the special permutations limits what this says about an authored cipher.

Run python -B experiments/branch_span.py with tmp/phrase_gap.exe built from experiments/phrase_gap.cpp. The JSON includes hashes, checks and ties. For new constructions compile experiments/branch_joint.cpp as tmp/branch_joint.exe with g++ -O3 -march=native -fopenmp -static and run branch_pin.py then branch_triple.py separately in a scratch copy. These overwrite their own JSON and share a temporary output. Parallel searches may produce different keys.

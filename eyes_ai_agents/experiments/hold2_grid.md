# N2249. The 12-bit word and the cost of the missing reads

All real cells previously exposed, zero-based header-inclusive coordinates.
One common reset at raw 1. N2247 single spare with 82 active positions,
arbitrary common initial deck and head set, two deterministic head classes.
Only the 60 repeat-supported ties, including the consequences proved in
N2248. No additional stutter or full plaintext equalities. No prediction.
K is a cap on distinct inputs, equivalently a possibly padded head set.

## Schedule enumeration

Read each word from most to least significant bit in W1[40,52). The
four passages share that word. Of 84 x 4096 = 344064 cases, the N2248
same-slot same-phase check excludes 14432. For each of the other 329632
cases a verified placement exists on all 80 tied endpoints plus the
12 additional reads in the four windows. These 92 reads visit 49 physical
slots. They induce 39 groups of equal inputs after including column 43.
Columns 46 and 49 in the four copies are class-tied only.

For each shift pair and Hamming weight, sample binary clocks respecting
shared prefixes, the tied classes and count balances (nonzero West
imbalance and its compensation). Inside the 12 cells the preceding
ones count cancels from each inter-copy displacement. Thus only the
weight affects the rest of the clock. Each equal-input pair fixes a
difference between two named slot coordinates modulo 82. Propagate those
differences through 12 connected components. Reject collisions and
inconsistencies. Try translations of each component greedily, favoring
shared inputs of the same class. The budget was 60000 clock draws per
weight up to 128 accepted templates and at most 128 placements per word,
stopping at K <= 20. The only 33 unresolved cases were in (32,34).
Retry this pair at 2000000 draws and 2048 templates per weight, using
the retry only for original results above 26. No residual unknowns at 26.
A separate reader reconstructs token names by literal exchanges and
checks the 49 distinct coordinates, 60 equalities, class consistency and
input counts at the selected reads. No assertion about unselected reads.

| K at most | Verified selected-read fits |
|---:|---:|
| 20 | 14138 |
| 22 | 215354 |
| 24 | 326926 |
| 26, 30, 37, 41 | 329632 each |

These are lower bounds on fits, not minimal K. Failures to find smaller
placements are not exclusions. Each word passes 75 to 84 shift pairs.

## Frozen placements

For each retained placement freeze the 49 coordinates and phases and
class choices at the 92 checked cells. Reopen all 97 intervening class
choices in W1[30,90), E2[35,98), E4[68,101), W4[71,104). Of 189 cells,
154 read a placed slot. Require the same head class at every such read.
Allow either step freely at each of the remaining 35 cells and charge
them no head capacity. This is necessary, not sufficient, for extension.

The first recursive screen at 2500 nodes and K41 rejects 325929.
For the remaining 3703, enumerate all paths per gap, deduplicate extra
head/class requirements and combine them with a 1M-node budget.
1144 have no combination and 2559 exceed 41, with no caps in the
K41 decision. Thus none of these particular placements extend at K41
or below. An independent run of the gap-combination routine optimizing
without K41 found 324085 impossible, 4697 minima in 43..62 and 850
caps. Three complete keys below passed the gap feasibility check with
their respective caps. The placement selection optimized only the first
92 reads. Different placements of each word are still open.

## A full-corpus exception

The pair (1,42) advances by one modulo 41 whichever class fires.
A tied pair at i and j forces X[right]-X[left] = j-i modulo 41.
In the largest component the 20 names cover all 41 residues of
X[token]-(t-1) across the nine bodies. Thus at least 41 inputs.
A coordinate modulo 82 is determined by residue modulo 41 and parity.
Encode one unknown residue offset per component, each card's parity,
slot injectivity, the running phase parity, input availability and
the input's class. On a class-zero step the phase parity flips.
On a class-one step it stays. Anchor one component at zero by translation.
The first hidden card is recovered from any enabled first input whose
step has the required parity. No schedule given to the target solver.

The basic SAT grid used 30000 conflicts per K. Six generated keys at
K37 with pinned deck and class table passed (5000 conflicts each).
Next require one head per residue and bound the number of duplicate
residues (180000 conflicts, then 700000 on selected cases).
K41..46 UNSAT. K47,48,50,60,62,66,70 capped. Other intermediate sizes
not tested. K74,80,82 keys replay all 1027 reads and 60 ties.
See hold2_full.json for initial deck, class map and input and class tapes.
K74 uses word 101001001101. Thus 47 <= minimum <= 74 for this pair only.
At K37 this removes another 4096 cases globally, leaving 325536
unclassified word/pair cases across 83 pairs. No 12-bit string is
excluded across every pair by these tests.

## Reproduction

From the repository root run Python with -B and use uv run --no-project
--with python-sat python -B for the SAT scripts. Under experiments run
hold2_pack.py, node hold2_pack.cjs grid, node hold2_pack.cjs extra,
node hold2_verify.cjs, then node hold2_bridge.cjs, hold2_bridge2.cjs and
hold2_bridge3.cjs. Run hold2_half.py, hold2_range.py, hold2_more.py,
hold2_full.py, node hold2_bridge_control.cjs and hold2_grid_audit.py.
Each grid file stores 4096 records of 54 bytes, consisting of head count
(0 for contradiction), LE uint32 clock seed and 49 coordinates in
ascending token order. Use 66extra.bin in place of 66.bin.
Hashes in hold2_grid_audit.json and hold2_verify.json. Counts concern
the stated tests only, not probabilities or evidence of language.

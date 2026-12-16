# N2225. A fixed swap cannot account for all eleven exceptions

Use N2224 with all 123 interior ties, common reset before raw 1, all nine bodies, zero-based header-inclusive coordinates. All data exposed. The guard requires the emitted card to land outside the entire readable set. Let A be any ordinary permutation on the 83 slots. Take the exceptional permutation B to exchange two fixed slots then apply A. A swap after A is covered by changing the two slots. This model allows multiple distinct inputs to trigger B. No restriction on alphabet size or cycle lengths. The argument uses the eleven-use minimum, so more frequent departures remain open.

N2224 forces three uses in the E1, W1, E2 tails [25,end) from a common deck, with 1884 possible timing sets after the necessary tests. We only need a contradiction on these tails. No other ties or panel histories are required in the new step.

1. Propagate both A and B forward and backward on slots. Each node represents the slot of one particular card at one time. Merge identical entry slots and tied reads. Reject two cards occupying one slot simultaneously, conflicting move classes at the same input slot, or a guarded landing sharing a readable slot. This retains 1572 timings. Forcing all three B reads to share an input retains 1477, but we do not impose that additional assumption in the exclusion.
2. At each B use, try requiring the destinations of selected cards to be unchanged from A. If closure fails then at least one of those cards must change. Greedily find disjoint conflicting sets at that use, shrinking each by deletion. Take the maximum count over uses. This lower bound exceeds two for 1418 timings.
3. For each of the 154 remaining timings, branch on which two cards occupy the swapped slots at each B use. Enforce unchanged A destinations for the rest and crossed A destinations for the selected pair. Match the slots at later B uses to the first in both possible orders. Roll back every failed branch. Two search orders gave zero surviving timings. Neither hit the 1.5 million recursive call cap per timing. The saved version orders events and cards by step 2.

This is a necessary consistency check. A survivor would still need a physical key. In particular 1572 is not a count of working binary shuffles. The result requires at least three differing destinations between A and B if a binary key exists at this minimum.

## Reproduction

Build experiments/phrase_gap.cpp, branch_binary.cpp, branch_support.cpp and branch_swap.cpp with g++ -O3 -march=native -static into tmp with matching executable names except branch_swap_fast.exe for branch_swap.cpp. Run python -B experiments/branch_swap.py in the repository root. The JSON stores SHA-256 digests, the ordered timing sets, support bounds, single-input check (-1 for rejected), and swap results in order of bounds at most two. Swap code 0 means contradiction, 1 means survives closure and 2 means unknown.

Controls use 12 schedules sampled from the 154. Plant a random starting deck at 25, a right rotation, and one fixed swap of two of 37 readable positions before rotating. The same exceptional input triggers all three updates. Preserve the interior ties, panel lengths and guard. These are positive checks of the new tail test only. No global lower bound or full nine-panel structure is assumed for simulated tails.

Ten of twelve generated controls survived blind and two reached the cap. Run python -B experiments/branch_hint.py with g++ on PATH to put the known card pair first for each event in each control. All twelve survive with this ordering. The hinted results do not replace the two blind unknowns. Counts and hashes in branch_hint.json.

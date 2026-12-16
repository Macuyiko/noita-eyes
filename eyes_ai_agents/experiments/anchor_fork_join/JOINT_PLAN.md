# Joint one-cell delayed rejoins

The isolated checks exclude all four immediate joins and admit all four
one-cell delayed joins. Freeze the earliest surviving join for each fork.
For each of E1/W1 and E4/E5, require both joins to arise from one fixed key,
with the actual intervening common ciphertext. Use an arbitrary entry deck
at the first fork and a 16-worker, 20-second budget. If the local pair fits,
use that key to build a matched plant with a physical cipher before the
first fork and after the second join. Reuse the exact two local forks and
bridge on that control. Check the same lengths and constraints on control
and target, with a 45-second budget each and the same 16 workers. The
extended test includes the entire actual shared opening from raw 1, and
the rest of the first common run after the second join. A control cap
leaves the matching target unrun. The fixed key is always replayed forward.
All target data were previously exposed.

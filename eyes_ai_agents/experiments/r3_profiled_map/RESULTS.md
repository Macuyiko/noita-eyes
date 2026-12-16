# Recovering R3 maps locally after eliminating the starting deck

**Exact local repair recovered both physical keys from every tested four-,
eight- and twelve-swap start.** Each recovered starting deck and trigger
map agreed with the generating permutations in all 83 positions and
decoded all 232 reserve heads. One of four sixteen-swap draws recovered
as well. These are privileged controls with the generating trigger flags
supplied for the training panels. Random key starts did not recover.

## Profiling the starting deck out

With a fixed trigger map and a supplied schedule, slot permutations can
be replayed on root-slot numbers without knowing the starting deck.
Each ciphertext label then has a known cost at every root slot. The
true optimum for this map is a weighted assignment. The compiled search
uses a cheaper lower bound: sum each card's best cost and add the number
left unmatched in a maximum matching of those best slots. The lower
bound is zero exactly when a full zero-cost assignment exists. This
removes the 83-card starting permutation from the search variables.

For each previously exposed physical fixture, only the 795 training
body cells and their true trigger flags informed the positions, map
domains and score. Width, stride and landing were supplied. W4 and E5
were excluded from each fit and replayed only after selecting a key.
The previously inspected Eyes corpus was loaded to check the panel
layout. No Eyes trigger schedule, key or plaintext was fitted here.

## Search outcomes

| Starting trigger map | Width 27 | Width 37 |
|---|---:|---:|
| Four randomized perfect matchings, annealing | 0/4 | 0/4 |
| Four privileged perturbations, annealing | 0/4 | 0/4 |
| Fresh four-, eight-, twelve-swap starts, exhaustive local repair | 3/3 | 3/3 |
| Fresh random and best exposed random endpoint, exhaustive local repair | 0/2 | 0/2 |
| Fresh sixteen-swap starts, longer exhaustive repair | 1/2 | 0/2 |
| Fresh 20–36-swap starts, longer exhaustive repair | 0/10 | 0/10 |

The 60,000-proposal annealer improved every randomized starting map but
never reached zero. Exhaustive best-improvement repair evaluates all
legal two-output swaps and tries all legal oriented three-cycles when
no swap improves the score. In all seven successful starts, it finished
using exactly as many swaps as introduced by the corruption, without
a three-cycle. The seven runs produced two distinct keys, one for each
fixture. The larger radius tests reached local traps or the scan cap.
These outcomes establish neither uniqueness of the training keys nor
a guaranteed radius for arbitrary errors. The test still lacks a way
to produce a comparably close map when the key and schedule are unknown.

The [independent audit](audit.json) checked the saved endpoints using
literal physical decks and exact minimum-cost assignment, including the
starting decks and all reserved heads for the accepted keys. It also
exhausted 17,280 miniature weighted assignments, 144 candidate map
scores and 2,016 legal neighborhood operations. The randomized starts
are matchings restricted to sound training domains, rather than uniform
draws over every permutation.

Run `launch.py`, `repair.py`, `radius.py` and `audit.py` from this directory
with `uv run --no-project --with numba==0.68.1 --with numpy==2.5.5 python -B`.
The [annealing plan](PLAN.md), [repair plan](REPAIR_PLAN.md) and [radius plan](RADIUS_PLAN.md)
freeze the starts, caps and evaluation splits. Receipts pin the inputs
and code and retain each initial and final map.

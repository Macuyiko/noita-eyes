# Full-panel R3 recovery by trigger-delimited shape search

The new solver recovered both arbitrary starting decks when given their
true trigger positions. It recovered neither deck with unknown trigger
positions, even with the correct trigger permutations and shared shapes
supplied. This is a blind recovery failure for the tested implementation.

| Control | Training cells | Blind expanded frontiers | Farthest simultaneous coverage | Stop |
|---|---:|---:|---:|---|
| Arbitrary trigger permutation | 785 | 150,000 | 308 | Node cap at 56.10 s |
| Compact affine trigger permutation | 785 | 150,000 | 319 | Node cap at 49.16 s |

Both controls use width 37, normal stride 37, an arbitrary shuffled
common deck, and a supplied trigger permutation that forbids adjacent
doubles. E1/W1 are generated with identical trigger positions through
raw 49, and E4/E5 through raw 43. Literal ciphertext prefixes share
states as well. All seven training panels are used from the outset.
W3 and W4 stay out of the constraints and contain 242 body cells per
control. With the schedule supplied, exact deck recovery automatically
gives the exact reserved input tapes. The blind runs return no complete
training chart to evaluate on reserve.

Each tree node represents panels sharing the same trigger history and
next trigger decision under the supplied template assumptions. If its
panels emit different labels there, all must use ordinary heads. The
branching unit is a run of ordinary moves followed by a trigger or a
split. For a fixed branch, each observed label restricts its initial
slot to the intersection of the allowed origin slots at all emissions.
Backward single-label projections also intersect admissible slots from
every descendant branch. They relax the requirement that different
labels share the same future trigger choices. Transporting those
projections to initial slots allows pruning before the full schedule
is chosen. Bipartite matching enforces distinct initial slots.

The two blind runs rejected 207,395 and 189,054 local options through
empty domains, plus 3,337 and 940 through matching. Despite that
pruning, neither reached half the training cells on any one branch.
All eight tiny cases reproduce the complete physical key sets.
The audit independently checks 40,320 tiny decks, 4,655 projected
label-slot decisions and all 2,054 planted body cells.

The full 1,036 Eyes cells are loaded for panel shape, with the nine
raw-0 cells treated as external by the model. No Eyes cipher fitting
or target plaintext assumptions were used. Coordinates are zero-based,
header-inclusive and half-open. Corpus, generator, solver and result
inputs are pinned in the JSON receipts.

# N2236. Forced hidden cards in four copies, and two failures outside the fit

Use N2234's uniform previous/current swap then fixed permutation A with
A(H) disjoint from H. Coordinates raw zero-based header-inclusive. All
observations previously exposed. Assume the same 25 inputs at W1[32,57),
W1[62,87), E2[37,62), E2[72,97). This competes with the full 154 ties,
which would instead require the first W1 inputs to differ by N2231.

## Seven equal inputs suffice

Compare W1 at 30 and 60. Card 21 is currently emitted at 30 and 64 has
just been emitted at 59. Their positions differ since only 21 is readable.
The swaps preserve membership in H, so the positions still differ at
31 and 61. Here 21 is outside H and cannot be moved by the swap. If 64
is also outside H it cannot move either. If it is inside it cannot move
to the position of 21. Thus positions are still different at 32 and 62.

But 21 and 64 are read six steps later at 38 and 68. Assuming equal
inputs for offsets 0 through 6, all updates from offset 1 through 5
are identical. Hence just after offset 0 the two cards must coincide
in position. Neither is the card emitted at offset 0. A swap between
the same current slot and two different previous slots can merge their
positions only by moving both to the current slot. Neither incoming
card could be there beforehand. This proves:

* Before W1[32] slot h31 contains 21. Before W1[62] slot h61 contains 64.
* h31 and h61 differ from each other and from the common h32.
* h31 = A^2(h29) and h61 = A^3(h58). The intervening swaps cannot
  change these cards, since the first step is hidden and the final
  arrival requires the step immediately before it to be hidden.

The same seven-input word in E2 must put the card read at offset 6 in
the same slot after offset 0. Hence before 37 slot h36 contains 40,
and before 72 slot h71 contains 0. Since E2[35] emitted 40, h36=A^2(h34).
These are constraints on hidden states, not recovered plaintext.

## Construction and failure

lag_join.py tries up to 200000 proposals per stride. With four independent
entries, all 37,38,39 rotations have physical examples. Random proposals
for W1 including its bridge (lag_bridge.cpp, two million per stride) failed.
lag_repair.cpp instead changes input slots and scores conflicting assignments
of labels to initial slots and vice versa. A 600-start exploratory search
fit W1 at each rotation but did not fit both panels. Revised annealing
with initial temperature 1.45, up to 18000 starts across three rotations,
40000 proposals each, both=1, gave rotation 38 at restart 9904. All
failures are inconclusive. Compile with g++ -O3 -march=native -fopenmp.
Supply W1 then E2, each length followed by the full panel, as stdin.
The saved line in lag_repair.txt allows independent replay without search.

With separate entries, W1[29,87) and E2[34,97) re-encrypt continuously,
including both intervening bridges. Freeze the fitted inputs. All unused
starting slots may be filled freely. Two independent issues remain.

1. Trying every W1 previous index at 28 leaves only 4. But E2[27] and
   W1[28] force W1[28] to use 31..36 under a shared raw 1 reset by N2234.
2. Allow any next inputs without further ties. In E2 the next three cards
   5,54,45 have all been observed. Their positions force inputs 36,24,20.
   Then 77 is at slot 68, outside H. E2[100] is impossible. W1 forward
   enumeration reached its state cap at raw 92, with no exclusion there.

Run lag_repair.py for physical replay, exact predecessor checks, forward
propagation and hashes. The tied arrays are hypothetical readouts with
extra repetition of the bridge inputs, with null for unbound cards. Only
the untied test is used for the E2 failure. Neither failure excludes
other input sequences, even with the same four-copy hypothesis.

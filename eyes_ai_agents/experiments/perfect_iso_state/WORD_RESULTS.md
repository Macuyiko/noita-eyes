# Consequences of closing the repeated-input hypotheses

The main and Caboose ties remain consistent with
perfect isomorphism after transitive word closure.
Across 186 distinct tie sets, every forced contiguous
equal-input word pair has matching ciphertext equality
patterns. With all main windows present, there are 5
nontrivial maximal runs without Caboose, 29 with its
repeat-only ties and 18 with its full ties. This uses
the current N577 hypotheses, without the additional
overlapping E4/E5 hypothesis excluded in N254.

Under the regular state action from N604, closed walks
through linked state occurrences impose identities on
relative eye permutations. The main-window triangle
extends the E5-to-W4 map by 54 to 21 and 75 to 74.
Some full gap policies force a few additional entries.
With a shared raw-1 state, most additional entries
are identity maps for shared literal prefixes. No
policy gives an inconsistent loop or a map collision.

Comparing the observed next eyes at transported states
forces no additional input equalities. It forces 5, 8
and 11 new input inequalities for main-only, repeat-only
and full ties respectively when starts are free within
one orbit. With a common raw-1 state the corresponding
counts are 41, 44 and 47, including the known splits of
literal common prefixes. The counts agree across the
tested gap and entry conventions. Every retained pair
has a path certificate. These are necessary input
inequalities for the model, without identifying inputs.

The planted tests recover a new equality and a new
inequality, and a deliberately contradictory loop is
detected. The first forward plant used an unseen eye
on its intended equality step, so the partial map could
not decide it. A changed test word exercises the intended
case without changing the target method. All 1036 cells
were loaded and all target positions were previously
exposed. Hashes and coordinates are recorded in
word_closure.json, state_loops.json and forward.json.

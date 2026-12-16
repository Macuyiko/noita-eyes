# Exact fixed trigger at the two latest common-landing openings

Use exactly the two unique latest descriptors from N1168, one at each
width. Fit raw [1:24) or [1:28) respectively, using their fixed normal
stride, first two trigger columns and labels, and reported landing domains.
The third trigger column is fixed at the latest position; which panel
triggers there is free. The root and one trigger map are arbitrary
permutations. Require the same trigger map in every frame. No language,
plaintext equalities or later cells participate in key selection.

Represent each tracked card by its position in the frame immediately after
the relevant trigger, or in the root. Transport a position across an arc
with gamma[(position-offset) modulo 83], with the same gamma for every arc.
Track each observed card back through its ancestors. Root positions and
gamma are all-different. Include redundant all-different constraints in
other frames. Root labels absent from the prefix can fill the free slots.
The encoder reads then updates; finding the emitted card recovers the head.

Use CP-SAT 9.15.6755 with 16 workers, no hints, seed 1169 and 45 seconds
per full case. Save search logs including presolve and search start. Only
an INFEASIBLE result can remove a descriptor. Validate tiny models by
exhausting literal physical decks and trigger maps, including compatible
and incompatible cases. Use two fresh full-length physical controls with
the target first-two trigger cohort patterns and latest horizons, arbitrary
root and trigger, and no true key hints. These are feasibility gates. A
passing control finds a prefix witness and independently replays it.

If both controls pass, run both already exposed Eyes prefixes. A feasible
key is frozen before replaying the remaining cells. Compare the recovered
synthetic heads and count the first failure in each full panel. These are
retrospective continuation tests, not untouched historical predictions.
Record exact hashes of code, all inputs, each witness and the logs. Results
apply to the two latest schedules only; they do not cover earlier branches.

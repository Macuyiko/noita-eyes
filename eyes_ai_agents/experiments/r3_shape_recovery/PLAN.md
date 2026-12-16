# R3 recovery by searching trigger-delimited runs on a shared shape tree

Use full nine-panel N1047-style templates with fresh arbitrary common
initial decks. The R3 machine emits at head 0 through 36. Head 0 makes
one specified trigger permutation, and other inputs advance a fixed
stride-37 rotation. Test two different supplied triggers, an arbitrary
permutation and a compact permutation, both with structural no doubles.
The positions of the triggers and the starting deck are unknown.

Training uses E1, W1, E2, W2, E3, E4, and E5, with original lengths.
Hold out all of W3 and W4 before any constraints or search. In training,
E1/W1 share trigger choices in raw [1:50) and E4/E5 in [1:44). These
constraints are true by generation in the plants. Exact ciphertext
prefixes also share choices. Construct a time-refining tree so a node
may emit several distinct labels simultaneously under one state. Such
a node cannot be a trigger, which would emit just the single head-0
label. Previous R3 slot and Hall logic is retained.

Precompute exact single-label backward domain projections for each
full descendant subtree, relaxing trigger agreement across different
labels. During search, collect choices for the next trigger or split
along a shared normal run. Use global label-to-origin intersections,
transported backward projections and bipartite matching to prune
choices. Visit choices in decreasing preference for remaining
multi-label domain volume, with deterministic tie-break. Search both
plants up to 150,000 expanded frontiers or 120 seconds each. Report
maximum full training coverage, expanded nodes, and pruning counts.
Physically replay every full chart. Only true complete deck recovery
and exact reserved-panel input tapes, with both plants, passes the
gate. Stop at the first full physical chart for each plant and report
any mismatch. A cap leaves this implementation unresolved.

Check tiny whole key sets against physical enumeration and verify the
true planted schedules remain admissible. No target fit in this pilot:
the exact scope of the proposed target shape ties would need its own
frozen evaluation. This experiment uses the full Eyes corpus only for
panel lengths and labels the raw first cells as external by model choice.

# Pretarget implementation clarification

Before any actual pool enumeration: node_cap200000counts DFSvisited nonempty
candidate sets (the saved tree nodes). Building the pair graph additionally tests
each of atmost3403unordered pairs once; this fixed preprocessing is included in
the same10second monotonic per-graph cap. Thus the work limit is200000DFS nodes
plus atmost3403pair prechecks, not200000total predicate calls. The code and tiny
preflight already used this convention; no actual search outcome was inspected
or budget increased to repair a timeout. All controls use identical limits.

The run records pair_prechecks separately. Node-limit testfixtures in preflight
exercise incomplete DFS families; their partial maxima never become upper bounds.

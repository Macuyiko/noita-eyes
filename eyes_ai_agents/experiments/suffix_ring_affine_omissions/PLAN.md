# Solve the ring in omission coordinates

Use N933's exact 93 tie assumptions and the N939 orientation condition.
Replace the original rank-difference equalities with an equivalent
row-reduced system over GF(83). Each of the 93 variables takes -1, 0
or +1, standing for the difference in deleted-label inclusion. Pivot
ranks are affine functions of these variables and the free ranks.
The remaining row equations are consistency checks on the omission
variables alone. Enforce true omission geometry and distinct ranks.

Use the same full two exposed N927 plants and full target. Independently
verify equivalence of the transformed system by reversing the row
operations and check both generating rings against the exact geometry
and pinned models. Try one 16-worker CP-SAT 9.15.6755 run of 20s per
unhinted control, branching on omission variables first where fixed
search is used. If both recover physical witnesses, run the target
for 30s with the same settings. If either fails, keep the target out
and run one further diagnostic on each plant with its first 62 of
93 omission differences supplied, 15s each. This deliberately
exposed diagnostic could gauge the remaining search after partial
information. It cannot pass the unhinted gate or justify target use.
Set seed 940, no retuning or repeats. No control keys supplied as hints.

All coordinates are zero-based, header-inclusive and half-open. All
databases are exposed. Hash models, data, code, logs, keys and all
returned rings. An unverified infeasibility gives no exclusion.

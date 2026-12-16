# Reset-slot and mate capacity bound

Before solving routing, derive necessary conditions solely
from first emissions. If an active label v is first read
in a group, its moving-frame head is v. Every same-parity
first-read label in the group must agree if active. Every
opposite-parity read requires mate(v) among initial labels
already observed in that prefix, and pins it to its own
initial label if it is also a first active read.

Maximize the number of active labels subject to these
conditions and one involution on them. No release scheduling
or branch conditions in this bound. Five seconds per policy.
Verify the optimum with a separate decision at one more
head. Same exposed inputs and no alphabet hypothesis.

# Read-switch size under a single swap buffer

For each existing policy, find groups that must switch because
in some panel their reads cannot share a slot under any initial
buffer label. Keep those groups mandatory in every panel.
Minimize the number of physical heads read by these mandatory
groups over each panel's arbitrary initial buffer. The largest
panel minimum is a lower bound for a common switchable head set.
Use all 83 labels and the established path recovery procedure,
three policies, no held-out data. A bound above two falsifies
a two-head switch even with an arbitrary gate and arbitrary
choice of switched groups. Replay a planted physical deck and
independently check the claimed bound using first appearances.

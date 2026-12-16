# Repair conflicts by exchanging two colors

Starting from each of the 16 archived assignments per degree,
try a monotone two-color exchange. Visit a conflicted edge and
choose one endpoint and a second color. Traverse only alternating
edges between those two colors. If the component excludes the
other endpoint and does not contain a naming pin, exchanging its
two colors resolves that conflict without introducing a new one.
Use the first available move in lexicographic edge, endpoint and
color order. Stop at zero or after exhausting all conflicts.
There can be at most the initial conflict count of exchanges.

Check the same one-error positive controls as the exact repair.
Run both degrees without selecting among controls. An Eyes refit
is eligible only if an anonymous starting assignment on its
corresponding control reaches zero. Use the same sixteen direct
starts on any eligible Eyes case. Replay every zero, all states,
inverses, full ciphertext and all 93 ties. Any surviving conflicts
measure this particular local search only.

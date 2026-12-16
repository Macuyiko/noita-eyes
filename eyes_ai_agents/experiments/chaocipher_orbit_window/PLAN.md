# Interior orbit test for capped Chaocipher keys

Use exactly the nine UNKNOWN occupancies from N543, same
left/right rules. Compute the complete right orbit modulo
rotation with literal update edges. For each orbit member
allow an arbitrary left permutation and require W1 raw[20:52),
the frozen N542 window. Use the compiled replay with 5M
nodes per distinct slot/occupancy. Exclude a starting
occupancy only if every orbit member fails exactly. A
window witness or timeout leaves it open. Use a known-key
window recovery control and independent orbit validation.
The whole 1,036-cell corpus was previously exposed.

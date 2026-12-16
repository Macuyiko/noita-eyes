# Active swaps needed for the involution variant

The constructive P4 run reached its 60-second limit after
239 head-schedule checks. It contracts same-parity read
equalities, enforces one common active-slot involution, and
adds clauses for incompatible loads after shared prefixes.
No full physical replay or exclusion was obtained.

The initial-slot matching does resolve two resource bounds.
One active transposition can support at most 16 active slots.
The bound is attained in the initial-slot relaxation.
Reaching the earlier 30-slot cap requires at least 12
disjoint transpositions, moving 24 of those slots. A matching
with 30 slots and 12 swaps satisfies all the initial-read
conditions. Separate decisions exclude 17 slots with one swap
and 30 slots with fewer than 12 swaps. The checker replays the
mate witnesses against the original group coordinates and
first-emission conditions.

These bounds apply to P4 under the shared-reset architecture
where one read swaps with a hidden slot and then a fixed
involution permutes the active slots. They distinguish a
small active move from a many-pair update. They do not
supply a usable route table, and smaller active sets are
still open. All 1036 exposed, raw0 external, no prediction
split or alphabet assumption. Inputs and programs are hashed
in result.json and pairs.json.

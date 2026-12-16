# Constructive two-eye routing

Use the exact N479 model and context contraction. Start with
one valid default route. Greedily split out disjoint context
classes, each paired with a distinct initially hidden card.
Grow a class to cover its initial-release clauses and all return
clauses of its own contexts. Commit it only if the remaining
default route is still valid. Seek 46 classes, for 37 active heads.

Budget 64 seeded restarts, up to three attempts per card per
restart, at most 24 context classes in each proposed split.
Do not change the destination schedule after physical replay.
Verify the toy from N479 and independently encode the full target
if a key is found. Exhausting the budget gives a witness bound
only. No alignment or language is fitted. Full 1036 exposed,
raw 0 external, first context sentinel. No prediction split.

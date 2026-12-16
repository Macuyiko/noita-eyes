# Repair the starting deck around the two one-break witnesses

Use the N1005 chart, fixed N1203 opening and N1207 raw-33 or raw-36
operation disagreement. Test all three complete bodies from one deck.
Hold fixed the initial slots whose labels are read during the common
24-operation opening. Search every one- or two-swap change of the
other slots, with each swap a transposition. Enumerate both orders
when the swaps share a slot. Accept only candidates that read through
raw 49 in E1/W1 and preserve the exact one-break policy on raw [29:50).
Maximize the minimum replay length across the three panels, breaking
ties by their sum. Keep the first best result for a reproducible key.
Repeat at most twice from an improved key, with at most three complete
neighborhoods per dataset and 10 minutes overall. A complete
neighborhood constrains this local change only.

Generate physical controls with the same prefix branching, lengths,
raw-33 or raw-36 difference and E1/W1 equality mask through body
symbol 56. Damage the control deck by two known disjoint transpositions
on cards unread through the first 52 cells of all panels. Require the
damage to shorten at least one panel while keeping that common prefix.
Use the first eligible fixed-seed controls. The true deck must be
reachable in the search. A control failure stops its corresponding
target test. This is a recovery check for a planted local error.

Replay the baseline, best target keys and recovered controls by an
independent physical decoder. Check all tiny one- and two-swap
permutations with a direct enumeration. All target data is exposed.
There is no plaintext inference or later isomorph requirement.

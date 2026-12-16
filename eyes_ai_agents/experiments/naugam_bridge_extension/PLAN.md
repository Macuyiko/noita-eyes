# Exhaustive flank extension under a frozen bridge word

Use the three N501 W1 bridge witnesses at D=33, S=8, K=41.
Fix the initial slot of each label emitted in W1[40:96).
Other slots may be assigned any remaining labels. Such
relabelings preserve the bridge word exactly. Enumerate
all extensions on the left and right, with the same
partially named deck. Reverse steps read at i+D+S, swap
with the slot offset by -D, and rotate by -S.

Report the exact maximal left and right lengths and all
Pareto-optimal length pairs if every needed decision
finishes. Test an interval by branching on an unplaced
flank label at the most constrained boundary. Already
placed labels force the next step. Budget 500,000 nodes
per interval, and at most 90 interval queries per witness.
A cap is UNKNOWN. Independently replay returned keys in
literal coordinates and use small exhaustive full-deck
completion as an oracle.

The flanks were previously exposed and are fitted in this
test. No blind forecast, inferred language or global
mechanism exclusion. All 1036 cells loaded, coordinates
zero-based, header-inclusive and half-open.

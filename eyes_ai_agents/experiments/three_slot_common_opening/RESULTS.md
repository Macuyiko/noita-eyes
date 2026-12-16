# Three panels from one starting deck

One fitted deck reads the first 40 body symbols of E1, W1 and E2 with the
fixed 41-operation chart from N1005. The three paths share an identical
24-operation opening. The same deck then stops at raw indices 41, 43 and
44, respectively. These 120 fitted cells use no later isomorph equalities.

The earlier N1005 deck reads 99, 103 and 26 symbols when it starts before
raw 0. Taking its state immediately after E1's first symbol as the common
body deck reads 98, 74 and 25 symbols. Using its state after W1's first
symbol instead reads 24, 102 and 25. The new fit uses a different deck and
starts before raw 1. The puzzle's treatment of raw 0 remains open.

## Longer fits

| Encoding and length per panel | Known-key control | Eyes |
|---|---|---|
| Forward, 40 | Fit in 5.0 s | Fit in 14.4 s |
| Forward, 64 | UNKNOWN at 31.4 s, search started at 3.31 s | Unrun |
| Backward and forward from raw 25, 48 | Fit in 6.8 s | UNKNOWN at 20.4 s, search started at 1.63 s |
| Same cut with full-body card constraints, 48 | Fit in 2.0 s | UNKNOWN at 40.5 s, search started at 1.39 s |

All substantial exact searches used 16 CP-SAT workers. The last Eyes search
recorded 1,379,256 branches and 233,803 conflicts. The known-key control had
the same panel lengths and shared-prefix branching as the target. It used
the same chart and a shuffled reset, with independently chosen legal words.
The 56-cell guided run and the H1 equality test were beyond the reached gates.

## Full-body constraints at the split

The three complete bodies have 317 symbols and 76 distinct card labels.
Tracking single cards from the shared opening and back from each suffix
leaves at least 41 candidate slots for every label. Tracking 24 pairs removes
4,819 ordered candidate pairs from the corresponding distinct-slot Cartesian
products. The same selection procedure removes 4,458 on the control and
retains every true position tested there. Both projected systems admit an
assignment of distinct slots. Each projection omits the other cards' paths,
so an assignment may lack a physical replay.

The guided 48-cell search uses these full-body constraints for labels present
in the fitted segment. Any full replay must satisfy them. All target data was
previously exposed, and even the positions beyond 48 inform that guided run.
All intervals are zero-based and header-inclusive. The fitted target interval
is raw [1:41) in each panel.

## Verification

The independent audit replays the previous deck and all saved fits using
position maps, checks the exact split states and first failures, verifies
all singleton projections and two pair tables per dataset, and checks all
saved pair counts and assignments. Solver logs and input hashes are recorded
in the individual receipts. The initial audit hit a CRLF parsing error when
matching log fields. Normalizing line endings fixed the parser without
changing any solver output.

The forward and split encodings were checked against all 120 five-card decks
on 36 and 28 fixtures, respectively. The marked-card transition check used 972
physical tiny transitions. The status of a full common-reset replay, the H1
alignment, and the plaintext remains unresolved.

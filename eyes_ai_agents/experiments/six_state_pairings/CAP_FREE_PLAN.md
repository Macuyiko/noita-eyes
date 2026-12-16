# Remove all alphabet counts from the six-cycle constraints

Use one output table on a six-cycle. Each available eye
deterministically moves one step to a neighbour where it
is unavailable. Drop all counts per state and per pairing.
Pin a common reset, and test both raw framings with complete
panel histories and parity-tagged pairs and triples.
The pair-only and triple-only checks are separate relaxations
whose factors choose arbitrary starts within their parity.

Use 16 workers and 50 seconds per query. Replay a full
shuffled positive. If either complete framing is infeasible,
test prefixes at lengths 25, 40, 55 and 75 to localize it,
with 12 seconds each. Keep caps and source hashes. No
plaintext assumptions, all corpus cells previously exposed.

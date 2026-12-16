# Arbitrary starting decks on the stationary opposite-swap path

Both blind control runs reached active search and ended UNKNOWN
without a candidate. Both pinned-key copies solve and replay
exactly. The blind recovery gate leaves the Eyes unrun.

This fixes 83 slots, D=33, S=8, and a width-41 head window.
Both swap and rotation signs reverse on alternate steps, with a
common initial phase and an arbitrary shared deck. Removing
rotation puts the legal swaps on one stationary path, so an
emission moves its marked card by +1 or −1 along that path and
the passive card moves one step in the opposite direction.
The first phase is fixed because reflection interchanges the
phase signs while preserving the read window.

Identical ciphertext prefixes from the same reset share a
state. A position variable is needed only for the cards that
can occur on a future branch. The root remains a complete
permutation. Given the root, each output fixes the current
head slot, and comparison to its partner slot exactly determines
each live card's update. Cards with no future appearance can
occupy the unused slots. The model includes exact independent
marked-card domain bounds.

Two fresh physical plants use the complete nine-panel shape,
with raw 0 retained in one and external in the other. The first
seven panels are fitted, with W4/E5 reserved. Key recovery is
blind. A separate model with the known root checks construction
and does not supply solver state or hints. Each blind CP-SAT
call has 16 workers and a 120-second requested limit.

| Plant | Live positions | Search began | Branches | Result |
|---|---:|---:|---:|---|
| 112401 | 34,169 | 16.30 s | 169,841 | UNKNOWN at 123.33 s |
| 112402 | 33,824 | 16.46 s | 237,993 | UNKNOWN at 123.65 s |

The audit verifies all 82 phase/head coordinate updates and
the two pinned forward and inverse replays, including every
recorded live domain. It verifies the active-search markers
against the hash-pinned native logs. Coordinates are zero-based
and header-inclusive. The 1,036-symbol corpus is loaded to
verify its shape and hash. This is a solver capability result.
It does not settle the arbitrary-root candidate on the Eyes.

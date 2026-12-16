# Painless recovery check for the 93 inside-window ring ties

Freeze N933's ring mechanism and H1/H2/H3 tie counts 30/31/32. Use N931's
bit-blasted deleted-rank encoding with rotation fixed at label 0, no projected
bounds, no reflection constraint and no other rank pins in the timed runs.
The formula describes two previous outputs, removal of the newer one, and a
jump from the older one in the remaining ring. There is no plaintext crib.

Use both complete exposed N927 planted corpora and, only if both recover,
the complete Eyes corpus. Verify each known planted ring against its exact
CNF by pinning only the rank bits in a preflight, and replay the physical
jumps by deleting the card literally. Preflight also checks that the Docker
image matches the prior N825 build. Success on a timed run requires all CNF
clauses and all 93 ties to pass independent replay. An alternative ring is a
valid compatibility witness. Record agreement with the original planted ring
up to rotation/reflection separately. No unexplored data or forecast is claimed.

One run per eligible case, in sequence, with the previously used Painless
image, 16 Kissat workers, HordeSat local clause sharing, 16 CPUs, 32 GiB,
60-second solver time and a 90-second outer guard. Run both controls regardless
of the first result. Log worker activity and terminal status. A control
UNKNOWN means the capability gate failed. A target UNSAT report would need an
independent proof to count as an exclusion. No solver ranking, repeats, or
post-result setting changes.

Read all 1036 cells of each case. Coordinates are zero-based,
header-inclusive, half-open. Hash inputs, formula, keys, and logs.

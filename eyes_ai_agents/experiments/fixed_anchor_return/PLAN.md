# Marked-card return bounds for at most three absolute swap anchors

Test the community fixed-anchor swap-and-rotate family with arbitrary common
root. Each step emits the card at head h in [0,K), swaps it with one of at
most three fixed absolute anchor slots, then rotates the full 83-card deck
right by S. The actual model may choose a fixed anchor for each input.
Allow the choice to vary independently at each step in this necessary
projection. Require all usable anchors to land outside the read window
after rotation, so doubles are structurally forbidden. This is a premise,
and the Eyes' lack of adjacent repeats does not prove it.

Exhaust widths 27 and 37, all 83 right rotations including zero, and all
nonempty sets of one to three allowed anchors. Test both raw-zero framings.
Track one card, retaining every legal unobserved move. Each observed read
resets its possible next positions to the rotated anchor set. Use every
observed within-panel gap, and intersect all pre-first-read root positions
for each label across panels. Require one simultaneous root matching.
There are no plaintext equalities, cribs or assumed shared suffixes.

This is a complete finite parameter census for the one-card projection.
An exclusion rules out the full fixed-anchor mechanism at that setting.
A survivor is only consistency of separate one-card trajectories and their
initial matching. Use six workers and a total 180-second observation cap
per width. Preserve completion by stride and separate any capped jobs.
Independently audit the coverage and physical move semantics with miniature
exhaustion, retained large controls, and an independent target recomputation
of the decisive gaps and representative root-matching certificates.
All 1,036 target cells were previously exposed. Record input and solver hashes.

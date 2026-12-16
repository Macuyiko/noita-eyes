# Next-eye wheel tests for the four single-eye triggers

A fixed step per input is impossible for all four N588
triggers under either N577 policy. This holds with one or
two unknown eye orderings and with or without reversal
of the step by the source bit. The certificates force two
distinct eyes to have the same coordinate on one wheel.

Allowing each input two independent steps, one per source
bit, keeps trigger 11 or 30 compatible with the linear
constraints for the four N577 windows. All four full
Caboose gap choices exclude every trigger. With repeat-only
Caboose, trigger 30 is the only survivor among the tested
four, in both entry policies. This does not establish a
wheel ordering. It means no forced equality was found.

For a total decoder, the toggle eye must have one common
coordinate in both banks. Otherwise the previous bit and
arrival coordinate give two possible eyes at one coordinate
and no eye at another. Adding the common-coordinate
condition leaves the same residual cases unresolved.

Independent sparse replay checked all 234 exclusion
certificates from the raw positions. Five planted wheel
variants and a forced-collision toy passed. The first
elimination implementation failed on the toy because it
iterated stale row values after replacing a row. The fix
preceded all target runs. The full 1036-cell corpus loaded
and all windows were already exposed. Input and code hashes
are in the receipts.

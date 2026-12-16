# Affine drift with a 27 phase

The first-appearance screen tested 158 distinct multiplier tables
with arbitrary translation chosen by the emitted eye and phase.
Every policy excludes the same 69 tables. The remaining 89
include every constant multiplier except 1, seven eye-digit sign
rules, and one phase sign rule. This includes always reflecting.
The exclusions allow extra shuffling of previously emitted cards.
An independent backward expansion replayed all 207 certificates.
The initial numeric fixture caught a missing phase update before
any target run. The corrected fixture passed.

A second exact test left the sign bit arbitrary for each eye
and phase. The only aligned common-first-card followed by distinct
first cards satisfying the test conditions is the E3/W3 pair from
N457. It requires opposite cumulative signs. That is satisfiable
by itself under all policies, with no translations or reset order
tested in that check.

All 1036 exposed cells were loaded, with raw 0 external.
The checks are conditional on a common reset and the tested
plaintext equality policy. No prediction split was used.


When the affine update is the entire shuffle, repeated reads must
follow the same trajectory as first reads. Adding their equations
excludes every one of the 89 remaining tables under each of the
three policies. Independent backward expansion checked all 267
additional collision proofs. Hence the tested affine wheel needs
additional moves to remain viable, even if every symbol may have
a phase-dependent read slot.

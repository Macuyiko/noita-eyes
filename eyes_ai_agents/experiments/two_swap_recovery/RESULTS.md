# N407. Joint two-swap key recovery

The model shares a reset, hidden slot and optional extra disjoint
swap per read head. A bit-vector solver tracks each emitted card
from reset or its previous emission. A slot-renaming gauge fixes
the reset order. The positive fixture is solved from ciphertext
and the repeated-card negative is unsatisfiable. The fixture
checks compatible recovery, not uniqueness of the planted key.

A 51-head key reproduces all 162 fitted prefix cells and all
equality constraints present in those prefixes. The independent
decoder and re-encoder check the key. Freezing its active heads
gives 198 decoded body cells in total, with 20 to 26 per panel.
Assigning no-op extras to untrained heads can reproduce all
ciphertext if those heads are enabled, but violates 112 of the
139 P4-derived groups. That padded replay has no evidential
value as a solution.

The 1027-cell body model has 50,406 assertions. Its 45-second
solver budget returned UNKNOWN with timeout and no key. This
does not exclude the mechanism. All data were exposed, raw
zero external, and no language score or plaintext claim is made.
The prefix replay diagnostic is retrospective.

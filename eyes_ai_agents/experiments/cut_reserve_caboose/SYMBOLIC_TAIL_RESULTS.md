# Full-tail boundary for the retained eight-reversal schedules

The explicit schedule product was stopped after the precheck showed
millions of surviving combinations. The replacement encodes only
the new moves symbolically, while fixing all 58/61 previously
fitted move bits. Both full-tail plants passed with those prefix
bits supplied. The adjacent-double negative passed.

All 42 gap-11 and 16 gap-12 seeds are infeasible for complete
W1 raw[40:103) and E2 raw[45:118) with the shared read word.
No target solve capped. For either gap, the longest E2 span
compatible with complete W1 is E2 raw[45:110). Adding raw110
rules out every seed. Even W1 raw[40:98) cannot be combined
with complete E2. Removing the head ties allows complete tails
under both seed inventories.

A post-result deletion audit at W1 raw[40:103) and E2
raw[45:111) gives the same inclusion-minimal set of tied offsets
for both gaps, 16 and 21 of the 24-slot word. Keeping just those
two equalities across the four copies is enough for infeasibility.
Either alone admits a fit. This does not establish which equality
or movement assumption is false. The exclusion is conditional on
the retained schedule inventory, cut and reversal model, and
independent entry decks with shared classes.

Independent literal replay verifies all saved boundary keys and
the exact seed inventories. The solver's infeasibility certificates
were not externally proof-checked. The full 1,036-cell corpus
was exposed. Raw coordinates are zero-based, header-inclusive,
and half-open. No historical key or plaintext was recovered.

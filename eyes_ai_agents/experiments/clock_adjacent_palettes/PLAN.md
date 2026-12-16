# Shared periodic clock with adjacent disjoint output palettes

The state advances by one on every input, independently of the input.
Each panel has a freely chosen initial phase of the same clock.
Every phase emits from a fixed palette. Any input is allowed at any step,
so a universal ban on doubles requires disjoint neighboring palettes.
With palette sizes unrestricted, placing all observed symbols at
consistent phases is sufficient for a fit. A fixed alphabet or fixed
key schedule would add constraints.

Use the complete corpus in both first-symbol treatments. Search in
ascending period order through total panel length plus nine, which
allows a one-phase guard between adjacent panels. Cap each period at
100,000 offset assignments. A period is ruled out only by exhaustion.
Stop at the first valid offset tuple and retain any unknown periods.
Try a common reset as a separate exact check. The shortest shared
clock is fit from all nine panels, with no held-out claim on the Eyes.

Two physical controls choose random inputs from even-period clocks of
length 14 and 16, with 37 outputs at every phase. Fit the first seven
panels and check that their underlying generating clock extends on
W4/E5 with its known offsets. This validates compatibility and the
transition rules. A fresh fit may find smaller periods or a different
schedule and is not expected to recover the generating chart exactly.
Also apply the same minimum-period search to two raw-panel Euler shuffles
that preserve the first three symbols, directed adjacent pair counts and
panel endpoints. These descriptive controls do not constitute a p-value.

The first run found period two for both even-period plants. The even
and odd categories in that generator give the relaxed model a valid
two-phase schedule. Keep those controls and add two odd-period
37-output plants of length 13 and 15. Each advances its read window
by the nearly half-turn needed to wrap on the chosen period. This
tests whether a planted longer period can be detected without trivial
parity separation.

After measuring the observed-palette bound, test whether its two
earliest Eyes schedules extend to width 37, with a single assignment
of 83 labels to two parity banks. A phase may use its own bank and
its forced observations. Any label forced at either neighboring phase
is forbidden here. Search only for a witness, with a 15-second CP-SAT
budget and 16 workers. An unsuccessful fill would give no exclusion.

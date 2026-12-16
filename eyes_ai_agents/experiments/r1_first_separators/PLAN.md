# Infer the first separators before any deck update

Use N1211's stationary-ordinary R1 model with one reset deck and word
position zero at panel start. The separator has four distinct
homophones, selected by position modulo four. The remaining labels
occupy 29 two-slot pools and seven three-slot pools. Any allowed
boundary update is free in this test. The first word has no prior
separator output, so the avoid-previous fallback cannot start:
successive phases in a pool differ, and other pools are disjoint.

Enumerate every unordered set of four separator labels, then enforce
the implied phase for the earliest of those labels in each panel.
A panel may have no separator. Across all preceding reads require a
single residue modulo two or three for each label. Verify that every
label can be placed into the corresponding residue bins, respecting
all five capacities. These tests characterize compatibility of the
full first words with a shared pool assignment. Content after the
first separator is outside this constraint.

Test both raw-0 and raw-1 reset framings. Record the full surviving
label sets and first-separator locations, model scope, and any
forced positions. Load the complete exposed corpus. Verify two
matching-shaped physical controls with independently generated
arbitrary decks and updates, including a no-separator panel.
Repeat one under a global label permutation. Confirm the native
phase and capacity decisions against exhaustive tiny assignments
and an independent replay. Keep native candidate counts and bound
the run at one exact pass per framing and dataset.

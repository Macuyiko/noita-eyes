# Physical key for the eye-selected swap

Encode N462 with one fixed transposition or identity for each
eye and phase. Common reset; position labels are gauged to the
reset card labels. Raw 0 external. The phase starts zero and
toggles after emitted 27. Each input symbol has one distinct
read slot in each phase. Allow up to 83 input symbols, represented
by a bijection from phase-zero to phase-one slots. Test full139
only. Use all body cells and no plaintext language or crib.

Intern ciphertext-prefix paths. For each constrained emission,
trace that card backward to the reset through the prefix trie.
A symbolic transition compares its slot with the two endpoints
and exchanges them when equal. Equal reads constrain slots.
Across phases impose an injective correspondence for the read
groups observed in both. Other groups may merge. Require at
least 75 distinct nonidentity phase-zero updates (N462).

Run a small generated full-key recovery and same-state collision
control before the exposed target. Search one target instance
for 600 solver seconds, no retry. Report timeout as UNKNOWN.
On SAT, extract the full key, extend the phase correspondence
to a bijection, and independently decode, encode and check all
assumed equalities. No prediction split. All 1036 cells exposed.

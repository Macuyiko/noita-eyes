# Paired prose beam and cross-panel first-word constraints

Follow N1178 with an actual blind paired beam. Model: arbitrary common
permutation of 83 slots, width 27, slot 0 separator, a-z in slots 1..26,
raw 0 external. Supply cipher stride 37 and the *correct* trigger action
on plants; this is an easier recovery test, not arbitrary-action recovery.
Select E1 and W2 from different opening groups. Score one character of E1
then one of W2, cycling, sum of frozen N1178 Holmes 4-gram scores. At every
read bind the same global card<->root-slot bijection. Separate frame, rotation
and LM context for each panel; reset LM to three spaces. Compare:

1. Only the paired ciphertext and the bijection.
2. Before every prune, also require that each of the seven training panels
   independently has at least one whole Holmes-vocabulary first word plus
   separator compatible with the current root bindings. This is a necessary
   test for the lexical hypothesis, not a fixed plaintext crib. Different
   panels' completion witnesses need not be jointly compatible.

Before the first separator, ordinary rotations determine every root slot
from the proposed letters and separator, independently of the action.
Deduplicate words, reject self-inconsistent bindings, compare support under
all seven constraints. Words at the start of a panel only; other words
remain unrestricted character streams. Repeated ciphertext is counted
once as a binding; the two branches are scored as distinct text samples.

Use the two previously exposed N1178 prose controls (match their input/key
hashes) plus two fresh Grimm passage draws with the same construction and
seeds 118311/118312. Alternate Mongean and reciprocal-after-rotation.
Do not silently replace a draw if its opening is outside the vocabulary.
Report whether the source's first words are supported, and whether E1/W2
diverge immediately or later. Sweep 1,024, 32,768 and 1,000,000 paths,
through 80 characters per panel or first irreversible true-prefix loss.
After each generation retain top cumulative score, ties by parent index
then head; neither pruning nor ranking uses the truth. Record the planted
rank at pruning (among generated children, not a global plaintext rank),
causal reasons for elimination, and exact last surviving paired depth.
Controls: compare a globally permuted copy at the largest width; independently
compare small blind beams to physical list replay, including lexical guard.
Cap each native call at 600 s / 1 billion tested children. Cap = UNKNOWN.
W4/E5 reserved; the full 1036-cell Eyes were already exposed. If all four
plants survive the guarded million beam, require continuation to training
key and frozen reserve prediction before any Eyes fit. No target fitting
otherwise. If both arms lose, measure the privileged upper limit of the
idea by supplying *all seven true first words* as root bindings with the
same million width, run to depth 80 or loss. This diagnostic is not blind.
Keep the old experiment and concurrent arbitrary-map work unchanged.

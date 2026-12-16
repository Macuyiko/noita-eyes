# Common-state fork replay for slot 82

Keep the same slot-82 physical rule. At each known shared
prefix, allow an arbitrary deck at the split, then require
one deck and one safe input set across all outgoing panels.
Use 16 cells per branch at raw3 for all panels, raw25 for
E1/W1/E2, raw6 for W2/W3 and raw21 for E4/W4/E5. Also
attempt all 1,027 body cells from a common reset. Use a
parent-first tree schedule, prioritizing already seen eyes
and immediate repeated labels. Budget 30M nodes per case.
Known-key three-branch plant and literal physical replay.
No plaintext ties. All actual ciphertext was exposed.

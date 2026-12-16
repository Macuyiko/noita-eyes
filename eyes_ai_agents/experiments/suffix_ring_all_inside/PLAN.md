# N933 joint ring under inside-window state convention

Use the full N927 mechanism and its two full planted controls.
From each of H1/H2/H3's entry-trimmed policies, remove exactly
its first retained tie. This leaves 30, 31 and 32 equalities.
Each equality now uses two preceding symbols entirely within its
own aligned windows. Test their joint feasibility with all 82
jumps, one 83-label ring, and unmodified raw0 external/raw1:3
warmup. The alignments still have hypothetical equal inputs.

Compare two exact encodings, one deleted-rank modulo82 and one
centered modulo83 with recomputed residue bounds. Allocate 30
native seconds and 16 CP-SAT workers to each, sequentially.
The deleted-rank model introduces ranks only for labels in the
retained triples. Distinct ranks extend to a complete permutation
by filling unused slots with unused labels. Fix rotation and
reflection using the lowest three active labels in that model.
The centered model uses its generic rotation gauge, without the
discarded H3 edge or orientation. Neither receives a key hint.

Check both full control rings in both models using fixed rank
clones. Independently replay any unknown-key witness over every
emitted cell and check its ties under all three policies. Save
search logs, raw coordinates, solver counts and all hashes.
No native negative counts as a certified exclusion without a
checked proof. No alphabet, language or prediction claim.
All 1,036 cells loaded and previously exposed.

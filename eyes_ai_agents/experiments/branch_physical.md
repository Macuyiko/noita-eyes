# N2226. An adjacent packet exchange on top of a cut fails at eleven uses

Use N2224's guarded common reset before raw 1 on all nine bodies and 123 hypothetical interior ties. Pick exactly two fixed shuffles selected by the input after reading its slot. A rotates the 83 slots by any step s. B exchanges two adjacent nonempty packets, preserving internal order, then rotates by s. Exactly eleven uses of B across the corpus. Free initial order and arbitrary readable slots. No language or numerical interpretation of labels. All data exposed, zero-based raw header-inclusive coordinates. This is a feasibility test, with no prediction split.

The zero step would violate the guard on every ordinary read. Translate the deck to put the first packet boundary at slot zero. Exchanging after rotation merely changes the boundary. Packet lengths adding to 83 give a second rotation. The result also covers lifting a contiguous packet and inserting it elsewhere without reversing it, since this exchanges that packet with the intervening cards.

## Computation

Use N2225's 1572 necessary placements on E1, W1, E2 from raw 25 to end with their common entry deck. Unlike N2218 this uses only interior matches in the five specified alignments and counts actual departures. No new E1 passage ties are imposed.

1. In units of s, subtract elapsed time from each card position. Between exceptional steps the result is constant. Link positions at tied reads by their elapsed time differences, sharing the initial position of each label across panels. Reject inconsistent phases, slot collisions, incompatible input classes and unreadable landings in these components. All 1572 remain.
2. Use N2218's relaxed offset propagation. Packet lengths L,R yield extra displacements 0, R/s and -L/s modulo 83. Allow each card to choose independently. Try every padded triple 0,a,b with 0<a<b<83. This leaves 2617560 timing and triple combinations, at least one for every timing. The retained lists are identical for timings differing only on E1.
3. Drop E1, leaving 444 distinct W1 and E2 schedules. For each triple and s=1..82 let u<v be the sorted residues of sa,sb. For a proper adjacent exchange L+R<83 forces R=u and L=83-v. Pure rotations are covered by testing each possible nonzero extra displacement at unit step, using the invariance of two rotations under multiplying slot numbers by a unit. Identical A and B cannot meet the lower bound. The physical search checked 86630376 cases and retained zero.

For the last check, join ciphertext labels at each tied position. The most connected label belongs to a 33-label component on the target. For every possible entry slot of that label, propagate the other entry slots by evaluating the physical trajectory forward to one tied read and backward from the other. Check consistency on cycles, distinct entry slots, incompatible input classes and every read of the involved labels against guarded landings. Any complete solution would pass on this component. An earlier diagnostic using only trajectory equations was stopped after 96 schedules because it left millions of candidates. Its partial counts play no role in the exclusion.

## Audit

One generated example for each of the 444 projected schedules passes both the relaxed and physical tests at its known parameters. These are three-tail controls with matched positions, a guarded alphabet and common entry, not claims about nine-panel attainability. A second Python simulator uses actual deck lists and directly exchanges slices. It accepts 444 further generated cases and rejects one sampled target case per schedule. Only the C++ test was exhaustive.

Compile experiments/phrase_offset.cpp to tmp/phrase_offset.exe and experiments/branch_physical.cpp to tmp/phrase_physical.exe with g++ -O3 -march=native -fopenmp -static. Run python -B experiments/branch_cut.py, then branch_physical.py and branch_replay.py from the repository root. The first step regenerates branch_cut.json, archived here as branch_cut.json.gz with the uncompressed digest in branch_physical.json. The latter also stores key and input hashes. Sample results are in branch_replay.json.

No exclusion of more frequent exceptional moves, reversing packets, nonadjacent exchanges, other ordinary permutations or relaxed plaintext ties follows.

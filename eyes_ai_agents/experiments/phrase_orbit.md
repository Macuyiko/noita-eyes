# N2229. A space-triggered packet exchange fails without a cap on space count

All panels previously exposed. No prediction split. Use the N2227 repaired-boundary hypothesis with the N2213 common replacement template, single space input, no adjacent spaces and no doubles by design. Start from any common deck at raw 24. W1, E1, E2 only. Raw zero-based header-inclusive coordinates. All 238521 partial masks retained in N2227 enter, verified by digest. No assumption of identical one-letter words or of a particular alphabet size.

A nonspace cuts right by s. A space reads slot h and exchanges adjacent packets of lengths l and r before the same cut. Translating slot numbers lets the packets start at zero without fixing h. An exchange after cutting has an equivalent translated boundary. The guard excludes zero ordinary step. The search covers all 82 nonzero steps, 3403 positive ordered length pairs summing to at most 83 and 83 space slots, hence 23160818 parameter combinations. This includes pure cuts with redundant representations. Reject a space move fixing h.

## A closed route through the deck

E2[61] and E2[73] both emit 77 at the proposed space slot. The twelve moves between them are a space move, the nine moves determined by the field Y, another space move and an ordinary move. That product must fix h. No landing at another readable slot suffices. This test needs only Y's mask and the shuffle.

For each projected mask surviving that test, link the starting slot of each ciphertext card to the slot of each template token via the permutation preceding its read. Repeated reads of one token use the same slot. Pin the space node to h. Propagate forward and backward, rejecting inconsistent paths, two cards at the same origin, ordinary inputs at h, and landings in the readable set. For other connected components containing cycles, independently try all 83 origins of one node. Ignoring disconnected trees and cross-component collisions relaxes the test. An empty component domain excludes the candidate.

The table reports surviving combinations of physical parameters and distinct projected masks. At each row, extend survivors with all longer matching masks. W1 and E1 start at raw 24 and end at the listed position inclusive. E2 ends five positions later. The E2 return is imposed throughout.

| Last raw | Combinations tested | Retained |
|---|---:|---:|
|31 after return check|7497190|843810|
|36|5062860|1169972|
|41|children of the preceding row|2369554|
|45|15213172|3879980|
|48|17429256|4151258|
|50|8137110|3653626|
|53|10317942|48514|
|56|72872|0|

These short endpoint tests depend on prior N2227 filtering using the full three tails. They do not prove an exclusion from the short prefixes alone.

## Independent checks

Python explicitly rotates and exchanges slices of a deck of original slot numbers. For all 72872 final extensions the space-connected component passed through 53. Its first failures were 54240 through 54, 240 through 55 and 18376 through 56. The remaining 16 failed when separately pinning other tokens and trying all slots. This independently checks the last stage, not the full earlier enumeration. There were 128 planted packet keys with known masks sampled from the 238521 and parameters conditioned on the return. All passed the reference check and all eight C++ endpoint checks at their known parameters. The plants validate retention only. No key recovery or achieved language model is implied.

Build phrase_orbit.cpp, phrase_orbit_extend.cpp and phrase_orbit_control.cpp in experiments with g++ -O3 -march=native -fopenmp -static as matching executables in tmp. Regenerate tmp/phrase_letter.txt per N2228 if needed. From the root run python -B experiments/phrase_orbit.py then redirect tmp/phrase_orbit.exe standard output to tmp/orbit_result41.txt as ASCII. Run python -B experiments/phrase_orbit_extend.py and python -B experiments/phrase_orbit_audit.py. Key and input digests are in phrase_orbit_audit.json. Intermediate result hashes refer to the recorded line endings.

This conditional exclusion leaves other text structures, additional triggers, other shuffles and weaker guards open. It removes the eleven-use restriction of N2226 at the cost of the different and stronger template and space assumptions.

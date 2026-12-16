# History-dependent choice between two nearly identical permutations

All nine panels from corpus.json, raw zero-based start 0 or 1 to end. All exposed. No plaintext assumptions, alignments or plaintext size limit. No prediction split. Exact compatibility tests with timeouts marked unknown.

## What changes

N1935/36 use a fixed shuffle flag for each input slot. Here each cell in each panel can choose either permutation independently. This includes a hidden switch driven by position, previous plaintext, or previous ciphertext. Each cell emits the card at a slot in the same fixed set H. Its actual update must send that card outside H. This is a sufficient mechanism for universal no doubles. It is stronger than merely observing no adjacent doubles. The deck resets to the same arbitrary permutation in every panel. The two fixed updates agree except for exchanging two destinations.

An unchanged cycle of length m needs m distinct labels whose occurrence times never differ by one modulo m, since readable positions must lead to unreadable ones. The audit checks all 83 lengths in each frame. With no untouched cycle, one of the two permutations is a full cycle, since swapping destinations in two different cycles merges them. Name that permutation left rotation by one. The other swaps positions 0 and d first, then rotates. Either endpoint may be the origin, leaving 41 separations. The two path lengths are d and 83-d. This argument uses no choice determinism.

## Tests

route_span checks only the initial journey before reaching the end of one common path. A label starting j steps from the end forces readability at distance j-t for sightings at t<=j. Positions forced readable cannot be adjacent. Even the formal 83-slot path passed in both frames. This ignores end routing and can never certify a physical solution. 60 small exhaustive comparisons and 12 generated examples checked.

route_safe and route_scan use the earlier physical token CNF with all slot-to-switch bindings removed. For either switch endpoint the current event must actually send the card outside H. For other slots both moves agree. The retained existential safety clauses are redundant on used slots, and unused slots can be removed. Earlier N1934 allowed unsafe actual landings. An initial label with sightings one tick apart across panels must have encountered a branch by the earlier tick. The two sighting times cannot both be inside an unbranched path. All cases get 120000 CaDiCaL conflicts. route_extend retries 12 unresolved cases with 260000 conflicts and necessary single-card reachability clauses when there are two through four possible destinations. Solver UNSAT outcomes have no separate proof certificates.

Each case has a pinned generated example with a shared shuffled deck, same panel lengths and a safe layout. The audit regenerates its input and checks both choices occur at the same head, rechecks safety, hash and coverage. These are encoding checks, not blind recovery. Run uv run --no-project --with python-sat python -B experiments/NAME.py for route_span, route_safe, route_scan, route_extend and route_audit in that order. JSON files hold hashes and results.

## Result and the two pairs of links

Of 82 distance/frame cases, 58 were UNSAT on the first scan. Seven additional exclusions came from the longer retries. route_split covers the remaining raw0 d1 by the six possible truth triples for H at 0,1,82. If both 0 and 82 are readable, an emitted card at 0 has no safe landing (0 or 82), so the remaining two triples are unnecessary. All six fail. In both frames only d=2 through 9 are UNKNOWN without ties. All 82 distinct positive controls and 12 repeats passed. The supported conclusion about geometry is conditional on the specified two permutations, guaranteed unreadable landing and shared initial state.

Define two sets of candidate equal-input links, raw zero-based:

* A: W1[44] ~ W1[74], W1[48] ~ W1[78].
* B: W3[26] ~ E3[27], W3[28] ~ E3[29].

Every link involves ciphertext 19 on one side and 13 on the other. To test each link find all ordered starting positions of these two cards such that their sets of reachable slots at the two times intersect. Relax to independent routing per card even inside one panel. Intersect the resulting sets for one link from each group. route_pair directly propagates sets forward. Every combination is empty at each unresolved separation except with the second A link, at raw0 d6 (10 pairs per B choice), raw0 d9 (30 or 34), raw1 d9 (22 or 24). route_late recomputes via reverse slot ancestry, keeping the union over either B choice with second A. With only this necessary restriction on initial ranks and no actual equality clauses, full physical guarded replay is UNSAT in all three (42263, 50454, 37192 conflicts respectively, 120000 budget).

Thus under the model either neither A match holds or neither B match holds, possibly both groups fail. No individual plaintext equality is asserted. Even one match from each is too many. This does not exclude arbitrary two-class shuffles differing at more than two slots, private initial decks, or dependence on restricted plaintext to prevent doubles. No claim that all 16 remaining cases fit.

After route_audit run route_split, route_pair and route_late the same way. All tests are retrospective.

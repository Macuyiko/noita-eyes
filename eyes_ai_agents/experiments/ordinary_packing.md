# N2164 and N2165. Packing ordinary card paths on the same wheel

Shared initial deck, fixed readable slots H. After each emission
(including the last) the emitted card is outside H. Actual updates
may be arbitrary permutations. Compare each update with a single
fixed 83-cycle P. Count one departure for each card whose destination
differs from P, separately on each step in each panel. No plaintext
ties or numeric card ordering. All observations already exposed.
Both starts are raw zero-based [start,end), all nine panels.

Normalize P to +1 by numbering its positions along the cycle.
If card c never departs in panel j, every read time t in that panel
requires x_c + t in H and x_c + t + 1 outside H (mod 83), where x_c
is the card's initial position and time is relative to the chosen
start. This follows even if every other card leaves its ordinary path.
The union of required readable positions therefore has no two neighbors.
Distinct cards have distinct x_c.

## N2164

30 cards individually have neighbor-free times across all nine panels
in either frame. The largest subsets with jointly consistent translated
times and distinct initial positions have sizes 16 (start 0) and 17
(start 1). Thus at least 67 or 66 **distinct** cards must depart at
some point, respectively. A surviving placement only solves a relaxation.
See ordinary_clique.json. The 24 tiny brute-force checks and four
planted rotations use the same search. A preliminary random 83-card
plant was interrupted during search and replaced by full coverage of
its readable set for the rotation checks, prior to target runs.

## N2165

For each card enumerate all largest subsets of panels with neighbor-free
union of read times modulo 83. If the maximum size is k, its cost is at
least 9-k. These minima sum to 69 in both frames. A card achieving
that cost must have one of the enumerated unions on its unaffected
panels. Cards paying more are freely omitted from the packing.

The search branches on including each next card, each possible union
and each initial position. A common rotation fixes the first included
position to zero. Discard occupied positions and translations with a
neighbor in any chosen translated union. Stop branches unable to beat
the best count even if every remaining card fits. The bitset version
precomputes legal relative offsets. Every returned placement is also
checked directly using sets.

| Start | Max cards at minimum | Extra departures | Total lower bound | Steps if exceptions differ in 3 slots |
| --- | ---: | ---: | ---: | ---: |
| 0 | 40 | 43 | 112 | 38 |
| 1 | 41 | 42 | 111 | 37 |

These bounds do not add to N2164. No sufficiency claim for the other
cards, for all paths of included cards, or for any cipher. An exception
can move multiple cards in a single panel step. Both results require
an ordinary full cycle. Multiple cycles retain N2163's separate bounds.
Synchronization does not bound motion of unseen cards by itself.

Reproduce with Python -B experiments/ordinary_clique.py and Python -B
experiments/ordinary_fast.py. The latter also compares against the
direct search in ordinary_packing.py for both 48-card subproblems with
at least eight residues in each option and 40 planted examples with
random swaps. See ordinary_fast.json for hashes, returned placements
(card, time mask, position) and node counts. No fitted cipher key.

# Read-head and slot capacity with an arbitrary shared deck

Naugam's universally no-double swap-and-rotate model
requires K >= 23 in both raw0 framings. No plaintext
ties, fixed numeric key order or language is assumed.

The N504 bound counted partner moves at each time.
This pass assigns a separate price to each edge of
the ciphertext prefix trie and each possible read
head. A card moving as a partner forces a specific
head. Such a move pays the corresponding price and
reading the emitted card credits it. Every physical
trajectory has nonpositive total cost because each
debit has a matching credit, while moves after a
card's last relevant observation can be omitted.
Minimize separately per card and initial slot, then
use an exact common-deck assignment.

All four remaining K22 pairs in each framing give
positive lower bounds. The certificates cover
(D,S)=(19,3),(20,2),(63,81),(64,80).
The supplied D33 S8 K41 example passes.

Adding a nonnegative occupancy price at each edge
and slot charges overlapping card trajectories.
Its physical capacity is one card per slot.
The K23 screen excludes (22,1) and (61,82) when
raw0 is external, with integer margins 43 and 28.
Other K23 cases remain unresolved in both framings.
The independent checker used literal rotating
coordinates and a separate matching implementation.
All ten positive certificates and the known-key
topology controls passed. Uniform head prices
reproduce the earlier trie timing bound.

## Physical shared-key recovery

Use only the two-thirds calibration prefix to derive
64 candidate initial decks from the capacity matching.
Select the four best physically scoring seeds, run
the same annealing budget as N503, and freeze the
selected result for reserve replay.

| Case | Random-seed illegal edges | Matching-seed illegal edges |
| --- | ---: | ---: |
| Raw0 included plant | 74 | 79 |
| Raw0 included Eyes | 94 | 90 |
| Raw0 external plant | 62 | 50 |
| Raw0 external Eyes | 90 | 78 |

These are forbidden distinct training edges for each
training-selected deck. The matching seeds require
extra computation. Neither planted key nor a valid
actual calibration key was recovered. Frozen reserve
replay gives no physical shared key. An independent
literal per-panel replay verified the scores and
selection. No language mapping was inferred.

All 1036 cells loaded and previously exposed. Exact
input and code hashes are retained with the results.
Raw coordinates zero-based, header-inclusive and
half-open. The bound is conditional on shared reset,
fixed offsets and universal no-doubles.

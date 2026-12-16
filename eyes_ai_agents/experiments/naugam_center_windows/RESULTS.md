# Center-out search finds two additional 32-cell witnesses

For the 83-card swap-and-rotate model with D=33, right S=8 and K=41,
center-out search found witnesses for E1[18:50) and W1[20:52) after
forward and reverse search each hit the 100,000-node cap. Each witness
explains its entire interval from one entry deck. Across all three orders,
23 of 27 selected short target intervals had a witness. Every whole
body reached the cap, including both known-key controls.

| Dataset | Forward | Reverse | Center-out | Distinct short intervals with a witness |
|---|---:|---:|---:|---:|
| N913 uniform | 10 | 16 | 15 | 21 |
| N913 biased | 21 | 19 | 20 | 24 |
| Eyes | 19 | 11 | 16 | 23 |

Each dataset has nine panels. The screen used one 16-, 24- and 32-cell
body window per panel, chosen for the greatest number of repeated
cells, with earliest ties. It also used all nine whole bodies. The
center-out order was chosen using only ciphertext recurrence. Both
directions use the same interior deck and label assignments. This tests
how much search order helps under equal per-arm node caps. The positive
controls show that lack of a witness at this cap cannot exclude the
model. Some selected intervals overlap and all target data were
previously exposed.

The producer checked 828 small search cases against complete legal input
enumeration and replayed both complete known-key source datasets. The
separate audit rebuilt the interval selection, checked that each search
order covers a contiguous expanding range, and replayed all 147 returned
decks with a card-position implementation. All 324 searches finished
their prescribed finite budgets. Full-corpus compatibility, shared reset,
and plaintext remain unresolved. Coordinates are raw zero-based,
header-inclusive and half-open. The result records file and key hashes.

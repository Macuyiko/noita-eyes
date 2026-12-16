# N2228. The proposed space rule puts exactly one separator at raw 26 across three panels

All ciphertext exposed, no prediction split. Use the repaired N2227 template on W1, E1, E2 with one special space input, all other inputs ordinary, no adjacent spaces and no doubles by design. Raw zero-based header-inclusive coordinates. No language or plaintext established.

## Five ways to split

The decks agree at raw 25. All three inputs at 25 are ordinary by the space at 24. W1 is ordinary at 27 by the N2227 return argument, which uses later positions. Both W1 and E1 are ordinary at 28 because they have a space at 29.

* W1 and E1 must choose different move sequences on [26,28). Otherwise their identical continuation through 33 would contradict W1[33]=25 and E1[33]=40. This only needs equal moves at 29 through 32 and equal inputs at 33.
* W1 and E2 must likewise split on [26,28). Otherwise E2[27]=W1[28]=52 would be both unreadable and readable before 28.
* The first space in this interval cannot occur simultaneously in two panels. Until then their decks are identical and the sole space slot would emit the same card. The three outputs at 26 are all distinct, as are the three at 27.

If no one used a space at 26, both E1 and E2 would need it at 27, impossible. Exactly one panel therefore starts its field with a one-letter word. If it is W1, E1 and E2 can independently wait or use 27, except that they cannot both use 27. If it is E1 or E2 the other must use 27. A dash below denotes neither 26 nor 27.

| W1 | E1 | E2 | Surviving interiors | All isolated letters identical |
|---|---|---|---:|---:|
| - | 26 | 27 | 56420 | 42336 |
| - | 27 | 26 | 57049 | 36638 |
| 26 | - | - | 34271 | 27160 |
| 26 | - | 27 | 54921 | 43422 |
| 26 | 27 | - | 35860 | 31747 |

All five have separately verified physical keys on [24,35) only. Each uses 37 available slots, ordinary +1, one fixed shuffle at slot 0, and a common entry deck before 24. Both shorter fields end with a space at 29, E2 at 34. No other spaces except at 24 and the shown times. W1 and E1 have identical inputs [29,35). Even the one-letter inputs match when there is a second isolated letter within this extract. The early exploratory fit missing the boundaries was superseded. No compatibility of these five keys with later panels is claimed.

## How much letter information does a space pattern reveal?

The table counts necessary checks on the full tails [24,end) via N2227. The right column merges all ordinary inputs flanked by spaces in the assigned region, including token 66 in the common three-input connector. No specific letter is assigned. This leaves 181303 patterns. These counts do not measure probabilities.

For each of 238521 interior patterns collect distinct pairs of template tokens marked ordinary whose slots must coincide by forward and inverse equality propagation. 226968 have none, 11507 have one, 38 have two and 8 have three. These are additional identifications between different tokens only. The test can miss further implications of the finite deck. A missing equality is not evidence that the letters differ.

Generate 64 messagesets with these shapes, random guarded permutations (ordinary +1) and random ordinary letters on 36 available nonzero slots. At the true schedules the procedure recovers only 22 of 1296 true ordinary token-pair equalities. Enforcing identical isolated letters leaves 34 of these 64 cases. For another 64 sets with the isolated letters made identical it retains all 64 and recovers 37 of 2290 true equalities before imposing that knowledge. Every recovered pair was correct. Controls measure sensitivity at the known schedule, not how often arbitrary ciphertext can fit. Partial equality propagation alone offers poor leverage for reading the text even with correct spaces.

## Reproduction

Compile experiments/phrase_boundary.cpp and phrase_letter.cpp as matching tmp executables with g++ -O3 -march=native -fopenmp -static. From the repository root run python -B experiments/phrase_letter.py to regenerate tmp/phrase_letter.txt and check the N2227 digest. Run uv run --no-project --with ortools python -B experiments/phrase_solo_audit.py to replay the saved keys and recompute counts and controls. The audit JSON stores hashes and token pairs. Optional phrase_open.py rebuilds the five keys with eight CP-SAT workers and a 20 second cap per opening. All returned solutions with search branches. Parallel solver runs may give different keys.

# Compact letter-blind ciphers with structured starting decks: no key fits

**No enumerated key decodes the Eyes.** The search covered about 9.7 x 10^16
combinations of starting deck, normal step and trigger action, with the
trigger slot left free. Every candidate failed inside the first 87 cells of
the 1,036. The relabelled control gave the same picture, so there is no
near-miss signal either. This is a scoped exclusion, not a statement about
the whole family: a hand-shuffled deck is untouched.

## Model

A deck holds the 83 symbols. A plaintext character reads slot `p` in
`[0,K)` and emits the symbol there. The deck then changes by a fixed slot
permutation `A`, or by `B` when `p` equals one trigger slot `j`. Neither
depends on which other character was read. All panels start from one deck.
`ord` means raw 0 is an ordinary enciphered cell; `ext` means the deck
starts at raw 1. A key passes only if every cell of every panel decodes
inside the window. No plaintext equalities, cribs or language scores are
used. Details and premises are in PLAN.md, written before the run.

The operation list has 30,298 distinct slot permutations (ops.py): all
affine index maps, all swaps, block reversals, prefix and suffix rotations,
single-card moves, triple cuts, faro, Mongean and milk shuffles, pile
deals, Josephus orders, power and exponential maps. A core subset of 1,493
is used where the full list is too costly. Each operation `X` is tried as
the trigger action in three forms: `X`, the normal step followed by `X`,
and `X` followed by the normal step.

## Results on the Eyes

| Decks | Normal steps | Actions | K | Framing | Deck-step pairs | Hits | Deepest prefix |
|---|---|---|---:|---|---:|---:|---:|
| All 6,806 affine orders | identity + all 30,298 | 30,298 | 59 | ord | 2.1 x 10^8 | 0 | 76 |
| same | same | 30,298 | 59 | ext | 2.1 x 10^8 | 0 | 87 |
| Each operation and inverse on numeric order, all 83 cuts | 83 strides | 30,298 | 59 | ord | 4.2 x 10^8 | 0 | 76 |
| same | same | 30,298 | 59 | ext | 4.2 x 10^8 | 0 | 77 |
| Park-Miller, seeds below 2^20 | 83 strides | 1,493 | 59 | ord | 2.8 x 10^9 | 0 | 77 |
| MSVC LCG, seeds below 2^20 | 83 strides | 1,493 | 59 | ord | 2.4 x 10^9 | 0 | 78 |
| ANSI LCG, seeds below 2^20 | 83 strides | 1,493 | 59 | ord | 1.4 x 10^9 | 0 | 75 |
| Python Mersenne Twister, seeds below 2^20 | 83 strides | 1,493 | 59 | ord | 7.0 x 10^8 | 0 | 69 |
| The same four generators, seeds below 2^18 | 83 strides | 1,493 | 42 | ext | 1.8 x 10^9 | 0 | 38 to 41 |
| Park-Miller, every state (2^31 - 2) | 83 strides | 1,493 | 42 | ord | 5.7 x 10^12 | 0 | 46 |
| ANSI LCG, every state (2^32) | 83 strides | 1,493 | 42 | ord | 5.7 x 10^12 | 0 | 46 |
| MSVC LCG, every state (2^32) | 83 strides | 1,493 | 42 | ord | 1.0 x 10^13 | 0 | 45 |
| Python Mersenne Twister, seeds below 2^28 | 83 strides | 1,493 | 42 | ord | 1.8 x 10^11 | 0 | 41 |

"Deepest prefix" is the largest number of cells, counted in panel order,
that any fully checked key decoded before leaving the window. A key valid
at a narrower width is also valid at 59 or 42, so smaller alphabets are
included. The named-deck family contains repeats; counts are recipes.

Seeded decks are shuffles of numeric order. Park-Miller uses the float
range draw from the author's public code in both its floor and pre-2014
rounding forms; the LCGs use modulo draws. Loop shapes are downward,
upward, inside-out and naive; the MSVC list adds a rejection-sampling
`random_shuffle` and the double shuffle. Each result is tried as generated,
reversed, inverted and reversed-inverted. Because the Park-Miller and LCG
sweeps cover every generator state, any seed derivation that lands on a
state is included, as is any number of discarded leading draws.

## Controls and calibration

The same tiers were run on a global random relabelling of the Eyes, which
keeps every repeat and shared opening but breaks any numeric deck structure.
It returned no hits, with deepest prefixes of 74 to 85 on the structured
tiers and 37 to 48 on the seeded ones. The full-state control tiers used
the first eighth of each seed range. The Eyes' deepest prefixes sit in the
same range, so nothing here suggests a nearby key.

Calibration (tests.py, calibration.json):

* The Park-Miller check value and 200 outputs of the real `msvcrt.rand` for
  three seeds match. 1,806 shuffled decks agree between the scanner and
  the Python implementations, including Python's own `random.shuffle`.
* On the Eyes truncated to five to seven cells per panel, where many keys
  pass, the scanner's survivor list equals an independent literal
  enumeration in all five configurations (up to 77,089 survivors).
* Twelve planted keys, one per deck family and framing, with widths 27 to
  59 and all three action forms, on plaintext with the Eyes' panel lengths.
  Every plant was recovered. The key recovered from seven panels decoded
  all 232 to 234 held-out cells of the other two.

One calibration finding fixed the reading rule before the Eyes run. When
the planted alphabet is much narrower than the tested bound, shifted or
mirrored copies of the same cipher also pass, and so can a few near-copies
of the deck or action. Keys with the smallest used width always read the
planted text. That rule was not needed: the Eyes returned nothing.

audit.py replays each tier's deepest key with the literal reference,
confirms its depth and the failure at the next cell, regenerates its deck
from the description, and spot-checks 200 random decks per seeded tier.
prior_scope.py confirms that all six N1048 trigger formulas are inside
this action list, so the affine tier independently reproduces the zero of
N1048 part A and of N1163 for widths up to 59.

## Scope and limits

* Excluded: exactly the tabulated decks, steps, actions, widths and
  framings, with one trigger slot and a window that starts at slot 0.
  Affine and named decks are closed under cuts, so any window origin is
  covered for them.
* Not covered: hand-made or otherwise unlisted decks; several trigger
  characters; a trigger driven by a counter; homophones; windows that are
  not a slot prefix.
* Under `ext`, seeded decks were tested only for seeds below 2^18. A deck
  costs about a thousand times more there because nothing rejects it early.
* Full-state seeded tiers used strides, the core actions and K = 42 only.
* The two MSVC `random_shuffle` loops and the Mersenne Twister seeding are
  written from memory. The Mersenne Twister path is checked against real
  Python. The `random_shuffle` loops are not checked against Microsoft's
  headers, so those two rows exclude the loops as written here.
* All 1,036 cells were already exposed. Nothing here is a blind test.

## Reproduce

    uv run --no-project python -B experiments/letter_blind_enum/ops.py
    uv run --no-project python -B experiments/letter_blind_enum/tests.py
    pwsh -File experiments/letter_blind_enum/run_all.ps1
    uv run --no-project python -B experiments/letter_blind_enum/audit.py
    uv run --no-project python -B experiments/letter_blind_enum/summarize.py

The scanner is built in the pinned container used by earlier experiments
(image digest in harness.py). Twelve threads; 6.2 hours of scanning on the
Eyes and 3.4 hours on the control, against the seven hours the plan
expected in total. Calibration was repeated with the final scanner source
after the runs and passed unchanged. Hashes of inputs, code and outputs
are in result.json.

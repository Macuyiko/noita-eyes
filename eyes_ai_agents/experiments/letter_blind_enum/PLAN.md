# Enumerating compact letter-blind ciphers with structured starting decks

Written before any target run. All 1,036 Eyes cells were previously exposed,
so every result here is retrospective. Coordinates are zero-based,
header-inclusive and half-open.

## Model (hypothesis, not a fact about the Eyes)

A deck `P` holds the 83 eye symbols in 83 slots. A plaintext character
selects a slot `p` in `[0,K)` and the cipher emits `P[p]`. The deck then
changes by a fixed slot permutation that does not depend on which character
was read, except for one trigger slot `j`:

    P <- P o A   if p != j        (new[i] = old[A[i]])
    P <- P o B   if p == j

All nine panels start from one deck `P0`. Two framings are tested: raw 0 is
an ordinary enciphered cell (`ord`), or raw 0 is outside the cipher and the
deck starts at raw 1 (`ext`). Decoding is deterministic, so reversibility is
automatic.

Unknowns and how each is handled:

* `P0`: enumerated from structured families (below).
* `A`: enumerated (cyclic strides, and for small deck sets every listed
  operation).
* `B`: enumerated from a generated operation list `X`, in three forms
  `X`, `A o X` (advance then `X`) and `X o A`.
* `j`: not enumerated. It is read off the decode as each slot value that
  could be the first trigger.
* `K`: only an upper bound is fixed (42, or 59 for an ASCII-minus-32
  upper-case reading). The used width is read off.

This is the ledger's R3 family with the trigger slot, the trigger action,
the normal step and the deck family all widened. Earlier exact tests
(N1048, N1050, N1163, N1164) used trigger slot 0, at most seven trigger
formulas plus the affine family, and numeric, affine, 16-bit Park-Miller or
short warm-up decks.

## Deck families

1. Every affine order `a*i+b`.
2. Each listed operation and its inverse applied to numeric order, with
   every cyclic cut.
3. Seeded shuffles of numeric order with the generators found in the
   author's public code (docs/RS02_creator_code_*.md): Park-Miller 16807
   with the float range draw (floor and the pre-2014 rounding form), and the
   MSVC and ANSI 15-bit LCGs with modulo draws. Shuffle loops: downward,
   upward, inside-out, naive, and the MSVC `random_shuffle` forms, once or
   twice. Python's Mersenne Twister shuffle for small seeds. Four
   orientations of each result (as generated, reversed, inverse, reversed
   inverse). Seed ranges are the full generator state where affordable.
   Generator code written from memory and not checked against the vendor
   implementation is labelled as such in the results.

## Question and falsifier

Does any enumerated key decode every cell of every panel into `[0,K)`? A
wrong key passes one cell with probability about `K/83`, so a complete pass
over 1,027 or 1,036 cells cannot occur by chance in any feasible key count.
A hit is a candidate mechanism and would still need a readable plaintext,
which is checked separately. Zero hits excludes exactly the enumerated
scope: these decks, steps, trigger actions, widths and framings. It says
nothing about hand-shuffled decks, other generators or seeds, several
trigger characters, counters, or homophones.

Premises that limit the scope and are not tested here: one trigger slot;
a contiguous window starting at slot 0 (deck families 1 and 2 are closed
under cuts, so there any window origin is covered); common reset. No
plaintext equalities, language model or crib is used.

## Search method

Exact, with early rejection. The nine bodies are merged into a prefix tree.
For a deck and step the tree is decoded with no trigger until a cell leaves
the window; each new slot value on the way is a candidate first trigger.
For a candidate, the trigger actions are held as a bit vector and filtered
by precomputed tables, one tree cell at a time. Actions that would trigger
again inside the filtered region are removed and checked directly.
Survivors are decoded literally over the whole corpus. The filter only
discards keys that fail a cell, so it cannot lose a valid key.

## Calibration and controls

* Planted keys from each deck family and each trigger form, on plaintext
  with the Eyes' panel lengths and shared openings. The run must return the
  planted key and its exact plaintext slots, and nothing else.
* Frozen-key check: recover the key from seven panels, then decode W4 and
  E5.
* Engine cross-check: on the Eyes truncated to short prefixes, where many
  keys pass, the fast engine's full survivor list must equal that of an
  independent literal Python enumeration.
* Deck generators are compared with independent Python implementations,
  and with the real `msvcrt` and Python `random` where available.
* Negative control: a global random relabelling of the Eyes symbols run
  through the same tiers.

## Budget and stop rule

At most 12 worker threads (another agent shares the machine) and about six
hours of wall time in total. Tiers run in the order: structured decks with
the full operation list; seeded decks under `ord`; seeded decks under
`ext`. If a tier does not fit, its seed range or operation list is reduced
before it starts and the reduction is reported; nothing is changed after a
tier's results are seen. The acceptance rule (a complete decode) is fixed.

## Budget revision after calibration, before any Eyes run

Throughput was measured on the relabelled control (`probe.py`). Under `ord`
the nine first symbols must all sit in the window, which rejects most decks
at once; under `ext` nothing comparable exists and a deck costs about 900
microseconds of core time with the core list (1,493 actions) and about 30
milliseconds with the full list. The full-state seeded tiers under `ext`
and the full-list seeded tiers are therefore not run. Final tier list:

* `A` tiers: affine decks with every listed step and action, and every
  named deck with every cut and every cyclic stride, both framings, K=59
  (a key valid at a smaller width is also valid at 59).
* Seeded decks, seeds below 2^20, core actions, K=59, `ord`; seeds below
  2^18, core actions, K=42, `ext`; all four generators and all shuffle
  variants.
* Seeded decks over the full generator state (Park-Miller 2^31, MSVC and
  ANSI 2^32, Mersenne Twister 2^28), core actions, K=42, `ord` only.

Expected wall time about seven hours including controls. The control runs
every `A` and small-seed tier in full and the full-state tiers on the first
eighth of each seed range.

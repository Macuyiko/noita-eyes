# Direct target attack on omit-previous-output right-update deck ciphers (`OMIT_PREV` R3)

Written before code execution or Eyes evaluation. All 1,036 Eyes symbols in
`data/corpus.json` were previously exposed; all target checks are retrospective.
Coordinates are zero-based, header-inclusive, half-open intervals.

## Motivation

In N1211's 9-mechanism post-R3 discriminator screen, **only** the
omit-previous-output right-update family (`M3`/`M4`/`M5`) passed the
predeclared 6-feature gate (flat IC `0.01148`, `lag 1 == 0`, low short lags
`[0, 7, 6, 8]`, `16/16` exact `E1/W1[37:50)` re-syncs, `11..12/16` full-valid
`H5`/`W1S`/`H1`/`H3`, and `N1132` `E4/E5` partner breakage `0.0`). Because
`pos(prev_c)` is left-equivariant, omitting the previous output guarantees
`lag 1 == 0` for **any `K <= 82`** and **any stride `s = 0..82`** (including
`s = 1` and wide mixed-case ASCII `K = 63`). Neither N1170 nor N1208–N1210
tested omit-previous-output decoding.

## Model (hypothesis, not a fact about the Eyes)

Deck `P` holds 83 symbols. On the first enciphered cell of a panel, `prev = -1`
and `q = 83`. On every subsequent cell, `q = P_t^{-1}[c_{t-1}]` is the current
slot of the immediately preceding emitted symbol. Plaintext `p in [0, K)`
selects slot:

    slot = p      if p < q
    slot = p + 1  if p >= q

Emits `c_t = P_t[slot]`, then updates:

    P_{t+1} = P_t o A   if p != j
    P_{t+1} = P_t o B   if p == j

Decoding is deterministic and 100% bijective (`p = slot if slot < q else slot - 1`).

## Two complementary exact attacks

### Part 1 — Structured & seeded decks (ZERO alignment assumptions, up to `K = 64`)

Adapts N1170's exact bit-vector tree scanner (`lbscan_omit.cpp`), leaving the
trigger slot `j in [0, K)` completely free and checking every candidate
literally over all 1,036 (`ord`) or 1,027 (`ext`) cells:

- **Calibration gate:** exact match against brute-force literal Python
  enumeration on truncated Eyes prefixes (both `ord` and `ext`, `K = 37` and
  `K = 64`), plus 8 full-size planted `OMIT_PREV` keys (affine, named, PM,
  MSVC; `K = 27, 37, 63`; `s = 1` and `s = 37`; both framings), confirming
  100% recovery and 7-panel → 2-panel held-out prediction.
- **Target tiers (both `ord` and `ext`, `K = 64` covers every `K <= 64`,
  plus `K = 42` for larger seeded sweeps; matched global-relabeling controls):**
  - `affine`: all 6,806 affine decks × all 83 strides (`s = 0..82`) × all
    30,298 N1170 operations × 3 forms (`X`, `A o X`, `X o A`), `K = 64`, `ord` & `ext`.
  - `named`: all 1,493 core operations + inverses × all 83 cuts × all 83
    strides × 1,493 core actions × 3 forms, `K = 64`, `ord` & `ext`.
  - `seeded`: Park-Miller, MSVC, ANSI, and Python MT shuffles (seeds `< 2^18`
    for `ord` `K=64` and `ord` `K=42`; seeds `< 2^15` for `ext` `K=42`) × all
    83 strides × 1,493 core actions × 3 forms.

### Part 2 — Arbitrary hand-shuffled decks (`P0 in S_83`) on Cluster 1 (`W1`/`E2`)

Adapts N1208's exact Cluster-1 (`H5 + W1S`) solver (`c1omit.cpp`) using sound
`OMIT_PREV` slot bounds (`sl in [0, K]` for `p < K`, `sl in {j, j+1}` for
`p == j`) plus exact literal `OMIT_PREV` verification on `W1[1:96)` and
`E2[1:62)` (checking `q = pos(prev_c)` at every single cell!):

- **Calibration gate:** 4 full-size arbitrary-deck `OMIT_PREV` Cluster-1
  plants (including `s = 1 K = 37`, `s = 37 K = 37`, `s = 3 K = 27`,
  `s = 31 K = 27`), confirming 4/4 exact fork recovery + literal replay, and
  20 wrong rules checking false-positive rate and speed.
- **Target sweep:** flagship triggers (`REV_TAIL`, `FARO82`, `MONGEAN`,
  `INV83`, `faro 41 top`, `milk a`, `rev 0 K`, `piles 3`) × ALL 82 nonzero
  strides `s = 1..82` (especially small strides `s = 1..26`!) at `K = 27`
  and `K = 37` (`j = 0`, arbitrary `P0 in S_83`), plus a relabeling control.

## Budget and stop rules

12 CPU threads; ~15–30 minutes total wall time. Capped rules in Part 2 are
reported as `UNKNOWN`, never excluded. Any `SAT` survivor is replayed literally
across all 9 panels with an independent Python codec.

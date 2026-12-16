# Direct target screen of omit-previous-output right-update deck ciphers (`OMIT_PREV` R3)

**Zero surviving Eyes keys in both parts:**
- **Part 1 (structured & seeded decks, up to `K = 64`, all 83 strides, trigger
  slot `j` free, zero alignment assumptions):** ~5.5 × 10^13 deck-step-action
  combinations tested across 12 tiers (`ord` and `ext`); **0 hits** on the Eyes
  and **0 hits** on the matched global-relabeling control, with similar deepest
  prefixes.
- **Part 2 (arbitrary hand-shuffled decks `P0 in S_83` on Cluster 1 `H5 + W1S`,
  all 82 nonzero strides including `s = 1..26`, 8 flagship triggers, `K = 27`
  and `K = 37`):** **1,308 / 1,310 `NO`, 0 `SAT`, 2 `CAP` (`UNKNOWN`)**.

## Model (`OMIT_PREV` R3, motivated by N1211)

On the first enciphered cell of a panel, `q = 83`; on each subsequent cell,
`q = P_t^{-1}[c_{t-1}]` is the current slot of the preceding emitted symbol.
Plaintext `p in [0, K)` selects `slot = p if p < q else p + 1`, emits
`c_t = P_t[slot]`, then updates `P_{t+1} = P_t o (B if p == j else R_s)`.
This is 100% bijective, left-equivariant, and guarantees `lag 1 == 0` for any
`K <= 82` and any stride `s = 0..82`.

## Part 1 results: structured & seeded decks (no alignment premises)

| Tier | Decks | Actions | `K` | Framing | Deck-step-action triples | Eyes hits / best | Control hits / best |
|---|---|---:|---:|---|---:|---:|---:|
| `affine_K64` | all 6,806 affine | 30,298 × 3 | 64 | ord / ext | 5.13e10 each | 0 / 77, 0 / 90 | 0 / 95, 0 / 94 |
| `named_core_K64` | 1,493 ops+invs × 83 cuts | 1,493 × 3 | 64 | ord / ext | 9.22e10 each | 0 / 88, 0 / 130 | 0 / 84, 0 / 97 |
| `pm_2p18_K64` | Park-Miller `< 2^18` (4 shuf × 4 orient) | 1,493 × 3 | 64 | ord | 1.56e12 | 0 / 132 | 0 / 132 |
| `msvc_2p18_K64` | MSVC LCG `< 2^18` (4 shuf × 4 orient) | 1,493 × 3 | 64 | ord | 1.56e12 | 0 / 125 | 0 / 126 |
| `ansi_2p18_K64` | ANSI LCG `< 2^18` (2 shuf × 4 orient) | 1,493 × 3 | 64 | ord | 7.80e11 | 0 / 125 | 0 / 157 |
| `mt_2p18_K64` | Python MT `< 2^18` (2 shuf × 4 orient) | 1,493 × 3 | 64 | ord | 7.80e11 | 0 / 97 | 0 / 94 |
| `pm_2p22_K42` | Park-Miller `< 2^22` | 1,493 × 3 | 42 | ord | 2.49e13 | 0 / 34 | 0 / 39 |
| `msvc_2p22_K42` | MSVC LCG `< 2^22` | 1,493 × 3 | 42 | ord | 2.49e13 | 0 / 39 | 0 / 39 |
| `pm_2p14_K42` | Park-Miller `< 2^14` | 1,493 × 3 | 42 | ext | 4.87e10 | 0 / 36 | 0 / 38 |
| `msvc_2p14_K42` | MSVC LCG `< 2^14` | 1,493 × 3 | 42 | ext | 4.87e10 | 0 / 36 | 0 / 35 |

Calibration (`part1.py`):
- **Truncated-Eyes brute-force equivalence:** 4/4 exact matches (`ext=0 K=37`:
  9; `ext=1 K=37`: 154; `ext=0 K=64`: 36,003; `ext=1 K=64`: 15,226).
- **8 full-size planted `OMIT_PREV` keys** (including `s = 1` and `K = 63`
  mixed-case ASCII): 8/8 recovered on 7 panels with 100% held-out prediction
  on W4/E5 (232–234 cells).

## Part 2 results: arbitrary `S_83` decks on Cluster 1 (`H5 + W1S`, all 82 strides)

8 flagship triggers (`REV_TAIL`, `FARO82`, `MONGEAN`, `INV83`, `faro 41 top`,
`milk a`, `rev 0 K`, `piles 3`) × all 82 nonzero strides `s = 1..82`, `j = 0`,
common raw-1 body reset, arbitrary `P0 in S_83`, 12 threads, `nodeCap = 100M`,
`secCap = 30.0 s` per rule (297.4 s total):

| Width `K` | Rules | `NO` | `SAT` | `CAP` (`UNKNOWN`) | Capped rules |
|---:|---:|---:|---:|---:|---|
| 27 | 655 | 655 | 0 | 0 | — |
| 37 | 655 | 653 | 0 | 2 | `REV_TAIL\|s1\|K37`, `piles3_post\|s1\|K37` |
| **Total** | **1,310** | **1,308** | **0** | **2** | — |

Calibration & controls (`part2.py`):
- **4 arbitrary-deck `OMIT_PREV` Cluster-1 plants** (`MONGEAN s=1 K=37`,
  `FARO82 s=37 K=37`, `INV83 s=3 K=27`, `REV_TAIL s=31 K=27`): **4/4**
  recovered the **exact generating fork pair** and replayed literally.
- **20 wrong rules:** 19 `NO`, 0 `SAT`, 1 `CAP`.
- **Global relabeling invariance:** **100 / 100** exact status match AND
  **100 / 100** exact node-count match.

## Audit and scope

`audit.py` (`audit.json`) verifies all SHA-256 hashes, independently replays
all 24 Part 1 `BEST` keys via a separate position-array `OMIT_PREV` decoder
(confirming exact depth and failure at the next cell), replays all 4 Part 2
plants, and checks the compressed Part 2 output receipt.

**Not excluded:** arbitrary hand-shuffled `S_83` decks at wide alphabets
`K = 42..82` (Part 2 only covered `K = 27, 37`; Part 1 covered `K <= 64` only
for structured/seeded decks), the 2 capped `s = 1, K = 37` rules (`UNKNOWN`),
unlisted trigger maps `B`, or homophonic `K = 83` models. All 1,036 Eyes
symbols were already exposed; coordinates are zero-based, header-inclusive,
half-open.

Reproduce: `uv run --no-project python -B` with `part1.py`, `part2.py`, and
`audit.py` in `experiments/omit_prev_r3/`.

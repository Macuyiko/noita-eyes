# 58,116 compact R3 rules excluded with arbitrary starting decks on Cluster 1

**Zero of 58,116 compact single-trigger R3 rules survive Cluster 1 (`W1`/`E2`),
even with an arbitrary hand-shuffled 83-card starting deck (`P0 in S_83`),
with zero timeouts (`CAP = 0`).** No language model, alphabet ordering, or
single-insertion premise is used. This is a conditional exclusion under the
stated Cluster-1 equal-head premises, not a blanket exclusion of all deck
ciphers or of non-equal-head interpretations of `H5`/`W1S`.

## Model and Cluster-1 premises

Single-trigger zero-homophony R3 deck cipher with arbitrary `P0 in S_83` and
common body reset at raw 1 (`raw[0]` external):

    c_t = P_t[h_t],  h_t in [0, K)
    P_{t+1} = P_t o A   if h_t in [1, K)   (A[i] = (i + s) % 83)
    P_{t+1} = P_t o B   if h_t == 0

Because `W1[1:25) == E2[1:25)` literally, common reset gives one shared deck
`Q = P_25` before raw 25. Every private gap is left completely free as binary
flags (`W1[25:29)` = 4 bits, `E2[25:34)` = 9 bits, `W1[57:63)` = 6 bits).
The tested alignment premise (`P2`) is identical head words on:

- **`H5`:** `W1[29:57) ~ E2[34:62)` (28 cells, 21 edges, `R=7`), and
- **`W1S`:** `W1[33:66) ~ W1[63:96)` (33 cells, 27 edges, `R=6`, period 30,
  including the 3-cell overlap `W1[63:66)`).

For any fixed `(s, B)`, every valid decode at width `K1` is also valid at
`K2 > K1`, so a negative at `K = 37` excludes all widths `<= 37` for that
`(s, B)`.

## Results on the Eyes (`data/corpus.json`, all 1,036 symbols loaded)

| Tier | Rule catalog (`P0 in S_83` completely free) | Width `K` | Rules | `NO` | `SAT` | `CAP` | Wall time (12 threads) | Median / max rule time |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Tier 1A | All 184 N1067 maximal-window settings (`REV_TAIL`, `FARO82`, `MONGEAN`, `INV83`, incl. all 173 N1067 caps) | max `<= 41` | 184 | 184 | 0 | 0 | 17.9 s (1A+1B) | 0.39 s / 2.84 s |
| Tier 1B | All 4 N1048 triggers × all 82 nonzero strides (minus Tier 1A `K >= 27`) | 27 | 237 | 237 | 0 | 0 | (included above) | (included above) |
| Tier 2A | All 1,493 N1170 core ops × 3 forms (`X`, `A o X`, `X o A`), `s in 37..46`, universal no-double | 37 | 24,226 | 24,226 | 0 | 0 | 22.6 min | 0.066 s / 3.96 s |
| Tier 2B | All 609 dense core ops (faro, faro82, Mongean, milk, Josephus, piles, pow, exp) × 3 forms, `s in 27..56`, universal no-double (minus 2A) | 27 | 25,761 | 25,761 | 0 | 0 | 18.6 min | 0.527 s / 1.42 s |
| Tier 2C | All 609 dense core ops × 3 forms, `s in 37..46`, incidental no-double allowed (`0 in B[:37]` permitted, minus 2A) | 37 | 7,708 | 7,708 | 0 | 0 | 12.2 min | 1.325 s / 3.13 s |
| **Total** | **All deduplicated compact rules across Tier 1 + Tier 2** | **<= 41** | **58,116** | **58,116** | **0** | **0** | **53.8 min** | — |

In a 40-rule diagnostic (`cross_check.py`, 10 per tier) removing both the
24-cell opening constraint (`useOpen = 0`) and the post-alignment tails
(`useTail = 0`), **40 / 40** rules were still `NO` (`max 2.21 s`). The
obstruction sits directly inside the coupled `W1[25:96)` + `E2[25:62)`
Cluster-1 fork itself.

## Calibration, oracle, and controls

- **Tiny exhaustive oracle (`tiny_oracle.py`):** 24/24 miniature instances
  (17 SAT, 7 NO) agreed 100% between `c1scan.cpp` and literal brute-force
  enumeration of all binary flag combinations and deck packings.
- **Four full-size arbitrary-deck Cluster-1 plants (`calibrate.py`):**
  `MONGEAN s=37 K=37`, `FARO82 s=37 K=37`, `INV83 s=31 K=27`, and
  `REV_TAIL s=29 K=27`. All 4/4 recovered the **exact generating fork pair**
  out of 8,192 and replayed physically in 0.006–0.65 s.
- **Wrong-rule discrimination (`calibrate.py`):** 40 wrong compact rules
  tested on two plants (80 tests total). Under `P1` (`H5` alone), 64/80
  produced false positives; under `P2` (`H5 + W1S`), **0 / 80** produced a
  false positive, motivating the choice of `P2` before touching the Eyes.
- **Global relabeling invariance:** Tier 1 ran all 421 rules on a globally
  renamed Eyes copy with identical outcome (`NO=421, SAT=0, CAP=0`). Tier 2
  ran a stratified 510-rule sample (`170` per sub-tier) on a globally
  renamed copy: **510 / 510 exact status match AND 510 / 510 exact node-count
  match**.
- **Independent audit (`audit.py`, `audit.json`):** verifies all SHA-256
  receipts, compressed output files (`tier2_2A/2B/2C_out.txt.gz`), exact
  line/status counts, and replays all 4 planted fixtures with a separate
  position-array codec.

## Scope and boundaries

- **Excluded (conditional on `P2`):** every tabulated `(K, s, B)` rule
  (and all smaller widths `<= K` for each `(s, B)`) with **any** starting
  deck `P0 in S_83`, common body reset, head-0 trigger, and equal head words
  on `H5` and `W1S`. These are native exhaustive solver results (verified
  against the miniature oracle, four full plants, and relabeling controls),
  not DRAT/LRAT proof logs.
- **Not excluded:**
  - `H5` or `W1S` having one or more differing head reads (or non-equal
    plaintext);
  - multi-trigger / word-length-triggered rules (`R1`/`R2` from N1047) or
    homophonic inner layers (`K = 83`);
  - trigger permutations `B` outside the N1170 core catalog (or non-cyclic
    normal steps `A`);
  - non-R3 cipher families (e.g., per-letter sparse swaps + global rotation).
- All 1,036 Eyes symbols were already exposed; every target check is
  retrospective. Coordinates are zero-based, header-inclusive, half-open.

## Reproduce

    uv run --no-project python -B experiments/cluster1_r3_screen/tiny_oracle.py
    uv run --no-project python -B experiments/cluster1_r3_screen/calibrate.py
    uv run --no-project python -B experiments/cluster1_r3_screen/run_tier1.py
    uv run --no-project python -B experiments/cluster1_r3_screen/run_tier2.py
    uv run --no-project python -B experiments/cluster1_r3_screen/cross_check.py
    uv run --no-project python -B experiments/cluster1_r3_screen/audit.py

All native runs execute in the pinned Docker image recorded in `calibrate.py`.
Hashes of inputs, code, and outputs are pinned in `audit.json`.

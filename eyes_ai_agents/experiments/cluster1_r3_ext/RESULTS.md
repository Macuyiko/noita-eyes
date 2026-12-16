# 21,646 extended R3 rules excluded with arbitrary decks on Cluster 1

**Zero of 21,646 extended R3 rules survive Cluster 1 (`W1`/`E2`), even with
an arbitrary hand-shuffled 83-card deck (`S_83`), with zero timeouts
(`CAP = 0`).** This closes the three main generalizations left open by
N1208: non-zero trigger slots (`j != 0`), non-cyclic normal steps (`A`),
alternating 2-phase triggers (`B_0`, `B_1`), and 24 concrete counter /
word-length-dependent trigger families (`B(wlen)`). Combined with N1208,
79,762 distinct compact R3 rules have now been screened with arbitrary
`S_83` decks and zero survivors.

## Models and Cluster-1 premises

All tracks use deterministic decoding (`c_t = P_t[h_t]`, `h_t in [0, K)`),
an arbitrary deck in `S_83`, and the N1208 Cluster-1 equal-head premises
(`H5`: `W1[29:57) ~ E2[34:62)`, 21 edges; `W1S`: `W1[33:66) ~ W1[63:96)`,
27 edges, including the 3-cell overlap), leaving all private gaps free
(`W1[25:29)` = 4, `E2[25:34)` = 9, `W1[57:63)` = 6). No language model,
alphabet ordering, or single-insertion premise is used.

- **Track A (`j != 0`, `useOpen = 1`):** common raw-1 body reset (`raw[0]`
  external), `P_{t+1} = P_t o (B if h_t == j else R_s)`.
- **Track B (non-cyclic `A`, `useOpen = 1`):** common raw-1 body reset,
  `P_{t+1} = P_t o (B if h_t == j else A)` with non-cyclic `A`.
- **Track C2 (alternating 2-phase, `useOpen = 0`):** arbitrary raw-25 fork
  deck `Q in S_83` (no raw-1 opening constraint), trigger parity flips mod 2
  on every trigger, over both initial parities `p_25 in {0, 1}`.
- **Track C1 (counter / word-length `B(wlen)`, `useOpen = 0`):** arbitrary
  raw-25 fork deck `Q in S_83`, `wlen` increments on non-triggers (clamped
  at 24) and resets to 0 after applying `B(wlen)` on a trigger, over all
  25 initial fork counters `c_25 in 0..24`. For `H5` and `W1S` to remain
  single relative maps across any trigger prior to their final cell, both
  sides must apply equal `B(st_A) == B(st_B)` at that trigger.

## Results on the Eyes (`data/corpus.json`, all 1,036 symbols loaded)

| Track | Scope (`S_83` deck completely free) | Width `K` | Rules | `NO` | `SAT` | `CAP` | Wall time (12 threads) | Median / max rule time |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Track A | `j = K - 1` (space-last: 609 dense ops × 3 forms at `K=37`, 12 canon at `K=27`) + all `j in 1..K-1` for 8 flagship triggers | 27, 37 | 14,581 | 14,581 | 0 | 0 | 28.1 min | 1.52 s / 4.17 s |
| Track B | Non-cyclic normal step `A` (reflections, multiplicative affine, shifted dense shuffles) × compact triggers (`j in {0, K-1}`) | 27, 37 | 3,725 | 3,725 | 0 | 0 | 2.9 min | 0.44 s / 4.05 s |
| Track C2 | Alternating 2-phase `(B_0, B_1)`: `(B, B^-1)` for 60 dense ops + all ordered pairs of 10 canon triggers (fork-only) | 27, 37 | 2,140 | 2,140 | 0 | 0 | 2.1 min | 0.51 s / 3.55 s |
| Track C1 | 24 authorable counter / word-length trigger families `B(wlen)` (`rev_prefix`, `rev_tail`, `swap`, `move`, `piles`, `pow_G`, `aff`, `josephus`, `cut_rev`, etc.), `j in {0, K-1}` (fork-only) | 27, 37 | 1,200 | 1,200 | 0 | 0 | 6.1 min | 0.88 s / 19.96 s |
| **Total** | **All extended arbitrary-deck R3 tracks** | **27, 37** | **21,646** | **21,646** | **0** | **0** | **39.2 min** | — |

## Calibration, oracle, and controls

- **Miniature oracle (`calibrate.py`):** 16 instances across all four modes
  (10 SAT, 6 NO); all 8 true positives recovered, all 10 SAT outputs
  replayed literally.
- **Eight full-size arbitrary-deck Cluster-1 plants (`calibrate.py`):** 2
  per mode (`A_space_last_K37`, `A_mid_slot_K27`, `B_affine_A_K27`,
  `B_faro_A_K37`, `C1_rev_wlen_K37`, `C1_swap_wlen_K27`, `C2_alt_inv_K37`,
  `C2_alt_pair_K27`). All **8/8** recovered the **exact generating fork
  pair** and exact initial counter/parity state (`st0`), with literal
  physical replay.
- **Wrong-rule discrimination (`calibrate.py`):** 20 wrong rules per track
  (80 tests total) gave **0/80 false positives** (77 `NO`, 3 `CAP` on Track
  C1 at the 30 s calibration cap).
- **Global relabeling invariance (`run_ext.py`):** 320 stratified rules
  (80 per track) run on a globally renamed Eyes copy matched **320 / 320**
  on status AND **320 / 320** on exact node count.
- **Independent audit (`audit.py`, `audit.json`):** verifies all SHA-256
  receipts, compressed per-rule output files (`track_A/B/C2/C1_out.txt.gz`),
  exact tallies, and replays all 8 full-size plants using a separate
  card-position codec.

## Scope and boundaries

- **Excluded (conditional on `H5 + W1S` equal head words and synchronized
  state across triggers inside `H5`/`W1S`):** every tabulated rule across
  Tracks A, B, C1, C2 (and every smaller width `<= K` for Track A/B fixed
  rules) with any starting/fork deck in `S_83`. Native exhaustive solver
  results (not DRAT/LRAT proof certificates).
- **Not excluded:**
  - Homophonic / wider-alphabet (`K > 37` or `K = 83`) right-update models
    (such as `R1_WLEN_HOMO83` from N1047, where no `K <= 37` read window
    exists);
  - Multi-trigger rules with 2+ distinct trigger *characters* (not just 2
    alternating phases of one trigger character);
  - Unlisted / hand-made trigger permutations `B` or unlisted `B(wlen)`
    formulas;
  - Non-R3 mechanisms (per-letter updates, sparse swaps + rotation, etc.)
    or non-equal-head interpretations of `H5`/`W1S`.
- All 1,036 Eyes symbols were already exposed; every target check is
  retrospective. Coordinates are zero-based, header-inclusive, half-open.

## Reproduce

    uv run --no-project python -B experiments/cluster1_r3_ext/calibrate.py
    uv run --no-project python -B experiments/cluster1_r3_ext/run_ext.py
    uv run --no-project python -B experiments/cluster1_r3_ext/audit.py

All native runs execute in the pinned Docker image recorded in `calibrate.py`.
Hashes of inputs, code, and outputs are pinned in `audit.json`.

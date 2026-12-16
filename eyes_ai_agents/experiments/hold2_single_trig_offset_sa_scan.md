# N2268. Single-trigger moving swaps (`if p == p*: swap(p*, p*+D); rot(S)`): exact $S = 0$ exclusion and complete 164-orbit blind SA recovery scan

Common reset at raw 1, all nine exposed panels in `data/corpus.json`, raw
zero-based header-inclusive `[1, end)` (1,027 body cells), **60 repeat-supported
weak ties only** (`hold2_offset.ties`). No language, alphabet-layout, or extra
alignment assumptions.

## Model & exact symmetry reduction

Only one arbitrary active input head `p*` (e.g., space or any single
exceptional character) triggers `swap(p*, (p* + D) % 82)` before `rot(S)`; all
other `K - 1` inputs perform pure spare-exchange + `rot(S)`:

```python
c = deck[p]
deck[p], deck[82] = deck[82], deck[p]
if p == p_star:
    q = (p + D) % 82
    deck[p], deck[q] = deck[q], deck[p]
deck[:82] = deck[S:82] + deck[:S]
```

Shifting all slot indices by `-p*` normalizes `p* = 0` losslessly. Across all
`81 * 82 = 6,642` non-trivial `(D, S)` pairs (`D != 0`):

1. **`S = 0` (81 pairs, all `D in 1..81`, all `K <= 82`) — EXACT DEDUCTIVE EXCLUSION:**
   Only slots `{0, D}` ever move; every other slot is static. Enumerating all
   `82 * 81 = 6,642` ordered pairs of initial occupants of `(0, D)` covers all
   `D != 0` and all `K <= 82` exactly.
   - Planted `S = 0` control (`K = 41, D = 13`): `2 / 1,640` pairs survive (`PASS`).
   - Real corpus: **`0 / 6,642` pairs survive** -> formal exclusion of `S = 0`
     for all `D in 1..81` and all `K <= 82`.
2. **`S != 0` (6,561 pairs) — 164 canonical orbits:**
   Odd unit scaling $u \in \mathbb{Z}_{82}^*$ fixes `0` and reduces all 6,561
   pairs losslessly to 164 canonical orbits: `S = 1, D = 1..81` (81 odd orbits),
   `S = 2, D = 1..81` (81 even orbits), and `S = 41, D in {1, 2}` (2 orbits;
   `D = 41` already excluded at all `K <= 82` by `N2261`/`N2266`).

## Calibrated SA recovery controls & 164-orbit scan

Exact `O(1)`-rotation Numba 9-panel decryptor minimizing smooth energy
`E(d1) = 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)` with `1/24`
global cyclic-shift proposals (aligning `p* -> 0` across parity cosets), `1/6`
targeted `±D` swaps, and random transpositions (`24 x 500k = 12M` full 9-panel
evaluations per orbit; `2.256B` evaluations total including deep follow-up,
`689.8s`).

| Instance (`24 x 500k` identical budget) | `best_E` | `bt` (`min_bt`) | `K` | `sq` | Verdict |
|---|---:|---:|---:|---:|---|
| `K30_SPACE_D3_S1` (rank-0 trigger) | **`-2272.70`** | **`0`** (`0`) | **`30`** | `105,350` | Exact `bt=0` recovery |
| `K41_SPACE_D13_S1` (rank-0 trigger) | **`-2077.47`** | **`0`** (`0`) | **`41`** | `97,226` | Exact `bt=0` recovery |
| `K41_RANK5_D17_S2` (even `S=2`, rank-5) | **`-1857.59`** | **`0`** (`0`) | **`45`** | `87,504` | Exact `bt=0` recovery |
| `K41_RARE15_D7_S1` (rare rank-15) | **`-1886.20`** | **`0`** (`0`) | **`41`** | `88,532` | Exact `bt=0` recovery |
| `K58_SPACE_D5_S1` (rank-0 trigger) | **`-1721.10`** | **`0`** (`0`) | **`57`** | `82,118` | Exact `bt=0` recovery |
| `K60_SPACE_D23_S2` (even `S=2`, rank-0) | **`-1521.50`** | **`0`** (`0`) | **`59`** | `73,182` | Exact `bt=0` recovery |
| `NULL_WRONG_D` (same `S=1`, wrong `D`) | `-1036.14` | `20` (`20`) | `72` | `56,552` | Mismatched null |
| `NULL_WRONG_DS` (wrong `D, S`) | `-735.61` | `26` (`16`) | `78` | `44,664` | Mismatched null |
| **Target best of all 164/164 orbits** | **`-605.48`** | `35` (`min 10`) | `82` (`min 78`) | `max 43,170` | **0/164 hits** (median `-489.16`) |

**Deep follow-up (`48 x 2M` steps = `96M` evals/orbit) on top 3 orbits:**
- `(D=43, S=1)`: `best_E = -606.91`, `bt = 38` (`min 29`), `K = 82`, `sq = 41,814` (`28.14s`).
- `(D=18, S=1)`: `best_E = -609.37`, `bt = 35` (`min 26`), `K = 82`, `sq = 41,244` (`28.06s`).
- `(D=49, S=1)`: `best_E = -599.86`, `bt = 26` (`min 26`), `K = 81`, `sq = 38,698` (`28.32s`).

Every target orbit remained **>910 energy units worse** than the weakest `K = 60`
planted control (`-1,521.50`, `bt = 0`) and worse than even the mismatched-stride
null (`-735.61`).

## Scope limits

- `S = 0` (`D in 1..81`, all `K <= 82`) is a **formal deductive exclusion**.
- The 164-orbit nonzero-stride SA scan is a **calibrated heuristic recovery
  scan, NOT a formal deductive exclusion**. Sensitivity is established for
  Zipfian/natural-language IC (`K = 30..60`, frequent/moderate/rare triggers);
  flat/uniform or homophonic plaintexts (`sq <= 45,000`), multi-trigger
  (`|T_sub| >= 2`) non-opposite swaps, non-swap single-trigger operations, and
  formal deductive `K_min` proofs for `D != 41` remain open.

## Reproduction

```text
uv run --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_single_trig_offset_sa_scan.py
```

All input, script, and planted-key hashes plus all 164 orbit records are saved
in `experiments/hold2_single_trig_offset_sa_scan.json`.

# N2272. Complete 83-orbit blind SA recovery scan for 83-card moving-swap + rotation ciphers (NO hidden card) under the 60 weak ties

Common reset at raw 1, all nine exposed panels in `data/corpus.json`, raw
zero-based header-inclusive `[1, end)` (1,027 body cells), **60 repeat-supported
weak ties only** (`hold2_offset.ties`). No hidden card, no language,
head-layout, or extra alignment assumptions.

## Model & exact prime-83 symmetry reduction

Single 83-card active deck `deck[0..82]` with no hidden card:
```python
c = deck[p]                              # arbitrary active subset H subset 0..82 (size K <= 83)
q = (p + D) % 83
deck[p], deck[q] = deck[q], deck[p]
deck[:] = deck[S:83] + deck[:S]
```
This covers all guarded bank configurations (e.g., `H = 0..K-1`, `K <= 41`,
`(D - S) % 83 in [K, 83 - K]`, which structurally guarantee zero adjacent
doubles without any hidden card — notably `K = 41, D = 55, S = 14` produces
lag-1..6 `[0, 3, 8, 54, 12, 6]` qualitatively matching the real corpus's
`[0, 5, 9, 26, 11, 12]`), classic Naugam83 (`D = 33, S = 8`), and arbitrary
non-contiguous layouts up to `K = 60+`.

Because 83 is prime, every nonzero stride `S in 1..82` has an inverse
`u = S^{-1} mod 83` in $\mathbb{Z}_{83}^*$, collapsing all `82 * 83 = 6,806`
non-trivial `(D, S)` pairs losslessly into **83 canonical orbits**:
- `S != 0, D != 0` (`6,724` pairs): `82` canonical orbits `(D in 1..82, S = 1)`.
- `S == 0, D != 0` (`82` pairs): `1` canonical orbit `(D = 1, S = 0)`.
- *(Side check: `D = 0, S != 0` pure 83-card rotation has `4` exact mod-83 cycle conflicts on the 60 weak ties; raw-83 pairwise `dt`-conflict check for general fixed $S_{83}$ shuffles has `0` pairwise conflicts.)*

## Calibrated SA controls & 83-orbit scan

Exact `O(1)`-rotation Numba raw-83 9-panel decryptor directly on all `1,027`
body cells `raw[1, end)` minimizing `E(d0) = 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)`
(`24 x 1M` steps/orbit = `1.992B` evals across 83 orbits + `48 x 3M` deep
follow-up on top 4 = `2.568B` evals total, `851.0s`).

| Instance (`24 x 1M` identical budget) | `D_eval, S_eval` | `best_E` | `bt` (`min_bt`) | `K` | `sq` | Verdict |
|---|---|---:|---:|---:|---:|---|
| `D83_K26_D55_S14` (guarded bank) | `81, 1` | **`-2413.14`** | **`0`** (`0`) | **`26`** | `111,461` | Exact `bt=0` recovery |
| `D83_K37_D55_S14` (guarded bank) | `81, 1` | **`-2069.90`** | **`0`** (`0`) | **`37`** | `96,609` | Exact `bt=0` recovery |
| `D83_K41_D55_S14` (guarded lag-4 peak) | `81, 1` | **`-2124.79`** | **`0`** (`0`) | **`41`** | `99,377` | Exact `bt=0` recovery |
| `D83_K41_D42_S1` (guarded `D-S=41`) | `42, 1` | **`-1859.75`** | `14` (`10`) | `71` | `92,557` | Strong basin (`>1,500` above null) |
| `D83_K41_D33_S8` (classic Naugam83) | `56, 1` | **`-2053.95`** | **`0`** (`0`) | **`41`** | `96,157` | Exact `bt=0` recovery |
| `D83_K60_D17_S1` (`K=60` arbitrary) | `17, 1` | **`-1640.98`** | **`0`** (`0`) | **`60`** | `78,681` | Exact `bt=0` recovery |
| `NULL_WRONG_D15` (wrong `D`) | `15, 1` | `-359.87` | `49` (`32`) | `83` | `33,153` | Mismatched null |
| `NULL_WRONG_S0` (wrong `S=0`) | `1, 0` | `-113.17` | `27` (`27`) | `81` | `16,803` | Mismatched null |
| **Target best of all 83/83 orbits** | `27, 1` | **`-724.21`** | `28` (`min 0` at `D=8`) | `83` (`min 80`) | `max 47,135` | **0/83 Zipfian hits** (median `-622.33`) |

**Deep follow-up (`48 x 3M` steps = `144M` evals/orbit) on top 4 orbits (`(27,1), (38,1), (50,1), (8,1)`):**
- `(D=27, S=1)`: `best_E = -733.27`, `bt = 23` (`min 10`), `K = 83`, `sq = 44,217` (`41.82s`).
- `(D=38, S=1)`: `best_E = -714.89`, `bt = 40` (`min 11`), `K = 83`, `sq = 47,245` (`42.63s`).
- `(D=50, S=1)`: `best_E = -704.04`, `bt = 30` (`min 8`), `K = 83`, `sq = 44,479` (`45.78s`).
- `(D=8, S=1)`: `best_E = -586.73`, `bt = 16` (`min 2`), `K = 83`, `sq = 35,965` (`36.13s`).

While one restart at `(D=8, S=1)` reached `bt = 0` at unconstrained `K = 82–83`
with flat/noise IC (`E = -533.8, sq = 33,333`), **every single orbit across all
83/83 remained >900 energy units worse** than the weakest `K = 60` planted
control (`-1,640.98`) and failed to compress `K` below `80`.

## Scope limits

- Calibrated heuristic recovery scan, **NOT a formal deductive exclusion**.
- Sensitive to Zipfian/natural-language IC (`K = 26..60`); flat/uniform or
  homophonic plaintexts (`sq <= 50,000`), two-class / triggered 83-card moving
  swaps (`if p in T_sub: swap(p, p + D); rot(S)`), post-rotation 83-card swaps,
  and formal deductive `K_min` proofs on 83 cards remain open.

## Reproduction

```text
uv run --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/deck83_offset_sa_scan.py
```

All input, script, and planted-key hashes plus all 83 orbit records are saved
in `experiments/deck83_offset_sa_scan.json`.

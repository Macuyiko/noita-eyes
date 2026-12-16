# N2274. Complete 83-orbit blind joint `(deck0, trig[0..82])` SA recovery scan for arbitrary two-class 83-card moving swaps (NO hidden card)

Common reset at raw 1, all nine exposed panels in `data/corpus.json`, raw
zero-based header-inclusive `[1, end)` (1,027 body cells), **60 repeat-supported
weak ties only** (`hold2_offset.ties`). No hidden card, no language,
head-layout, class-size, or extra alignment assumptions.

## Model & exact prime-83 symmetry reduction

Single 83-card active deck `deck[0..82]` (no hidden card) where an arbitrary
unknown trigger subset `T_sub subset 0..82` (all $2^{83} \approx 9.67 \times 10^{24}$
subsets: single-trigger/space-only, vowels, consonants, digits, guarded `S=41/42`
plus sparse swaps, Naugam-style 2-class splits, or full swap) triggers
`swap(p, (p + D) % 83)` before `rot(deck, S)`:

```python
c = deck[p]
if p in T_sub:
    q = (p + D) % 83
    deck[p], deck[q] = deck[q], deck[p]
deck[:] = deck[S:83] + deck[:S]
```

Because 83 is prime, unit scaling $u \in \mathbb{Z}_{83}^*$ preserves arbitrary
subsets of `0..82` and collapses all `6,806 * 2^83 = 6.58e28` non-trivial
ciphers losslessly into **83 canonical orbits** (`(D=1..82, S=1)` + `(D=1, S=0)`).

## Calibrated joint SA controls & 83-orbit scan

Exact `O(1)`-rotation Numba raw-83 9-panel decryptor jointly optimizing `d0`
(83 cards) and `trig[0..82]` (83 bits) minimizing
`E(d0, trig) = 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)` (`24 x 1M`
steps/orbit = `1.992B` evals across 83 orbits + `48 x 3M` deep follow-up on top
3 = `2.424B` evals total, `950.2s`).

| Instance (`24 x 1M` identical budget) | `D_eval, S_eval` | `best_E` | `bt` (`min_bt`) | `K` | `sq` | Verdict |
|---|---|---:|---:|---:|---:|---|
| `D83_2C_K26_5TR` (`S=41`, 5 trig) | `81, 1` | **`-2606.12`** | `15` (`0`) | `44` | `124,869` | Exact `min_bt=0` hit |
| `D83_2C_K30_1TR` (`S=41`, 1 trig) | `81, 1` | **`-2533.13`** | `1` (`1`) | **`30`** | `117,415` | Near-exact recovery |
| `D83_2C_K41_8TR` (`S=41`, 8 trig) | `81, 1` | **`-1959.75`** | **`0`** (`0`) | **`41`** | `91,875` | Exact `bt=0` recovery |
| `D83_2C_K41_20TR` (`D=55,S=14`, 20 trig) | `81, 1` | **`-1975.28`** | **`0`** (`0`) | **`41`** | `92,581` | Exact `bt=0` recovery |
| `D83_2C_K58_15TR` (`D=33,S=8`, 15 trig) | `56, 1` | **`-1832.62`** | **`0`** (`0`) | **`56`** | `87,119` | Exact `bt=0` recovery |
| `D83_2C_K60_25TR` (`D=17,S=1`, 25 trig) | `17, 1` | **`-1714.90`** | **`0`** (`0`) | **`61`** | `82,109` | Exact `bt=0` recovery |
| `NULL_WRONG_D29` (same `S`, wrong `D`) | `29, 1` | `-896.70` | `28` (`25`) | `79` | `52,509` | Mismatched null |
| `NULL_WRONG_S0` (wrong `S=0`) | `1, 0` | `-122.33` | `23` (`23`) | `83` | `16,447` | Mismatched null |
| **Target best of all 83/83 orbits** | `49, 1` | **`-882.47`** | `28` (`min 2`) | `83` (`min 80`) | `max 53,953` | **0/83 hits** (median `-807.45`) |

**Deep follow-up (`48 x 3M` steps = `144M` evals/orbit) on top 3 orbits:**
- `(D=49, S=1)`: `best_E = -931.04`, `bt = 25` (`min 14`), `K = 83`, `sq = 53,661` (`50.21s`).
- `(D=51, S=1)`: `best_E = -864.91`, `bt = 25` (`min 15`), `K = 83`, `sq = 50,655` (`55.77s`).
- `(D=25, S=1)`: `best_E = -873.82`, `bt = 40` (`min 17`), `K = 83`, `sq = 54,469` (`50.31s`).

Every target orbit remained **>780 energy units worse** than the weakest `K = 60`
(`25`-trigger) planted control (`-1,714.90`, `bt = 0`) and worse than even the
mismatched-`D` null (`-896.70`) during the 83-orbit pass, with `0` zero-tie hits
and `K >= 80` everywhere.

## Scope limits

- Calibrated heuristic recovery scan, **NOT a formal deductive exclusion**.
- Sensitive to Zipfian/natural-language IC (`K = 26..60`, 1..25 arbitrary
  triggers); flat/uniform or homophonic plaintexts (`sq <= 55,000`),
  input-dependent swap offsets `D(p)`, two-shift rotations without swaps on raw
  83 cards, and formal deductive `K_min` proofs on 83 cards remain open.

## Reproduction

```text
uv run --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/deck83_twoclass_offset_sa_scan.py
```

All input, script, and planted-key hashes plus all 83 orbit records are saved
in `experiments/deck83_twoclass_offset_sa_scan.json`.

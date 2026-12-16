# N2275. Complete 5-stride blind joint `(deck0, cls[0..80])` SA recovery scan for 2-hidden-card (`81 + 2`) input-selected spare + rotation ciphers

Common reset at raw 1, all nine exposed panels in `data/corpus.json`, raw
zero-based header-inclusive `[1, end)` (1,027 body cells), **60 repeat-supported
weak ties only** (`hold2_offset.ties`). No language, head-layout, class-size,
or extra alignment assumptions.

## Model & exact $\mathbb{Z}_{81}^*$ symmetry reduction

Two-hidden-card non-FIFO no-double architecture (`81` active slots `0..80` +
`2` hidden spare slots `81, 82`), completely outside both the 1-spare (`82+1`)
and 0-spare (`83`) families:

```python
c = deck[p]                              # p in H subset 0..80 (arbitrary size K <= 81)
h = 81 + cls[p]                          # arbitrary 2-class selector cls in {0, 1}^81
deck[p], deck[h] = deck[h], deck[p]
deck[:81] = deck[S:81] + deck[:S]
```

This guarantees `lag 1 == 0`, all 83 symbols, exact reversibility, perfect
isomorphs, localized disturbance on edits, and natural lag-2/lag-3 suppression
(with `S = 27` additionally generating a `[0, 2, 4, 44, 18, 10]` lag-4 spike
via `3 * 27 = 81`).

Unit scaling $u \in \mathbb{Z}_{81}^*$ (`54` units coprime to 3) preserves
arbitrary subsets of `0..80` and collapses all `81 * 2^81 = 1.96e26` ciphers
losslessly to **5 canonical strides** corresponding to `gcd(S, 81) in {1, 3, 9, 27, 81}`:
`S = 1` (54 strides), `S = 3` (18), `S = 9` (6), `S = 27` (2), and `S = 0` (1).

## Calibrated joint SA controls & complete 5-stride scan

Exact `O(1)`-rotation Numba 83-card 2-spare 9-panel decryptor jointly
optimizing `d0` (83 cards) and `cls[0..80]` (81 bits) minimizing
`E(d0, cls) = 20.0 * n_illegal + 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)`.
Budget: `48 x 4M = 192M` full 9-panel evaluations per canonical stride (`960M`
across all 5 strides) plus `48 x 8M = 384M` deep follow-up on the top 2 strides
(`1.728B` target evals total, `977.1s`).

| Instance (`48 x 4M` identical budget) | `S_eval` | `best_E` | `ill` | `bt` (`min_bt`) | `K` | `sq` | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| `2SP_K30_50pct_S1` | `1` | **`-2210.29`** | **`0`** | **`0`** (`0`) | **`30`** | `102,513` | Exact `ill=0, bt=0` recovery |
| `2SP_K41_50pct_S1` | `1` | **`-1980.61`** | **`0`** | **`0`** (`0`) | **`41`** | `92,823` | Exact `ill=0, bt=0` recovery |
| `2SP_K41_20pct_S3` | `3` | **`-2260.26`** | **`0`** | **`0`** (`0`) | **`43`** | `105,671` | Exact `ill=0, bt=0` recovery |
| `2SP_K41_50pct_S9` | `9` | **`-2262.53`** | **`0`** | **`0`** (`0`) | **`48`** | `106,115` | Exact `ill=0, bt=0` recovery |
| `2SP_K41_50pct_S27` (lag-4 spike) | `27` | **`-2039.74`** | **`0`** | **`0`** (`0`) | **`41`** | `95,511` | Exact `ill=0, bt=0` recovery |
| `2SP_K58_50pct_S1` | `1` | **`-1535.07`** | **`0`** | **`0`** (`0`) | **`60`** | `73,867` | Exact `ill=0, bt=0` recovery |
| `NULL_WRONG_S3` (`S_plant=1`) | `3` | `-449.10` | `0` | `35` (`25`) | `81` | `33,891` | Mismatched null |
| `NULL_WRONG_S27` (`S_plant=1`) | `27` | `-149.82` | `0` | `30` (`28`) | `81` | `19,151` | Mismatched null |
| **Target `S = 1`** | `1` | **`-730.59`** | `0` | `47` (`23`) | `81` | `49,413` | No hit (deep `-763.73`, `bt=45`) |
| **Target `S = 3`** | `3` | `-499.89` | `0` | `24` (`6`) | `79` | `33,563` | No hit (deep `-502.79`, `bt=19`) |
| **Target `S = 9`** | `9` | `-358.36` | `0` | `12` (`2`) | `80` | `24,471` | No hit |
| **Target `S = 27`** | `27` | `-209.12` | `0` | `26` (`22`) | `79` | `20,801` | No hit |
| **Target `S = 0`** | `0` | `9.34` | `0` | `51` (`50`) | `81` | `16,689` | No hit |

All `6 / 6` matched Zipfian controls (`K = 30, 41, 58` across `S = 1, 3, 9, 27`)
recovered **exact `ill = 0, bt = 0`**, while all `5 / 5` target strides stayed
**>770 energy units worse** than even the weakest `K = 58` plant (`-1,535.07`)
with `0` zero-tie hits and `K >= 78`.

## Scope limits

- Calibrated heuristic recovery scan, **NOT a formal deductive exclusion**.
- Sensitive to Zipfian/natural-language IC (`K = 30..58`); flat/uniform or
  homophonic plaintexts (`sq <= 55,000`), 2-spare + moving-swap hybrids,
  3-spare (`80 + 3`) architectures, and formal deductive proofs on 2-spare
  decks remain open.

## Reproduction

```text
uv run --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold3_2spare_rot_sa_scan.py
```

All input, script, and planted-key hashes plus all stride records are saved in
`experiments/hold3_2spare_rot_sa_scan.json`.

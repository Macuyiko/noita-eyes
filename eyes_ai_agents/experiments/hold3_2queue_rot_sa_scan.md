# N2276. Complete 5-stride blind joint `(deck0, trig[0..80])` SA recovery scan for 2-hidden-card (`81 + 2`) toggle-queue / push-down stack + rotation ciphers

Common reset at raw 1, all nine exposed panels in `data/corpus.json`, raw
zero-based header-inclusive `[1, end)` (1,027 body cells), **60 repeat-supported
weak ties only** (`hold2_offset.ties`). No language, head-layout, class-size,
or extra alignment assumptions.

## Model & exact $\mathbb{Z}_{81}^*$ symmetry reduction

Two-hidden-card toggle-queue / push-down stack architecture (`81` active slots
`0..80` + shallow spare `81` + deep spare `82`), distinct from `N2275`'s
independent spare selector:

```python
c = deck[p]                              # p in H subset 0..80 (arbitrary size K <= 81)
deck[p], deck[81] = deck[81], deck[p]    # emitted card enters shallow spare 81
if p in T_sub:                           # arbitrary subset T_sub subset 0..80 (2^81 subsets)
    deck[81], deck[82] = deck[82], deck[81]   # push c to deep spare 82, pop 82 to 81
deck[:81] = deck[S:81] + deck[:S]
```

This guarantees `lag 1 == 0`, all 83 symbols, exact reversibility, perfect
isomorphs, localized disturbance, and natural lag-2/3 suppression (with `S = 27`
producing lag-1..6 `[0, 5, 7, 45, 32, 28]`). Note `T_sub = ALL` is a pure
2-card FIFO queue (`lag 2 == 0`, contradicting the 5 raw lag-2 repeats).
Unit scaling $u \in \mathbb{Z}_{81}^*$ collapses all `81 * 2^81 = 1.96e26`
ciphers losslessly into **5 canonical strides** `S in {1, 3, 9, 27, 0}`.

## Calibrated joint SA controls & complete 5-stride scan

Exact `O(1)`-rotation Numba 83-card 2-spare toggle-queue 9-panel decryptor
minimizing `E(d0, trig) = 20.0 * n_illegal + 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)`.
Budget: `48 x 4M = 192M` evals/stride (`960M` across all 5 strides) + `48 x 8M`
deep follow-up on top 2 (`1.728B` target evals total, `754.6s`). Every reported
endpoint passed independent re-evaluation assertion.

| Instance (`48 x 4M` identical budget) | `S_eval` | `best_E` | `ill` | `bt` (`min_bt`) | `K` | `sq` | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| `2Q_K30_50pct_S1` | `1` | **`-2221.68`** | **`0`** | **`0`** (`0`) | **`30`** | `103,031` | Exact `ill=0, bt=0` recovery |
| `2Q_K41_50pct_S1` | `1` | **`-2241.57`** | **`0`** | **`0`** (`0`) | **`41`** | `104,685` | Exact `ill=0, bt=0` recovery |
| `2Q_K41_20pct_S3` | `3` | **`-1955.44`** | **`0`** | **`0`** (`0`) | **`41`** | `91,679` | Exact `ill=0, bt=0` recovery |
| `2Q_K41_50pct_S9` | `9` | **`-2051.33`** | **`0`** | **`0`** (`0`) | **`47`** | `96,447` | Exact `ill=0, bt=0` recovery |
| `2Q_K41_50pct_S27` | `27` | **`-2086.52`** | **`0`** | **`0`** (`0`) | **`40`** | `97,569` | Exact `ill=0, bt=0` recovery |
| `2Q_K58_50pct_S1` | `1` | **`-1849.51`** | **`0`** | **`0`** (`0`) | **`58`** | `88,023` | Exact `ill=0, bt=0` recovery |
| `NULL_WRONG_S3` (`S_plant=1`) | `3` | `-742.64` | `0` | `24` (`14`) | `77` | `44,461` | Mismatched null |
| `NULL_WRONG_S27` (`S_plant=1`) | `27` | `-136.08` | `0` | `29` (`28`) | `81` | `18,299` | Mismatched null |
| **Target `S = 1`** | `1` | **`-769.63`** | `0` | `45` (`18`) | `81` | `50,733` | No hit (deep `-783.62`, `bt=34`) |
| **Target `S = 3`** | `3` | `-502.93` | `0` | `28` (`11`) | `81` | `34,747` | No hit (deep `-528.62`, `bt=19`) |
| **Target `S = 9`** | `9` | `-368.05` | `0` | `12` (`3`) | `79` | `24,843` | No hit |
| **Target `S = 27`** | `27` | `-217.97` | `0` | `26` (`24`) | `79` | `21,203` | No hit |
| **Target `S = 0`** | `0` | `0.28` | `0` | `48` (`48`) | `81` | `16,419` | No hit |

All `6 / 6` matched Zipfian plants (`K = 30, 41, 58` across `S = 1, 3, 9, 27`)
recovered **exact `ill = 0, bt = 0`** (and exact `K = 30, 41, 58`), while all
`5 / 5` target strides remained **>1,065 energy units worse** than even the
weakest `K = 58` plant (`-1,849.51`) with `0` zero-tie hits and `K >= 78`.

## Scope limits

- Calibrated heuristic recovery scan, **NOT a formal deductive exclusion**.
- Sensitive to Zipfian/natural-language IC (`K = 30..58`); flat/uniform or
  homophonic plaintexts (`sq <= 55,000`), 2-spare + moving-swap hybrids,
  3-spare (`80 + 3`) architectures, and formal deductive proofs remain open.

## Reproduction

```text
uv run --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold3_2queue_rot_sa_scan.py
```

All input, script, and planted-key hashes plus all stride records are saved in
`experiments/hold3_2queue_rot_sa_scan.json`.

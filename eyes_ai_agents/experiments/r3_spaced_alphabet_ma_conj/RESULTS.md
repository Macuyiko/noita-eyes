# N1339 — Non-Contiguous / Spaced Plaintext Alphabets `slot(p) = (a*p + off) % 83` via Exact `M_{a,off}` Gauge Conjugation (`338,848` Arbitrary-Deck Rules)

## Motivation
Every prior arbitrary-deck (`P_0 in S_83`) XGAK sweep (`~15.8M` rules) assumed plaintext letters occupy a contiguous interval `[0..K-1]` in the 83-card deck. Under a spaced arithmetic-progression alphabet `slot(p) = (a*p + off) % 83` (such as `a = 3`, where `3 * 27 = 81` cards span the full deck and `U_0 = R^1` produces `lag=1 = 0` and depressed `lag=2`, or `a = 4`, where `U_0 = R^1` produces a spike at `lag = 4`), exact gauge conjugation `P_0' = P_0 o M_{a,off}` maps the cipher to contiguous `[0..K-1]` with `U_0' = R^{s * a^{-1} mod 83}` and `B' = M_{a,off}^{-1} o B o M_{a,off}` — permutations absent from all prior catalogs.

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Solver:** `solve_single_rule` (`c1_omit_wide_numba.py`, `K=27`, `no_adj=True`, `max_wlen=12`, `cap=150,000`) + strict 4-map + `W1[63:93)` verification (`verify_strict_omit`).
- **Mandatory Planted Arbitrary-Deck Calibration:** Encrypted directly with non-contiguous `slot(p) = (3*p + 7) % 83`, `U_0 = R^1`, `B = FARO_OUT` -> recovered via `B' = conj(FARO_OUT, 3, 7)` and `s' = 28`: **`status=1`**.

## Real-Corpus Results (`338,848` arbitrary-deck rules, `312.61s`, 24-thread Numba)
| Sweep | Unique `B'` | Rules | `NO` | Loose Hits | `STRICT_SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `MA40_CAT43_PLAIN_K27` (`a=2..41, off=0, 43 B x 82 s`) | `1,164` | `95,448` | `95,429` | `0` | `0` | `19` | `81.50s` |
| `MA40_CAT43_OMIT_K27` (`a=2..41, off=0, 43 B x 22 s`) | `1,164` | `25,608` | `25,608` | `0` | `0` | `0` | `127.63s` |
| `MA234_ALL83OFF_F16_PLAIN` (`a in {2,3,4}, all 83 off, 16 B x 82 s`) | `2,656` | `217,792` | `217,723` | `0` | `0` | `69` | `103.41s` |
| **Total** | **`3,820`** | **`338,848`** | **`338,760` (`99.974%`)** | **`0`** | **`0`** | **`88`** | **`312.61s`** |

## Scope Boundary
Excludes all `338,760` proven-`NO` arbitrary-deck spaced-alphabet `slot(p) = (a*p + off) % 83` rules under `K=27`, `no_adj=True`, `max_wlen=12`, and Cluster-1 `H5`/`W1S`/`H1`/`H6`/`E1` alignment. Does not exclude the `88` `CAP` rules, non-arithmetic arbitrary 27-subsets `A subset Z_83`, `K > 27`, or non-catalog `B in S_83`.

# `100.0000%` Zero-CAP Unified-4-Map `OMIT_PREV_PLAINTEXT` Closure Across `CAT43` (All `83` Strides + `K=29/31`), `NONCAT237` (All `53` Non-Zero-Repeat Strides), & `PRNG10` (`24` Small/Zero Strides) (`N1761`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Model & Calibration
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact **unified 4-map** solver (`solve_omit_unified_4map` calling `check_full_4maps`: `H5 + W1S + H1 + H6` simultaneously in one graph, fixing `c1_omit_wide_numba`'s `H5`-omitted BFS, + `E1` + `W1[63:93)`), `OMIT_PREV_PLAINTEXT` (ordinary read mask `[1..K]`, Space read mask `[0..1]`, covering ALL small/unit/zero/wrap strides where plain no-repeat fails!), `no_adj=True`, `max_wlen=12`.
- **Calibrations (3/3 PASS, `status=1`):**
  1. `CALIB1 OMIT_U4 s=1 FO K27` (`seed=175404`): `status=1`.
  2. `CALIB2 OMIT_U4 s=0 FO K27` (`seed=175410`): `status=1`.
  3. `CALIB3 OMIT_U4 s=2 M0 K29` (`seed=175906`): `status=1`.

## Results (`100.0000%` Zero-CAP Exact `NO`)

| Group | `K` | `B` Set | Strides | Cap (`lo -> hi`) | Rules | Exact `NO` | Rate | `SAT` | `CAP` |
|---|---:|---|---|---|---:|---:|---:|---:|---:|
| `OMIT_U4_CAT43_ALL83S` | 27 | ALL `43` `CAT43` | ALL `83` (`[0..82]`) | `500k -> 5M` (`1` retried) | 3,569 | 3,569 | **100.00%** | 0 | 0 |
| `OMIT_U4_CAT43_K29_24S` | 29 | ALL `43` `CAT43` | `24` small/zero/wrap | `500k -> 5M` (`1` retried) | 1,032 | 1,032 | **100.00%** | 0 | 0 |
| `OMIT_U4_CAT43_K31_24S` | 31 | ALL `43` `CAT43` | `24` small/zero/wrap | `500k -> 5M` (`1` retried) | 1,032 | 1,032 | **100.00%** | 0 | 0 |
| `OMIT_U4_NC237_53NS` | 27 | ALL `237` `NONCAT237` | ALL `53` non-zr (`[0..26] U [57..82]`) | `300k -> 3M -> 30M` (`29`, then `4` `s=0` retried) | 12,561 | 12,561 | **100.00%** | 0 | 0 |
| `OMIT_U4_PRNG10_24S` | 27 | ALL `3,297` `PRNG10` | `24` small/zero/wrap | `150k -> 2M` (`59` retried) | 79,128 | 79,128 | **100.00%** | 0 | 0 |
| **Grand Total** | | | | | **97,322** | **97,322** | **100.0000%** | **0** | **0** |

*Note on the `4` final `s=0` `NONCAT237` CAPs closed at `cap=30M` (`215.6s`): `MONGEAN_0_R26`, `MONGEAN_0_R27`, `POP0_26`, `POP0_27` all proved exact `NO` (`status=0`), bringing `OMIT_U4_NC237_51NS` and the entire sweep to `100.0000%` (`0` CAP).*

## Scope & Limitations
- Exact `100.0000%` zero-CAP exclusion within the stated Cluster-1 `OMIT_PREV_PLAINTEXT` model (`K=27/29/31`, `no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$).
- Note: `N1756`'s `1,500` `OMIT_SLIDE16` CAPs (predominantly `s=0,1,2` on 16-slot near-identity block shuffles) remain `UNKNOWN` (`95.82%` exact `NO`, `0` SAT in `N1756`). Reopen for `no_adj=False`, `max_wlen > 12`, `K > 31`, remaining `27` small strides on `PRNG10`/`K=29`/`K=31`, or arbitrary unstructured `B`.

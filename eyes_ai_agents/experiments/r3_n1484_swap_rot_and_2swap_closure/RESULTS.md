# N1592 — Direct `N1484` Always-Rotate + Elementary-Move Closure: All `3,403` `swap(a,b) o R^s` & `R^s o swap(a,b)` (`K=27`, `K=31`, `PRE-STEP`, `OMIT_PREV`) & All `3,321` `rev_slice(a,b) o R^s` (`509,794/509,794 = 100.0000%` NO, `0` CAP)

## Motivation & Mathematical Conjugation Reach
- `N1484` showed that `U_let = R^1` and `U_sp = swap(a, b) o R^1` (a 2-cycle permutation of orders `d` and `83-d`, NOT a pure transposition `swap(a,b)`!) on `31` non-contiguous readable heads simultaneously attains both `E1/W1` and `E4/E5` stutter minima.
- By exact conjugation `phi_a(x) = a*x mod 83`, closing `U_let = R^s`, `U_sp = swap(x, y) o R^s` across all `3,403` transpositions and all `32` zero-repeat strides `[26..57]` **simultaneously covers all linear strided head sets `slot(p) = a*p mod 83` (`a = 1..41`, including `M2` & `M3` with `s = +-1`)** for all `3,403` single-transposition `N1484` rules!

## Scope & Recovery Check
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), **arbitrary `P_0 in S_83`**, `no_adj=True`, `max_wlen=12`, `cap=150,000`.
- **Calibrations (`3/3` PASS):** `CALIB1 K27 SWP(9,35)oR27 = 1`, `CALIB2 K31 SWP(9,35)oR35 = 1`, `CALIB3 PRE SWP(9,35)oR27 = 1`.

## Results (`429.9s`)
| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `SWP_ROT_K27_PLAIN` | All `3,403` `swap(a,b) o R^s` x `32` strides `[26..57]` (`K=27`) | `108,896` | `108,896` | `100.00%` | `0` | `0` | `62.5s` |
| `ROT_SWP_K27_PLAIN` | All `3,403` `R^s o swap(a,b)` x `32` strides `[26..57]` (`K=27`) | `108,896` | `108,896` | `100.00%` | `0` | `0` | `36.0s` |
| `SWP_ROT_K31_N1484` | All `3,403` `swap(a,b) o R^s` x `24` `K=31` strides `[30..53]` | `81,672` | `81,672` | `100.00%` | `0` | `0` | `73.9s` |
| `SWP_ROT_K27_PRE` | All `3,403` `swap(a,b) o R^s` x `32` strides (`PRE-STEP`) | `108,896` | `108,896` | `100.00%` | `0` | `0` | `58.8s` |
| `SWP_ROT_K27_OMIT` | All `3,403` `swap(a,b) o R^s` x `22` `OMIT_PREV` strides | `74,866` | `74,866` | `100.00%` | `0` | `0` | `170.1s` |
| `REVSLICE_ROT_K27` | All `3,321` `rev_slice(a,b) o R^s` x `8` core strides | `26,568` | `26,568` | `100.00%` | `0` | `0` | `10.8s` |
| **Total** | | **`509,794`** | **`509,794`** | **`100.0000%`** | **`0`** | **`0`** | **`429.9s`** |

## Scope Boundary
Excludes all `509,794` tested arbitrary-`P_0` single-transposition+rotate & `rev_slice+rotate` rules within Cluster-1 `no_adj=True, max_wlen=12` scope (and all linear strided head sets `slot(p)=a*p mod 83` by conjugation). Non-arithmetic independent head sets `H subset Z_83`, multi-swap (`k>=2`) `U_sp`, `max_adj_sp>=2`, and `>=3-Class` variants remain outside scope.

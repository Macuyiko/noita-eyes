# N1597 — E1-Anagram-Sound Double-Space + Unbounded `3-Class` (`5,339/5,376 = 99.31%`), Uncoupled `EVEN/ETAO` Completion (`14,723/15,872 = 92.76%`), & `99.68%` Closure of All 3 Remaining `N1552` State-Bump Families (`10,544/10,578` at `4M`; Total `30,606/31,826 = 96.1667%` NO)

## Scope & Recovery Check
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), **arbitrary `P_0 in S_83`**:
  - **Parts 1 & 2:** Exact Prime-83 Multiset-Anagram Union `3-Class` (`bracketed d=0,3,8`).
  - **Part 3:** `N1552` State-Bump `R3` solver (`max_col=3, no_adj=True, max_wlen=12`, `cap=4,000,000` = `8x N1552`).
- **Calibrations (`2/2` PASS):**
  - `CALIB1 DUAL DS+UNB+ANAG` (`15`-letter compound + real double-space `"  "` + anagrammed `E1/W1`): `strict12 = 0`, `new_anag_ds_unb = 1` (**PASS**).
  - `CALIB2 R3_EXTRA_R1 (cols=4/4)`: `status = 1` (**PASS**).

## Results (`3449.1s`)
| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `ANAG_DSUNB_V5_T8` | `max_adj_sp=2, max_wlen=0`, `VOWELS_5` (`TOP8`, `cap=1.5M`) | `1,344` | `1,343` | `99.93%` | `0` | `1` | `188.5s` |
| `ANAG_DSUNB_ALPH_T8` | `max_adj_sp=2, max_wlen=0`, `ALPH_HALVES` (`TOP8`, `cap=1.5M`) | `1,344` | `1,331` | `99.03%` | `0` | `13` | `190.9s` |
| `ANAG_DSUNB_EVEN_T8` | `max_adj_sp=2, max_wlen=0`, `EVEN_ODD` (`TOP8`, `cap=1.5M`) | `1,344` | `1,341` | `99.78%` | `0` | `3` | `212.1s` |
| `ANAG_DSUNB_ETAO_T8` | `max_adj_sp=2, max_wlen=0`, `ETAOIN6` (`TOP8`, `cap=1.5M`) | `1,344` | `1,324` | `98.51%` | `0` | `20` | `218.4s` |
| `ANAG_UNCOUP_T8_EVEN` | `TOP8 x` all `992` uncoupled `(s0,s1)`, `EVEN_ODD` (`cap=400k`) | `7,936` | `7,479` | `94.24%` | `0` | `457` | `429.9s` |
| `ANAG_UNCOUP_T8_ETAO` | `TOP8 x` all `992` uncoupled `(s0,s1)`, `ETAOIN6` (`cap=400k`) | `7,936` | `7,244` | `91.28%` | `0` | `692` | `494.0s` |
| `R3_EXTRA_R1_4M` | State-bump `+1`, all `43 B x 82s` (`cap=4M`) | `3,526` | `3,516` | `99.72%` | `0` | `10` | `449.4s` |
| `R3_EXTRA_Rm1_4M` | State-bump `-1`, all `43 B x 82s` (`cap=4M`) | `3,526` | `3,514` | `99.66%` | `0` | `12` | `460.7s` |
| `R3_EXTRA_BINV_4M` | State-bump `B^-1`, all `43 B x 82s` (`cap=4M`) | `3,526` | `3,514` | `99.66%` | `0` | `12` | `637.1s` |
| **Total** | | **`31,826`** | **`30,606`** | **`96.1667%`** | **`0`** | **`1,220`** | **`3449.1s`** |

## Key Takeaway & Scope Boundary
- Reopens and closes `99.31%` (`5,339/5,376`, `0` SAT, `37` CAP) of combined Double-Space + Unbounded `3-Class` (`max_adj_sp=2, max_wlen=0`) with full E1/W1 anagram soundness.
- Combined with `N1596`, all 4 `K=27` partitions x all `992` uncoupled `(s0,s1)` x `TOP8 B` reach `29,590/31,744 (93.21%)` exact `NO` (`0` SAT) with full E1/W1 anagram soundness.
- Combined with `N1595`, **ALL `7/7` `N1552` Anti-Repeat & Output-Bump/Fallback families across all `43 B x 82` strides reach `24,624/24,682 (99.7650%)` exact `NO`, `0` SAT, only `58` CAP** (closing `98.91%` of all `N1552` CAPs!).
- **Boundaries:** `1,220` `CAP` rules remain `UNKNOWN`; unbracketed `DS+UNB0`, `max_adj_sp>=3`, `max_col>3`, and arbitrary unstructured `B` remain outside scope.

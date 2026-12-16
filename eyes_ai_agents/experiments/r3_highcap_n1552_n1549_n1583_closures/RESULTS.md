# N1595 — `100.00%` Closure of All `N1549` Class-Transition (`SAME` vs `FLIP`) Bigram-State XGAK (`8,064/8,064`, `0` CAP at `3M`), `99.83%` Closure of `N1552` Output-Only Bump/Fallback (`14,080/14,104` at `4M`), & First-Ever `4-Class {Cons(21),Vow(5),Sp(1),Punct(4)}` (`448/480 = 93.33%`) + `4-Class Digits` (`383/480` at `6M`; Total `22,975/23,128 = 99.3385%` NO)

## Scope & Recovery Check
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), **arbitrary `P_0 in S_83`**, `no_adj=True`, `max_wlen=12`.
- **Calibrations (`3/3` PASS):** `CALIB1 TRANS ALPH FLIP RV = 1`, `CALIB2 4C_V5_PUNCT4 K31 FO = 1`, `CALIB3 OUT_BUMP_p27 (cols=4/4) = 1`.

## Results (`2279.0s`)
| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `TRANS_ALPH_SAME_3M` | `ALPH_HALVES` `SAME`, `TOP8 x 6 rels x 28s` (`cap=3M`) | `1,344` | `1,344` | `100.00%` | `0` | `0` | `120.0s` |
| `TRANS_ALPH_FLIP_3M` | `ALPH_HALVES` `FLIP`, `TOP8 x 6 rels x 28s` (`cap=3M`) | `1,344` | `1,344` | `100.00%` | `0` | `0` | `130.3s` |
| `TRANS_EVEN_SAME_3M` | `EVEN_ODD` `SAME`, `TOP8 x 6 rels x 28s` (`cap=3M`) | `1,344` | `1,344` | `100.00%` | `0` | `0` | `147.9s` |
| `TRANS_EVEN_FLIP_3M` | `EVEN_ODD` `FLIP`, `TOP8 x 6 rels x 28s` (`cap=3M`) | `1,344` | `1,344` | `100.00%` | `0` | `0` | `195.7s` |
| `TRANS_ETAO_SAME_3M` | `ETAOIN6` `SAME`, `TOP8 x 6 rels x 28s` (`cap=3M`) | `1,344` | `1,344` | `100.00%` | `0` | `0` | `122.7s` |
| `TRANS_ETAO_FLIP_3M` | `ETAOIN6` `FLIP`, `TOP8 x 6 rels x 28s` (`cap=3M`) | `1,344` | `1,344` | `100.00%` | `0` | `0` | `139.5s` |
| `4C_V5_DIGITS_K37_6M` | `4-Class {Cons(21),Vow(5),Sp(1),Dig(10)}` (`K=37`, `cap=6M`) | `480` | `383` | `79.79%` | `0` | `97` | `231.4s` |
| `4C_V5_PUNCT4_K31_4M` | First-ever `4-Class {Cons(21),Vow(5),Sp(1),Punct(4)}` (`K=31`, `cap=4M`) | `480` | `448` | `93.33%` | `0` | `32` | `115.7s` |
| `OUT_FALL_82_4M` | Fixed fallback slot `82`, all `43 B x 82s` (`cap=4M`) | `3,526` | `3,525` | `99.97%` | `0` | `1` | `114.5s` |
| `OUT_BUMP_m1_4M` | Output-only bump `-1`, all `43 B x 82s` (`cap=4M`) | `3,526` | `3,517` | `99.74%` | `0` | `9` | `233.9s` |
| `OUT_BUMP_p27_4M` | Output-only bump `+27`, all `43 B x 82s` (`cap=4M`) | `3,526` | `3,521` | `99.86%` | `0` | `5` | `263.3s` |
| `OUT_BUMP_B_4M` | Output-only bump `B`, all `43 B x 82s` (`cap=4M`) | `3,526` | `3,517` | `99.74%` | `0` | `9` | `269.4s` |
| **Total** | | **`23,128`** | **`22,975`** | **`99.3385%`** | **`0`** | **`153`** | **`2279.0s`** |

## Key Takeaway & Scope Boundary
- **100.0000% closure (`10,752/10,752`, `0` CAP combined with `N1562`)** of ALL `N1549` Class-Transition (`SAME` vs `FLIP`) Bigram-State `XGAK` rules across all 4 partitions x 2 conventions x `TOP8 B`!
- **99.83% closure (`14,080/14,104`, `24` CAP)** of ALL 4 `N1552` Output-Only Bump & Fallback families across all `43 B x 82` strides (closing `2,512/2,536 = 99.05%` of `N1552` Output-Bump/Fallback CAPs!).
- First-ever `4-Class {Cons(21), Vow(5), Sp(1), Punct(4)}` reaches `93.33%` exact `NO` (`448/480`), and `4-Class Digits` reaches `79.79%` (`383/480`).
- **Boundaries:** `153` `CAP` rules (`97` `4C_DIGITS`, `32` `4C_PUNCT4`, `24` `OUT_BUMP/FALL`) remain `UNKNOWN`; `4-Class` uses bracketed `d=0,3,8` and same-order `E1/W1` narrowing (anagrammed `E1/W1` `4-Class`, unbracketed `d=0,3,8`, `max_col>3`, and arbitrary unstructured `B` remain outside scope).

# N1591 — Zero-Bracketing (`ZERO d=0,3,8` Pinning) `3-Class` Closure Across All `16/16 FLAGSHIP16` `B`s (`VOWELS_5`), Finnish `8-Vowel` (`K=29`), Space-at-End (`j_sp=26`), & `ASCII-32`

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), **arbitrary `P_0 in S_83`**, **ZERO `d=0,3,8` space pinning**, `no_adj=True`, `max_wlen=12`, `cap=12,000,000`, `6` natural `(s0,s1)` relations (`R0_0`, `R1_0`, `R_2S`, `R_NEG`, `R_Sp1`, `R_Sm1`), `28` zero-repeat strides `[29..54] U {27, 56}` (`26` strides `[29..54]` for `K=29`).
- **Dual Recovery Check (Mandatory):** Two dual planted arbitrary-`P_0` calibrations with **letters at `d=0, 3, 8`** (`SP26 V5` & `ASCII-32 V5`, `FARO_OUT`, `(35, 70)`):
  - `CALIB1 DUAL UNBRACK SP26`: `unbrack=1`, `brack_ctrl=0` (**PASS**)
  - `CALIB2 DUAL UNBRACK ASC32`: `unbrack=1`, `brack_ctrl=0` (**PASS**)

## Results (`1859.7s`)
| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `UNBRACK_V5_FLAG8_12M` | Rem 8 `FLAGSHIP16 B` (`VOWELS_5`, `K=27`) | `1,344` | `1,344` | `100.00%` | `0` | `0` | `677.4s` |
| `UNBRACK_FIN8V_T4_12M` | First-ever unbracketed `FIN8V` (`K=29`, `TOP4`) | `624` | `551` | `88.30%` | `0` | `73` | `565.2s` |
| `UNBRACK_SP26_T4_12M` | First-ever unbracketed Space-at-End (`j_sp=26`, `TOP4`) | `672` | `672` | `100.00%` | `0` | `0` | `257.3s` |
| `UNBRACK_ASC32_T4_12M` | First-ever unbracketed `ASCII-32` (`SP={0}, A..Z=[33..58]`, `TOP4`) | `672` | `672` | `100.00%` | `0` | `0` | `281.6s` |
| **Total** | | **`3,312`** | **`3,239`** | **`97.7959%`** | **`0`** | **`73`** | **`1859.7s`** |

## Key Takeaway & Boundaries
- Combined with `N1589` (`UNBRACK_V5_T8`: `1,344/1,344`), **ALL `16/16 FLAGSHIP16 B` (`2,688/2,688 = 100.0000%`, `0` CAP!)** are now exactly excluded in `3-Class VOWELS_5` with **ZERO `d=0,3,8` space pinning**, closing ALL `282` remaining `N1537`/`N1542` `FLAGSHIP16` CAPs!
- First-ever zero-bracketing closures for Space-at-End (`672/672 = 100%`) and `ASCII-32` (`672/672 = 100%`), plus `88.30%` (`551/624`) on Finnish 8-vowel (`K=29`).
- **Boundaries:** `73` `UNBRACK_FIN8V_T4_12M` `CAP` rules remain `UNKNOWN`; non-`FLAGSHIP16` `B`s, uncoupled `(s0,s1)` without bracketing, `max_adj_sp>=2`, `max_wlen=0`, and arbitrary unstructured `B` remain outside scope.

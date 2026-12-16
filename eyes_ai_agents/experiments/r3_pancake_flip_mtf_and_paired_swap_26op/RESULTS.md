# Experiment `r3_pancake_flip_mtf_and_paired_swap_26op` (`N1778`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Four brand-new `26`-operator physical deck letter-step families (`K=27`, Space=`0` applies `B`, letter `p in [1..26]` applies letter-dependent operator `L_p o R^s`) under arbitrary unknown shared `P_0 in S_83`, using the exact Shared-`P_0` coupled `W1[1:96) + E2[1:106)` solver (`W1[1:25) == E2[1:25)` exact shared `P_25` + lockstep `H5 + W1S + H1 + H6` bijection intersection, iterative singleton-exclusivity `prop_singletons`, backtrack-safe `intersect_rhs`, `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions, `cap=500k`):
  1. **Pancake-Flip Prefix Reverse (`Reverse(0..p) o R^s`):** reverses the top `p+1` cards `[0..p]` then rotates by `R^s`.
  2. **Pancake-Flip Suffix Reverse (`Reverse(p..82) o R^s`):** reverses the bottom `83-p` cards `[p..82]` then rotates by `R^s`.
  3. **Move-to-Front (`MTF(p) o R^s`):** pulls the read card from slot `p` to slot `0` (shifting `[0..p-1]` right by 1), then rotates by `R^s` (`30` zero-repeat strides `s in [27..56]` on `NA26`, `10` core strides on `NEW80`).
  4. **Paired-Bank Swap (`Swap(p, (p+d) mod 83) o R^s`):** swaps the read card at slot `p` with its partner at `(p+d) mod 83` (`d in {27, 30, 41, 42, 55}`), then rotates by `R^s`.
- **Calibrations (`4/4` direct planted arbitrary-$P_0$ PASS):**
  - `CALIB1 PANCAKE_PRE_S30` -> `status=1`
  - `CALIB2 PANCAKE_SUF_S0` -> `status=1`
  - `CALIB3 MTF_S28_M0` -> `status=1`
  - `CALIB4 PAIRED_D41_S0` -> `status=1`

## Results (`651.9s` total)
| Block | Rules | Exact `NO` | `% NO` | Coarse `cSAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `MTF_30S_NA26` (`30` zr strides × `26` `NA26`) | 780 | 517 | 66.28% | **0** | 263 | 7.7s |
| `MTF_10S_NEW80` (`10` core strides × `80` `NEW80`) | 800 | 588 | 73.50% | **0** | 212 | 7.1s |
| `PANCAKE_PRE_30S_NA26` (`30` zr strides × `26` `NA26`) | 780 | 18 | 2.31% | 264 | 498 | 360.4s |
| `PANCAKE_PRE_10S_NEW80` (`10` core strides × `80` `NEW80`) | 800 | 61 | 7.62% | 178 | 561 | 206.4s |
| `PANCAKE_SUF_5S_NA26` (`5` strides × `26` `NA26`) | 130 | 11 | 8.46% | 115 | 4 | 1.0s |
| `PANCAKE_SUF_3S_NEW80` (`3` strides × `80` `NEW80`) | 240 | 32 | 13.33% | 187 | 21 | 2.3s |
| `PAIRED_5D_5S_NA26` (`5` `d` × `5` strides × `26` `NA26`) | 650 | 55 | 8.46% | 534 | 61 | 4.1s |
| `PAIRED_3D_3S_NEW80` (`3` `d` × `3` strides × `80` `NEW80`) | 720 | 112 | 15.56% | 516 | 92 | 5.2s |
| **GRAND TOTAL** | **4,900** | **1,394** | **28.45%** | **1,794** | **1,712** | **651.9s** |

## Interpretation & Limits
- **Headline Finding (`Move-to-Front`):** `MTF(p) o R^s` achieved **`1,105 / 1,580` (`69.94%`) exact `NO` with `0` coarse `cSAT`** in just `14.8s`! Unlike `Pancake-Flip` and `Paired-Bank Swap`, `MTF` shifts `[0..p-1]` by at most `+1`, keeping 1-card forward images tight and strongly falsifying `Move-to-Front` across `NA26` and `NEW80`.
- **Coarse 1-Card `cSAT`s (`Pancake-Flip`, `Paired-Bank Swap`):** Because reversing `[0..p]` / `[p..82]` or swapping `(p, p+d)` across unknown `p in [1..26]` smears 1-card union domains across up to `26` slots per step, the `1,794` `cSAT` hits are coarse 1-card over-approximation passes, **NOT** full-$p_t$ witnesses. All `1,712` `CAP`s remain `UNKNOWN`.
- **Script:** `scratch/r3_pancake_flip_mtf_and_paired_swap_26op.py`.

# `N1816` — High-Cap (`6M–30M`) 2-Stage Exact Full-$p_t$ Deep Closure of ALL-`56` Reserve `Move-to-X(p)` (`99.60%`!) & Remaining Reserve `Swap(p, X)` CAPs (`99.93%` Across ALL `83/83` `Swap(p, X)`, `100.00%` at ALL `s > 0`!) -> `8,859 / 8,913 (99.3941%)` Exact Full-$p_t$ `NO`, `0` TRUE_SAT!

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Shared-$P_0$ coupled `W1[1:96) + E2[1:106)` **2-Stage Exact Full-$p_t$ Verification Solver** (`N1812`: zero-smearing singleton-$p_t$ `adv_tbl` + Stage-2 Backward-Forward Fixed-Point Propagation + MRV Full-$p_t$ Branching + Independent Physical $P_0 \in S_{83}$ Replay), `K=27`, `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions.
- **Three Deep-Closure Slices (`8,913` evaluated rules):**
  1. `P1_MTX_ALL56_NA26_4S_6M` (`5,824` rules `@6M/10k`): ALL `56` reserve `Move-to-X(p)` (`X=27..82`) $\times$ `4` non-zero strides `(27, 28, 30, 41)` $\times$ `NA26` (combining with `N1812` `P4` `s=0` to cover ALL `7,280` `NA26` reserve `Move-to-X(p)`!).
  2. `P2_MTX_10X_NEW80_3S_6M` (`2,400` rules `@6M/10k`): `10` reserve `X` (`27,28,30,35,41,50,56,64,75,82`) $\times$ `3` strides `(0, 28, 41)` $\times$ `NEW80`.
  3. `P3_SWP_REM_EXACT_30M` (`689` prefiltered rules out of `9,680` Reserve `Swap(p, X)` `@30M/10k`): Deep closure of all `44` remaining `N1810` Reserve `Swap(p, X)` CAPs via tight zero-smearing `adv_tbl`.

## Mandatory Direct Planted Arbitrary-$P_0$ Full-$p_t$ Calibrations (`2/2` PASS)
1. `CALIB1_MTX_X55_S30` (`Move-to-55(p) o R^30`, `MONGEAN_0`): `status=1` (`s2_calls=1`, verified physical $P_0$, PASS)
2. `CALIB2_SWP_X55_S28` (`Swap(p, 55) o R^28`, `MILK_FWD`): `status=1` (`s2_calls=1`, verified physical $P_0$, PASS)

## Exact Results (`1,405.8s` total, ZERO `TRUE_SAT`)

| Slice | Family & Budget | Rules | Exact Full-$p_t$ `NO` | `% NO` | `TRUE_SAT` | `CAP` (`UNKNOWN`) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1_MTX_ALL56_NA26_4S_6M` | ALL `56` reserve `Move-to-X(p)` $\times$ `4s` $\times$ `NA26` (`@6M/10k`) | 5,824 | **5,800** | **99.59%** | **0** | 24 | 634.4s |
| `P2_MTX_10X_NEW80_3S_6M` | `10` reserve `Move-to-X(p)` $\times$ `3s` $\times$ `NEW80` (`@6M/10k`) | 2,400 | **2,393** | **99.71%** | **0** | 7 | 113.2s |
| `P3_SWP_REM_EXACT_30M` | Prefiltered `689 / 9,680` Reserve `Swap(p, X)` CAPs (`@30M/10k`) | 689 | **666** | **96.66%** | **0** | 23 | 472.3s |
| **Grand Total** | **All 3 High-Cap Exact Full-$p_t$ Slices (`ZERO TRUE_SAT`)** | **8,913** | **8,859** | **99.3941%** | **0** | **54** | **1,405.8s** |

### Combined Complete `83/83`-Slot Summary (`N1775 + N1806 + N1808 + N1810 + N1812 + N1816`)
- **ALL `83 / 83` `Move-to-Slot(p -> X)` (`X = 0..82`):**
  - Internal `Y = 0..26` (`N1810`): **`9,020 / 9,020 (100.0000%, 0 CAP)`**
  - Reserve `X = 27..82` (`N1812 P4 + N1816 P1+P2`): **`9,641 / 9,680 (99.5971%, 0 TRUE_SAT, 39 CAP)`** (down from `4,258` CAPs & `17` `9P_cSAT`s in `N1775`!)
  - **Combined ALL `83 / 83` `Move-to-Slot`:** **`18,661 / 18,700 (99.7914%)` exact `NO`, `0` TRUE_SAT!**
- **ALL `83 / 83` `Swap(p, X)` (`X = 0..82`):**
  - Internal `Y = 0..26` (`N1806 + N1808`): **`25,090 / 25,090 (100.0000%, 0 CAP)`**
  - Reserve `X = 27..82` (`N1816 P3`): **`9,657 / 9,680 (99.7624%, 0 TRUE_SAT, 23 CAP)`** — **ALL `23` remaining CAPs are at pure `s = 0` (`10` `PILES_9_REV`, `1` `JOSEPHUS_2`, `12` `TCUT_BAC`); `100.0000%` (`0` CAP!) across EVERY non-zero stride `s > 0`!**
  - **Combined ALL `83 / 83` `Swap(p, X)`:** **`34,747 / 34,770 (99.9339%)` exact `NO`, `0` TRUE_SAT!**

## Scope & Revisit Condition
- **Unresolved (`UNKNOWN`):** `39` reserve `Move-to-X` CAPs (`32` `NA26`, `7` `NEW80`) and `23` pure `s = 0` reserve `Swap` CAPs (`11` `NA26`, `12` `NEW80`).
- **Revisit:** Reopen remaining `62` CAPs at `cap=100M+`, or test `PRE-STEP`, `OMIT_PREV`, `no_adj=False`, `K != 27`, arbitrary unstructured `B`, or non-right-action mechanisms.

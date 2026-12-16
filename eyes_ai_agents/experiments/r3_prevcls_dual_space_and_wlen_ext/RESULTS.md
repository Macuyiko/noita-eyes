# N1554: Prev-Letter-Class-Triggered Dual-Space `2-Class` XGAK — Plain `K=27`, `OMIT_PREV K=27`, & Non-Cyclic `FIX_SP0` (`33,612/33,612 = 100.0000%` NO, `0` CAP)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_prevcls_dual_space_and_wlen_ext.py` (kernel in `scratch/r3_5class_sparse_and_prevcls_space.py`).
- **Model (0% previously tested)**: All letters (`1..26`) apply the same step $U_{\text{let}}$ ($R^s$ or $R_{[1..83)}^s$); on Space (`p == 0`), the cipher inspects the immediately preceding letter `p_{t-1}` and applies $B_1$ if `p_{t-1} \in C_1` (e.g., Vowel, `a..m`, Even, `etaoin`) and $B_0$ otherwise (`p_{t-1} \in C_0`), retroactively narrowing `x_{t-1}` to $C_1$ or $C_0$. Arbitrary $P_0 \in S_{83}$, Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + E1 + W1[63:93)`, **ZERO `d=0,3,8` pinning**, `no_adj=True`, `max_wlen=12`, `cap=200k`.
- **Scope**:
  - **Part 1 (Plain `K=27`)**: `4` pre-space partitions (`VOWELS_5`, `ALPH_AM`, `EVEN`, `ETAOIN6`) $\times$ (`43` catalog $B \times \{B^{-1}, B^2, \text{REV}\} + 56$ `TOP8` ordered pairs) $\times 32$ zero-repeat strides `[26..57]` = `23,680` rules.
  - **Part 2 (`OMIT_PREV K=27`)**: dilated masks `ord=[1..28), sp=[0..2)`, `c1 U (c1+1)`, `c0 U (c0+1)`, `2` partitions (`ALPH_AM`, `VOWELS_5`) $\times$ same `B`-pairs $\times 22$ viable OMIT strides `[9..19] U [64..74]` = `8,140` rules.
  - **Part 3 (Non-Cyclic $U_{\text{let}} = \text{FIX\_SP0}$)**: `VOWELS_5` $\times 56$ `TOP8` ordered pairs $\times 32$ strides `[26..57]` = `1,792` rules.

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass — 4/4)
- `[CALIB PREV_V5  PLAIN  (M0,FO) s27]`: **`status=1`**
- `[CALIB PREV_ALPH PLAIN (FO,RV) s35]`: **`status=1`**
- `[CALIB PREV_V5  OMIT   (M0,MK) s13]`: **`status=1`**
- `[CALIB PREV_V5  FIXSP0 (M0,FO) s27]`: **`status=1`**

## Results (`103.9s` total)
| Block | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `PREV_V5_PLAIN` | 5,920 | 5,920 | 100.00% | 0 | 0 | 48.7s |
| `PREV_ALPH_PLAIN` | 5,920 | 5,920 | 100.00% | 0 | 0 | 9.5s |
| `PREV_EVEN_PLAIN` | 5,920 | 5,920 | 100.00% | 0 | 0 | 10.5s |
| `PREV_ETAO_PLAIN` | 5,920 | 5,920 | 100.00% | 0 | 0 | 8.8s |
| `PREV_ALPH_OMIT` | 4,070 | 4,070 | 100.00% | 0 | 0 | 9.8s |
| `PREV_V5_OMIT` | 4,070 | 4,070 | 100.00% | 0 | 0 | 15.5s |
| `PREV_V5_FIXSP0` | 1,792 | 1,792 | 100.00% | 0 | 0 | 1.2s |
| **Total** | **33,612** | **33,612** | **100.0000%** | **0** | **0** | **103.9s** |

## Scope & Caveats
- All **`33,612/33,612 (100.0000%)`** arbitrary-$P_0$ rules are **exact `NO`**, **`0` `SAT`**, **`0` `CAP`**.
- Double-space, `K != 27`, non-catalog $(B_0, B_1)$ pairs, `3-Class` letters combined with prev-class dual space, and other pre-space partitions remain outside scope.

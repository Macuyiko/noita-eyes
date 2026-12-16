# N1519: 3-Class `OMIT_PREV` Sparse-Punctuation (`U_punct = id`, `2,838` Rules) & `N1508` `PUNCT_7UP` `100.00%` CAP Finisher (`2,730` Rules at `cap=1.5M`)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Part 1 (`OMIT_PUNCT_ID`, 0%-tested `3-Class OMIT_PREV` Sparse-Punctuation XGAK):**
  - Letters (`[1..26]`, dilated `[1..27]`): $P \leftarrow P \circ R^s$; Space (`{0}`, dilated `{0,1}`): $P \leftarrow P \circ B$; Punctuation (`[27..27+m-1]`, dilated `[27..27+m]`): $P \leftarrow P \circ \mathrm{id}$ (with `OMIT_PREV`, even `U_punct = id` strictly preserves `lag=1 = 0`!).
  - Scope: `m in {1, 4, 6}` $\times$ all `43` catalog $B \times$ all `22` viable `OMIT_PREV` strides (`9..19, 64..74`) = `2,838` arbitrary-$P_0$ rules (Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + W1[63:93)`, `<=2` punct in `H5+gapW` & `<=1` in `privE/gapE`, `no_adj_sp=True`, `max_wlen=12`, `cap=300,000`).
- **Part 2 (`PUNCT_7UP_CAP1.5M`, `N1508` Plain `K=27` CAP Finisher):**
  - Re-runs all `2,730` rules of `N1508`'s Plain `PUNCT_7UP` slice (`7` distinct `U_punct in {R^1, R^{-s}, B^{-1}, B^2, REV, FARO_OUT, MONGEAN_0}` at `m=6` $\times$ `FLAG16` $\times$ `26` Plain strides `[29..54]`, which had `2,240 NO / 490 CAP` at `cap=150k`) with `cap = 1,500,000` (10x higher cap).
- **Script:** `r3_3class_punct_omit_and_cap_finish.py` (scratch).

## Planted Calibration (Arbitrary Random $P_0 \in S_{83}$)
- `OMIT_PUNCT_ID` (`m=6, s=19, MONGEAN_0, U_punct=id`, real `OMIT_PREV` encryption with punctuation in `privE`, `H5`, and `gapE`): **`status=1`** (`25.14s`).

## Results (`127.0s` wall time)
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `OMIT_PUNCT_ID_m01` | `OMIT_PREV`, `m=1`, `43 B × 22 s` | 946 | **946 (100.00%)** | 0 | **0** | 34.6s |
| `OMIT_PUNCT_ID_m04` | `OMIT_PREV`, `m=4`, `43 B × 22 s` | 946 | 943 (99.68%) | 0 | 3 | 12.0s |
| `OMIT_PUNCT_ID_m06` | `OMIT_PREV`, `m=6`, `43 B × 22 s` | 946 | 909 (96.09%) | 0 | 37 | 14.1s |
| `PUNCT_7UP_CAP1.5M` | Plain `K=27`, `7 U_p × FLAG16 × 26 s`, `cap=1.5M` | 2,730 | **2,730 (100.00%)** | 0 | **0** | 66.3s |
| **TOTAL** | **Parts 1 + 2** | **5,568** | **5,528 (99.28%)** | **0** | **40** | **127.0s** |

## Exact Exclusion Scope & Limitations
- **Complete `N1508` Closure:** All `490/490` `CAP`s from `N1508`'s Plain `PUNCT_7UP` slice are now **100.00% refuted** (`2,730/2,730 NO, 0 CAP`), bringing the entire `7,202`-rule Plain `3-Class` Sparse-Punctuation family of `N1508` to **`7,202/7,202 (100.00%)` exact NO, `0 CAP`**!
- **`OMIT_PREV` `U_punct=id`:** `2,798/2,838 (98.59%)` strictly refuted (`100%` at `m=1`, `99.68%` at `m=4`, `96.09%` at `m=6`).
- **UNKNOWN / Outside scope:** `40` `OMIT_PUNCT_ID` CAP rules (`3` at `m=4`, `37` at `m=6`) remain UNKNOWN; `>2` punct in `H5+gapW`, non-`id` `U_punct` under `OMIT_PREV`, and non-catalog $B$ outside scope.

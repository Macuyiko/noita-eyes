# N1504 — Word-Boundary 3-Generator & Title-Case-53 XGAK (21,870 Arbitrary-P_0 Rules)

## Summary
Tested three completely 0%-tested word-boundary 3-generator XGAK families (where the first letter after a space applies a distinct generator `U_first` and/or reads an uppercase slot block `[27..52]`, while mid-word letters apply `U_mid = R^s` and spaces apply `U_sp = B`, arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver `H5 + W1S + H1 + H6 + W1[63:93)`, `no_adj = True`, `max_wlen = 12`, `cap = 150,000`, BOTH `W1[24]` parities `lz0 in {0, 1}`) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
1. **`WB_ALT_FIRST_STRIDE` (`10,320` rules):** `U_mid = R^s`, `U_first = R^{s1}` (`s1 in {0, 1, 2, -1, 2s, -s, s±1} != s`, incl. `s1 = 0` "no rotation right after space shuffle"), `U_sp = 43 catalog B`, `s in [27..56]`.
2. **`WB_TWO_SHUF_16x16` (`7,680` rules):** `U_mid = R^s`, `U_sp = B_1`, `U_first = B_2` across all `16 × 16 = 256` ordered flagship shuffle pairs × `30` strides.
3. **`WB_TITLE_CASE_53` (`3,870` rules):** Word-initial letter reads uppercase `[27..52]`, mid-word reads lowercase `[1..26]`, space reads `{0}`, with `U_first in {R^s, B, R^0}` × `43` catalog `B` × `30` strides.

## Mandatory Planted Calibrations (Arbitrary `P_0`, 1 Per Family)
- `ALT_FIRST_s0` (`s=35, s1=0, MONGEAN_0`): **`status = 1`**.
- `TWO_SHUF_WB` (`s=40, U_sp=MONGEAN_0, U_first=FARO_OUT`): **`status = 1`**.
- `TITLE_CASE_53` (`s=31, U_first=R^31, MILK_FWD`): **`status = 1`**.

## Results
| Slice | Rules | `NO` (Exact) | `SAT` | `CAP` | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: |
| `WB_ALT_FIRST_STRIDE` | `10,320` | **`10,320` (`100.00%`)** | **`0`** | **`0`** | `38.1s` |
| `WB_TWO_SHUF_16x16` | `7,680` | **`7,680` (`100.00%`)** | **`0`** | **`0`** | `3.3s` |
| `WB_TITLE_CASE_53` | `3,870` | **`3,870` (`100.00%`)** | **`0`** | **`0`** | `1.7s` |
| **Total (`N1504`)** | **`21,870`** | **`21,870` (`100.00%`)** | **`0`** | **`0`** | **`43.1s`** |

## Exact Scope & Conclusion
- **100.00% complete exact exclusion (`0 CAP, 0 SAT`)** of all `21,870` arbitrary-`P_0` Word-Boundary 3-Generator and Title-Case-53 rules (`Plain K=27/53, no_adj=True, max_wlen=12, s in [27..56]`).
- Script: `scratch/r3_word_boundary_3gen.py`.

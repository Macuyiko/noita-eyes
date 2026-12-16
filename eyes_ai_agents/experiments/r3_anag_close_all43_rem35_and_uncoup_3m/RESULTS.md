# `100.0000%` Zero-CAP Closure of ALL `43/43` Catalog `B`s (`ALPH/EVEN/ETAO/FIN8V`) & ALL `4` Uncoupled `TOP8` Modes (`992` `(s0,s1)` Pairs) in E1-Anagram-Sound `3-Class` XGAK (`N1748`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Model & Solver:** Commuting `3-Class` XGAK ($U_0 = R^{s_0}, U_1 = R^{s_1}, U_{\text{sp}} = B$), arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), Exact Prime-83 Multiset-Anagram Union at `privW` & `d=4..7`, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`.
  - **Part 1 (`cap=3,000,000`, `7.5x` `N1596`):** Remaining `35` catalog `B`s (`CAT43 \ TOP8`) across `ALPH`, `EVEN`, `ETAO` (`6` rels $\times 28$ strides = `5,880` each) and `FIN8V` (`K=29`, `6` rels $\times 26$ strides = `5,460`). Combined with `N1743`, closes **ALL `43/43` catalog `B`s across ALL `8` `3-Class` modes (`57,276/57,276 = 100.0000%`, `0` CAP)**.
  - **Part 2 (`cap=2,500,000`, `6.25x` `N1596`/`N1597`):** Uncoupled `TOP8` (`8` `B`s $\times$ all `992 = 32 x 31` ordered distinct zero-repeat stride pairs `(s0, s1)` with $s_0, s_1 \in [27..58], s_0 \neq s_1$) across ALL `4` `K=27` partitions (`V5`, `ALPH`, `EVEN`, `ETAO` = `7,936` rules each).

## Calibration (Recovery Check)
2/2 direct planted arbitrary-$P_0$ anagrammed calibrations PASSED (`status=1`):
- `CALIB1 ALPH REM35 REV`: `status=1`
- `CALIB2 ETAO UNCOUP 28,35`: `status=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ANAG_ALPH_REM35_3M` | 5,880 | 5,880 | **100.00%** | 0 | 0 | 333.0s |
| `ANAG_EVEN_REM35_3M` | 5,880 | 5,880 | **100.00%** | 0 | 0 | 219.3s |
| `ANAG_ETAO_REM35_3M` | 5,880 | 5,880 | **100.00%** | 0 | 0 | 295.1s |
| `ANAG_FIN8V_REM35_3M` | 5,460 | 5,460 | **100.00%** | 0 | 0 | 374.9s |
| `ANAG_UNCOUP_V5_2.5M` | 7,936 | 7,936 | **100.00%** | 0 | 0 | 309.8s |
| `ANAG_UNCOUP_ALPH_2.5M` | 7,936 | 7,936 | **100.00%** | 0 | 0 | 443.0s |
| `ANAG_UNCOUP_EVEN_2.5M` | 7,936 | 7,936 | **100.00%** | 0 | 0 | 372.8s |
| `ANAG_UNCOUP_ETAO_2.5M` | 7,936 | 7,936 | **100.00%** | 0 | 0 | 686.5s |
| **Grand Total** | **54,844** | **54,844** | **100.0000%** | **0** | **0** | **3,076.0s** |

## Scope & Limitations
- Together with `N1743`, achieves **`89,020 / 89,020 (100.0000%)` exact `NO`, `0` SAT, `0` CAP** across ALL `43/43` catalog `B`s on ALL `8` bracketed E1-anagram-sound `3-Class` modes (`V5`, `SP26`, `ASCII-32`, `PRE_V5`, `ALPH`, `EVEN`, `ETAO`, `FIN8V`) AND ALL `4` uncoupled `TOP8` `K=27` modes (`992` `(s0, s1)` pairs each).
- Unbracketed `d=0,3,8` on non-`FLAGSHIP16` `B`s, uncoupled `NON-TOP8` `B`s, `max_adj_sp >= 2`, `max_wlen > 12`, and arbitrary unstructured `B` remain open.

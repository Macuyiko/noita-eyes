# N1500 — Programmer Cut-Shuffle (R^c o B_0, B_0 o R^c), C++ std::reverse(a,b), Solitaire Triple-Cut, and 2-Stage Catalog Compositions (358,716 Arbitrary-P_0 Rules)

## Summary
Tested four completely 0%-tested programmer/deck-idiomatic `B` families in 2-Class XGAK (`{letter -> R^s, space -> B}`, arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver `H5 + W1S + H1 + H6`, `max_wlen = 12`, `use_e1 = True`, `cap = 150k/200k`) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
1. **Programmer idioms `U_1 = R^s o B_0` (`emit; rotate(s); if(p==0) B_0()`) & `U_1 = B_0 o R^s` (`emit; if(p==0) B_0(); rotate(s)`)** on `OMIT_PREV K=27` (`22` viable strides) AND Double-Space `no_adj = False` `Plain K=27` (`26` strides).
2. **`CUT_SHUF` (`5,251` unique non-cyclic `R^c o B_0` & `B_0 o R^c` across all `43` catalog `B_0` and `c in 1..82`)** on `Plain K=27` across **ALL `26` mathematically possible strides `s in [29..54]`** (`N1338` exact bound -> implies all `82` strides!).
3. **`STD_REVERSE` (ALL `3,403` C++ `std::reverse(P+a, P+b)` substring reversals, `0 <= a < b <= 83`, `b-a >= 2`)** on `Plain K=27` across all `26` strides.
4. **`TRIPLE_CUT` (ALL `3,321` Solitaire-style 3-way cuts `[0..a)[a..b)[b..83) -> [b..83)[a..b)[0..a)`)** on `Plain K=27` across all `26` strides.
5. **`COMP2_CAT` (`1,663` unique non-cyclic 2-stage compositions `B_1 o B_2` & `B^3` of the `43` catalog shuffles)** on `Plain K=27` across all `26` strides.

## Mandatory Planted Calibrations (Arbitrary `P_0`, 1 Per Family)
- `CUT_SHUF (R^35 o MONGEAN_0, s=35)`: **`status = 1`** (`1,060` nodes).
- `STD_REV (rev(10,60), s=40)`: **`status = 1`** (`131` nodes).
- `TRIPLE_CUT (tcut(20,55), s=31)`: **`status = 1`** (`2,608` nodes).
- `COMP2_CAT (FARO_OUT o MONGEAN_0, s=44)`: **`status = 1`** (`102` nodes).

## Results
| Slice | Unique `B` | Rules | `NO` (Exact) | `SAT` | `CAP` | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `PROG_RSB_BRS_OMIT_K27` (`no_adj=T`, `22 s`) | `86/s` | `1,892` | **`1,892` (`100.0000%`)** | **`0`** | **`0`** | `27.6s` |
| `PROG_RSB_BRS_DS_PLAIN_K27` (`no_adj=F`, `26 s`) | `86/s` | `2,236` | **`2,236` (`100.0000%`)** | **`0`** | **`0`** | `5.6s` |
| `CUT_SHUF_PLAIN_ALL26S` (`R^c o B_0`, `B_0 o R^c`) | `5,251` | `136,526` | **`136,526` (`100.0000%`)** | **`0`** | **`0`** | `69.3s` |
| `STD_REVERSE_PLAIN_ALL26S` (`std::reverse(a,b)`) | `3,403` | `88,478` | **`88,478` (`100.0000%`)** | **`0`** | **`0`** | `9.3s` |
| `TRIPLE_CUT_PLAIN_ALL26S` (Solitaire triple-cut) | `3,321` | `86,346` | **`86,346` (`100.0000%`)** | **`0`** | **`0`** | `11.2s` |
| `COMP2_CAT_PLAIN_ALL26S` (`B_1 o B_2`, `B^3`) | `1,663` | `43,238` | **`43,238` (`100.0000%`)** | **`0`** | **`0`** | `22.0s` |
| **Total (`N1500`)** | **`13,638`** | **`358,716`** | **`358,716` (`100.0000%`)** | **`0`** | **`0`** | **`145.2s`** |

## Exact Scope & Conclusion
- **100.0000% complete exact exclusion (`0 CAP, 0 SAT`)** of all `358,716` arbitrary-`P_0` rules across all four families (and, by `N1338`'s all-`83!`-`B` stride theorem, across **all `82` strides `s in 1..82`** for `Plain K=27, no_adj=True, max_wlen=12`, equivalent to `1,118,316` `(B, s)` pairs).
- Script: `scratch/r3_cut_compose_rev_triplecut.py`.

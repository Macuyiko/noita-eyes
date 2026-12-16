# N1498 — Independent Cluster-3 (W2+W3+E3) Sweeps (Non-Cyclic U_0/B, Spaced M_a Alphabets, Commuting 3-Class XGAK) + Cluster-1 Follow-Up

## Summary
Evaluated three families on **Cluster-3 (`W2[6:35)`, `W3[6:40)`, `E3[6:41)`, with exact `W3/E3` fixed point `81 -> 81`)**, 100% independent of Cluster-1 (`W1/E1/E2`), on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), followed by a Cluster-1 lookahead follow-up (`cap = 20,000,000`) on all `59` Cluster-3 SAT witnesses:
1. **`C3_NONRS_43x42`:** All `43 × 42 = 1,806` non-cyclic catalog `(U_0, B)` pairs (`Plain K=27` & `OMIT_PREV K=27`, `3,612` rules), `no_adj=True, max_wlen=12, cap=200k`.
2. **`C3_MA40_CAT43_PLAIN_K27`:** Spaced non-contiguous alphabets `slot(p) = (a*p) % 83` (`a = 2..41 × 43 B = 1,164` unique non-cyclic `B'` × `22` viable strides `9..19, 64..74` = `25,608` rules, `Plain K=27`).
3. **`C3_COMM3C`:** Commuting 3-Class XGAK `{ClassA -> R^{s0}, ClassB -> R^{s1}, Space -> B}` across 5 partitions (`ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6`, `ETAOINSHR9`, `VOWELS_5`) × `TOP8` flagship `B` × `7` relations (`s1 in {0, 2s, -s, s±1, s±2}`) × `22` `s0` = `6,160` rules (`max_sp=2` in `div2/div3/divE`, `max_wlen=12, cap=200k`), with full 83-entry permutation deduplication.

## Mandatory Planted Calibration
- Planted arbitrary-`P_6` Cluster-3 `ALPH_HALVES` commuting 3-Class (`s0=35, s1=70, MONGEAN_0`, planted `W3/E3` fixed point `fp=28`): **`status = 1` (100% recovered)**.

## Results
| Slice | Rules | `NO` (Exact) | `C3 SAT` | `CAP` (`200k`) | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: |
| `C3_NONRS_43x42_PLAIN_K27` | `1,806` | **`1,806` (`100.00%`)** | `0` | `0` | `80.64s` |
| `C3_NONRS_43x42_OMIT_K27` | `1,806` | **`1,806` (`100.00%`)** | `0` | `0` | `372.68s` |
| `C3_MA40_CAT43_PLAIN_K27` | `25,608` | **`25,608` (`100.00%`)** | `0` | `0` | `979.01s` |
| `C3_COMM3C_ALPH_HALVES` | `1,232` | `154` | `15` | `1,063` | `195.49s` |
| `C3_COMM3C_EVEN_ODD` | `1,232` | `154` | `16` | `1,062` | `196.29s` |
| `C3_COMM3C_ETAOIN6` | `1,232` | `154` | `8` | `1,070` | `189.53s` |
| `C3_COMM3C_ETAOINSHR9` | `1,232` | `154` | `8` | `1,070` | `200.33s` |
| `C3_COMM3C_VOWELS_5` | `1,232` | `154` | `12` | `1,066` | `183.08s` |
| **Cluster-3 Total** | **`35,380`** | **`29,990`** | **`59`** | **`5,331`** | **`2,397.09s`** |

### Independent Cluster-1 Follow-Up on All `59` Cluster-3 SAT Witnesses (`cap = 20M`, then `250M` on the 4 caps)
- **`ALPH_HALVES` (`15` C3-SAT):** **`15/15 NO`**, `0 SAT`, `0 CAP` (`FARO_IN, s0=65, s1=-s` refuted at `cap=250M` in `116.0s`).
- **`EVEN_ODD` (`16` C3-SAT):** **`16/16 NO`**, `0 SAT`, `0 CAP` (`PILES_4_FWD, s0=16, s1=-s` refuted at `cap=250M` in `79.5s`).
- **`ETAOIN6` (`8` C3-SAT):** **`8/8 NO`**, `0 SAT`, `0 CAP`.
- **`ETAOINSHR9` (`8` C3-SAT):** **`8/8 NO`**, `0 SAT`, `0 CAP` (`FARO_IN, s0=17/18, s1=2s` refuted at `cap=250M` in `52.1s`/`68.5s`).
- **`VOWELS_5` (`12` C3-SAT):** **`12/12 NO`**, `0 SAT`, `0 CAP`.
- **Follow-Up Total:** **`59 / 59` (`100.00%`) strictly refuted (`NO`)**, **`0` joint C1+C3 `SAT`**, **`0` `CAP`**.

## Exact Scope & Conclusion
- **Exact Cluster-3-only exclusions (`0 CAP`):** All `3,612` catalog non-cyclic `(U_0, B)` pairs (`Plain` & `OMIT_PREV K=27`) and all `25,608` spaced-alphabet `M_a` (`a=2..41`) Plain `K=27` rules (`no_adj=T, max_wlen=12`), independently replicating `N1333` and `N1339` on a completely disjoint panel cluster (`W2/W3/E3`).
- **Commuting 3-Class (`6,160` rules):** `770` refuted on Cluster-3 alone; **ALL `59 / 59` (`100.00%`)** Cluster-3 SAT witnesses are strictly refuted on Cluster-1 (`0` joint SAT, `0 CAP`). The `5,331` Cluster-3 `CAP` rules remain `UNKNOWN`, not excluded.
- Scripts: `scratch/r3_c3_3class_nonvowel_and_nonrs.py` and `scratch/n1344_c1_followup.py`.

# Exhaustive All-`6,806` Uncoupled `(s_c, s_v)` Commuting 3-Class XGAK Sweep on Remaining `8` Flagship `B` (`VOWELS_5`) & Top `4` Flagship `B` (`Finnish 8-Vowel`, `81,672` Rules)

- **Ledger ID:** `N1319`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_commuting_3class_all6806_partitions.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-1 solver `run_3gen_batch`, full 4-map `H5+W1S+H1+H6` strict 1-to-1 distinctness + `W1[63:93)` replay, `vr<=3, cr<=5`, `maxw=12`, `300k` cap).

## Scope & Planted Calibration

Completes 100% exhaustive all-`6,806` uncoupled distinct `(s_c, s_v)` pairs (`s_c != s_v`, including `0`) across:
1. **Remaining `8` flagship `B`s on English `VOWELS_5` (`K=27`, `54,448` rules)** — combining with `N1311` to cover **all `16` flagship `B`s × all `6,806` uncoupled `(s_c, s_v)` pairs (`108,896` rules total: `108,780 NO` = `99.89%`, `0 SAT`, `116 CAP`)**.
2. **Top `4` flagship `B`s on Finnish 8-Vowel `V_FIN = {a,e,i,o,u,y,ä,ö}` (`K=29`, `27,224` rules)**.

- Planted uncoupled Finnish 8-Vowel (`s_c=13`, `s_v=47`, `K=29`, `MONGEAN_0`, arbitrary random $P_0 \in S_{83}$): **`status=1`, `nodes=19,290`, `leaves=2,446`** (`PASS`).

## Results

| Part / `B` | Pairs `(s_c, s_v)` | `NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `V5 FARO_IN_INV` | 6,806 | **6,806** | 0 | **0** | 201.88s |
| `V5 MILK_INV` | 6,806 | 6,801 | 0 | 5 | 94.62s |
| `V5 REV_HALF0` | 6,806 | 6,733 | 0 | 73 | 60.27s |
| `V5 REV_BOTH_HALF` | 6,806 | **6,806** | 0 | **0** | 35.73s |
| `V5 PILES_2_REV` | 6,806 | **6,806** | 0 | **0** | 113.55s |
| `V5 PILES_4_FWD` | 6,806 | **6,806** | 0 | **0** | 135.68s |
| `V5 MUL_5` | 6,806 | **6,806** | 0 | **0** | 115.03s |
| `V5 JOSEPHUS_2` | 6,806 | **6,806** | 0 | **0** | 101.37s |
| **Part 1 Subtotal (`V5` Next-8 `B`)** | **54,448** | **54,370** (`99.86%`) | **0** | **78** | **858.13s** |
| `FIN MONGEAN_0` | 6,806 | 5,131 | 0 | 1,675 | 203.84s |
| `FIN FARO_OUT` | 6,806 | 6,609 | 0 | 197 | 189.91s |
| `FIN REV` | 6,806 | **6,806** | 0 | **0** | 54.03s |
| `FIN PILES_3_FWD` | 6,806 | 5,714 | 0 | 1,092 | 212.97s |
| **Part 2 Subtotal (`FINNISH-8V`)** | **27,224** | **24,260** (`89.11%`) | **0** | **2,964** | **660.75s** |
| **Total** | **81,672** | **78,630** | **0** | **3,042** | **1,518.88s** |

## Scope & Revisit Condition

- **Scope:** Arbitrary-$P_0$ Cluster-1 Plain commuting 3-Class XGAK across all `6,806` uncoupled `(s_c, s_v)` pairs (`s_c != s_v`) for remaining `8` flagship `B`s (`VOWELS_5`, `K=27`) and Top `4` flagship `B`s (`Finnish 8-Vowel`, `K=29`), `vr<=3, cr<=5`, `maxw=12`, `300k` cap.
- **Revisit condition:** Reopen for the `3,042` CAP rules, `OMIT_PREV` commuting 3-Class, remaining `27` catalog `B`, or unknown arbitrary $B \in S_{83}$.

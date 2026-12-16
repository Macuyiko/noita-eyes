# N1550: `3-Phase` Cyclic-Space `2-Class` XGAK (`100.00%` NO) & `Delayed-by-1` `3-Class` XGAK (`94.6–98.9%` NO; `15,236` arb-$P_0$ rules)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_delayed1_3class_and_3phase_space.py`.
- **Models (0% previously tested)**:
  1. **Part 1 — `3-Phase` (Period-3) Cyclic-Space `2-Class` XGAK** (Plain `K=27` & `OMIT_PREV K=27`, arbitrary $P_0 \in S_{83}$, Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`, `cap=200k`):
     - Space $k$ applies $B_{k \bmod 3}$ (`phase <- (phase + 1) % 3`), while letters apply $R^s$ (exploiting the fact that `W1S` has `6` spaces $\equiv 0 \pmod 3$, so period-3 space shuffles stay exactly in phase across `W1S`!).
     - Scope: `3PH_POWERS_43B` (`43` catalog $B \times 3$ triples `(B,B^2,B^3), (B,B^{-1},id), (B,B^2,B^{-1}) \times 32s [26..57]` = `4,128`), `3PH_TOP6_TRIPS` (`120` distinct ordered triples from `TOP6` $\times 32s$ = `3,840`), `3PH_OMIT_43B` (`43 B \times 2$ triples $\times 22$ viable OMIT strides `[9..19] U [64..74]` = `1,892`) = **`9,860`** rules.
  2. **Part 2 — `Delayed-by-1` `3-Class` XGAK** (Plain `K=27`, arbitrary $P_0 \in S_{83}$, bracketed `d=0,3,8`, `max_wlen=12`, `cap=500k`):
     - Emit $c_t = P_t[p_t]$, then step $P_{t+1} = P_t \circ U(\text{class}(p_{t-1}))$ (delayed by 1 character!).
     - Scope: `4` partitions (`VOWELS_5`, `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6`) $\times$ `TOP8` flagship $B \times 6$ natural `(s0, s1)` relations $\times 28$ base strides (`[29..54] U {27, 56}`) = **`5,376`** rules.

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass — 4/4)
- `[CALIB 3PH PLAIN (M0,FO,RV) s27]`: **`status=1`**
- `[CALIB 3PH OMIT (FO,FO2,FO3)s13]`: **`status=1`**
- `[CALIB DEL1 3C V5 M0  s35/70   ]`: **`status=1`**
- `[CALIB DEL1 3C V5 FO  s35/70   ]`: **`status=1`**

## Results (`261.8s` total)
| Block | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `3PH_POWERS_43B` | 4,128 | 4,128 | 100.00% | 0 | 0 | 21.0s |
| `3PH_TOP6_TRIPS` | 3,840 | 3,840 | 100.00% | 0 | 0 | 1.3s |
| `3PH_OMIT_43B` | 1,892 | 1,892 | 100.00% | 0 | 0 | 1.1s |
| `DEL1_3C_V5` | 1,344 | 1,329 | 98.88% | 0 | 15 | 77.3s |
| `DEL1_3C_ALPH` | 1,344 | 1,318 | 98.07% | 0 | 26 | 52.5s |
| `DEL1_3C_EVEN` | 1,344 | 1,308 | 97.32% | 0 | 36 | 53.0s |
| `DEL1_3C_ETAO` | 1,344 | 1,272 | 94.64% | 0 | 72 | 55.6s |
| **Total** | **15,236** | **15,087** | **99.02%** | **0** | **149** | **261.8s** |

## Scope & Caveats
- All **`9,860/9,860 (100.00%)`** `3-Phase` cyclic-space `2-Class` rules (Plain & `OMIT_PREV`) are exact `NO`, `0` CAP.
- **`5,227/5,376 (97.23%)`** `Delayed-by-1` `3-Class` rules are exact `NO`, `0` SAT; **`149` `CAP`** rules (concentrated on involution `B` such as `REV`/`REV_HALF0`) remain strictly **`UNKNOWN`**.
- Unbracketed `d=0,3,8`, non-catalog `B`, period $\ge 4$ cyclic spaces, uncoupled `(s0, s1)`, and arbitrary partitions remain outside scope.

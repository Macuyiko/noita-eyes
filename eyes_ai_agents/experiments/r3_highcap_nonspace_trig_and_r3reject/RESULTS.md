# N1593 — `100.00%` Closure of All `N1551` Unbracketed Non-Space-Trigger `2-Class XGAK` (`15,936/15,936`, `0` CAP at `3M`) & `99.93%` Closure of Petri `R3` Reject-and-Step-Again (`7,047/7,052`, `5` CAP at `9M`; Total `22,983/22,988 = 99.9782%` NO)

## Scope & Recovery Check
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), **arbitrary `P_0 in S_83`**, Plain `K=27`:
  - **Part 1 (`12x` cap = `3,000,000` vs `N1551`'s `250k`):** Completely unbracketed Non-Space-Trigger `2-Class XGAK` (zero `d=0,3,8` pinning, adjacent triggers allowed, `32` zero-repeat strides `[26..57]`).
  - **Part 2 (`6x` cap = `9,000,000` vs `N1540`'s `1.5M`):** Petri `R3` Reject-and-Step-Again (`RS02 R3`, `max_col=3`, `no_adj=True`, `max_wlen=12`, all `43` catalog `B` x all `82` strides `[1..82]`).
- **Calibrations (`3/3` PASS):** `CALIB1 SINGLE 'e' TRIG FO = 1`, `CALIB R3 EXTRA_RS (cols=4/4) = 1`, `CALIB R3 EXTRA_B (cols=4/4) = 1`.

## Results (`1722.3s`)
| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `SINGLE26_TOP8_3M` | All `26` single letters `'a'..'z'` x `TOP8 B` x `32s` | `6,656` | `6,656` | `100.00%` | `0` | `0` | `194.8s` |
| `ETAOIN_REM35B_3M` | `6` letters `{e,t,a,o,i,n}` x rem `35` catalog `B` x `32s` | `6,720` | `6,720` | `100.00%` | `0` | `0` | `224.5s` |
| `SP_PLUS_ETAOIN_3M` | `6` 2-slot `{sp, ch}` triggers x `TOP8 B` x `32s` | `1,536` | `1,536` | `100.00%` | `0` | `0` | `197.3s` |
| `PAIRS_VOW_TOP_3M` | `4` 2-letter pairs `{et,ea,eo,ta}` x `TOP8 B` x `32s` | `1,024` | `1,024` | `100.00%` | `0` | `0` | `123.5s` |
| `R3_EXTRA_RS_9M` | All `43` catalog `B` x all `82` strides (`cap=9M`) | `3,526` | `3,524` | `99.94%` | `0` | `2` | `401.4s` |
| `R3_EXTRA_B_9M` | All `43` catalog `B` x all `82` strides (`cap=9M`) | `3,526` | `3,523` | `99.91%` | `0` | `3` | `489.9s` |
| **Total** | | **`22,988`** | **`22,983`** | **`99.9782%`** | **`0`** | **`5`** | **`1722.3s`** |

## Key Takeaway & Scope Boundary
- **100.0000% closure (`15,936/15,936`, `0` CAP)** of ALL 4 `N1551` unbracketed Non-Space-Trigger `2-Class` groups (closing ALL `7,434` `N1551` CAPs!).
- **99.93% closure (`7,047/7,052`, `5` CAP)** of Petri `R3` Reject-and-Step-Again across all `43 B x 82` strides (closing `607/612 = 99.18%` of all `N1540` CAPs!).
- **Boundaries:** `5` `R3_EXTRA` `CAP` rules remain `UNKNOWN`; `max_col>3`, higher-cardinality (`>=3`-slot) non-space triggers, `K!=27`, non-catalog `B`, and arbitrary unstructured `B` remain outside scope.

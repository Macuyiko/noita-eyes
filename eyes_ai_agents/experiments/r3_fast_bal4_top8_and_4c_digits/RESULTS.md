# N1583 — Expanded `TOP8` Balanced `4-Class` XGAK (`3,606/8,064` NO) & First-Ever `4-Class {Consonants(21), Vowels(5), Space(1), Digits(10)}` (`K=37`: `336/480 = 70.00%` NO)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`, `cap=1.5M`, upgraded with `d=0` Space pre-intersection in `privW`/`privE`, `e1_h5[4..7]` narrowing, and Space-first branching (`cls = 3 - st_br[d]`).
  - **Part 1 — Expanded Balanced `4-Class` across all `TOP8 B` (`1,344` rules each across `6` natural `(s0, s1, s2)` triples x `28s [29..54]U{27,56}`):** `THIRDS`, `QWERTY3`, `MOD3`, `VOW_COM`, `FREQ3`, `PHON3` (`8,064` rules, doubling `N1536`'s `TOP4`).
  - **Part 2 — User Request #4 `4-Class {Consonants(21), Vowels(5), Space(1), Digits(10)}` (`K=37`):** `Space={0}->B`, `Consonants->R^{s0}`, `Vowels->R^{s1}`, `Digits=[27..36]->R^{s2}` (`<=1` digit in `H5+gapW`, `<=1` digit in `privE`, `TOP8 B x 6 triples x 10 zero-repeat K=37 strides [37..46]` = `480` rules).
- **Calibrations (`2/2` PASS):**
  - `[CALIB1 BAL4_THIRDS FO     ]`: `status=1`
  - `[CALIB2 4C_DIGITS_V5 M0    ]`: `status=1` (planted with real digits in `privE` and `H5`)

## Results (`1,321.3s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `BAL4_THIRDS_T8` | 1,344 | 796 | 59.23% | 0 | 548 | 188.0s |
| `BAL4_QWERTY3_T8` | 1,344 | 462 | 34.38% | 0 | 882 | 197.9s |
| `BAL4_MOD3_T8` | 1,344 | 878 | 65.33% | 0 | 466 | 154.3s |
| `BAL4_VOW_COM_T8` | 1,344 | 383 | 28.50% | 0 | 961 | 182.2s |
| `BAL4_FREQ3_T8` | 1,344 | 515 | 38.32% | 0 | 829 | 235.6s |
| `BAL4_PHON3_T8` | 1,344 | 572 | 42.56% | 0 | 772 | 227.2s |
| `4C_V5_DIGITS_K37_T8` | 480 | 336 | 70.00% | 0 | 144 | 83.9s |
| **TOTAL** | **8,544** | **3,942** | **46.1376%** | **0** | **4,602** | **1,321.3s** |

## Takeaways & Scope Boundaries
- First-ever `4-Class {Consonants, Vowels, Space, Digits}` (`K=37`) yields `336/480` (`70.00%`) exact `NO`, `0` SAT (`144` CAP); expanded `TOP8` balanced `4-Class` yields `3,606/8,064` (`44.72%`) exact `NO`, `0` SAT at `1.5M` cap.
- `4,602` CAP rules remain `UNKNOWN`; higher caps, `>=2` digits in `H5+gapW`, unbracketed `d=0,3,8`, uncoupled `(s0,s1,s2)`, and arbitrary unstructured `B` remain outside scope.

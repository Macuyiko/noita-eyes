# N1513: Independent Cluster-3 (`W2 + W3 + E3`, `fp 81 -> 81`) Evaluation of All 16 `!isalpha(ch)` Multi-Slot Trigger, ASCII Uppercase, & Case-52 Layouts (`20,640` Arbitrary-$P_6$ Rules)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** 100% Cluster-1-free independent Cluster-3 (`W2[6:12)`, `W3[6:17)`, `E3[6:18)`, triple-locked `iso2/iso3/isoE` length 23, exact `M_3E` fixed point `81 -> 81` pre-filter) across arbitrary $P_6 \in S_{83}$, `max_adj_trig=2`, `max_wlen=12`, `max_trig=(3, 4, 4)` in `(div2, div3, divE)`, `cap=200,000`.
- **Layouts (identical to `N1510`):** `TRIG_BEFORE_m{2,3,4,5,6,8}`, `TRIG_AFTER_m{2,3,4,5,6,8}`, `ASCII_PUNCT6`, `ASCII_PUNCT10`, `CASE52_SP1`, `CASE52_PUNCT4` $\times$ all 43 catalog $B \times 30$ strides $s \in [27..56]$ = `20,640` rules.
- **Script:** `r3_c3_nonalpha_cap_killer.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_6 \in S_{83}$, Adjacent Triggers + Fixed Point)
All 3 planted arbitrary-$P_6$ Cluster-3 calibrations passed before the sweep:
- `C3 TRIG_BEFORE_m6` (`fp=59`): `status=1` (`11.69s`, incl. JIT)
- `C3 ASCII_PUNCT6` (`fp=73`): `status=1` (`0.47s`)
- `C3 CASE52_PUNCT4` (`fp=2`): `status=1` (`0.40s`)

## Results (`2,846.1s` wall time) & Joint Cluster-1 Cross-Check
| Layout | Rules | C3 Exact NO | C3-SAT (Local) | C3 CAP | Time |
|---|---:|---:|---:|---:|---:|
| `TRIG_BEFORE_m02` | 1,290 | 1,289 (99.92%) | 1 (`PILES_5_INV, 44` $\to$ **C1=0**) | 0 | 223.1s |
| `TRIG_AFTER_m02` | 1,290 | **1,290 (100.00%)** | 0 | **0** | 236.2s |
| `TRIG_BEFORE_m03` | 1,290 | 1,116 (86.51%) | 1 (`PILES_5_INV, 44` $\to$ **C1=0**) | 173 | 325.3s |
| `TRIG_AFTER_m03` | 1,290 | 1,065 (82.56%) | 1 (`JOSEPHUS_2, 30` $\to$ **C1=0**) | 224 | 306.5s |
| `TRIG_BEFORE_m04` | 1,290 | 549 (42.56%) | 5 | 736 | 248.8s |
| `TRIG_AFTER_m04` | 1,290 | 496 (38.45%) | 4 | 790 | 236.2s |
| `TRIG_BEFORE_m05` | 1,290 | 246 (19.07%) | 17 | 1,027 | 192.9s |
| `TRIG_AFTER_m05` | 1,290 | 249 (19.30%) | 10 | 1,031 | 194.2s |
| `TRIG_BEFORE_m06` | 1,290 | 203 (15.74%) | 26 | 1,061 | 160.6s |
| `TRIG_AFTER_m06` | 1,290 | 200 (15.50%) | 15 | 1,075 | 150.3s |
| `TRIG_BEFORE_m08` | 1,290 | 180 (13.95%) | 49 | 1,061 | 127.7s |
| `TRIG_AFTER_m08` | 1,290 | 180 (13.95%) | 39 | 1,071 | 122.0s |
| `ASCII_PUNCT6` | 1,290 | 179 (13.88%) | 10 | 1,101 | 125.8s |
| `ASCII_PUNCT10` | 1,290 | 123 (9.53%) | 68 | 1,099 | 109.2s |
| `CASE52_SP1` | 1,290 | 120 (9.30%) | 1,166 | 4 | 24.8s |
| `CASE52_PUNCT4` | 1,290 | 120 (9.30%) | 1,168 | 2 | 62.5s |
| **TOTAL (Cluster-3)** | **20,640** | **7,605 (36.85%)** | **2,580** | **10,455** | **2,846.1s** |

- **Joint C1 + C3 Highlights:**
  - All 3 `m=2,3` local C3-SAT witnesses (`TB_m2 PILES_5_INV s=44`, `TB_m3 PILES_5_INV s=44`, `TA_m3 JOSEPHUS_2 s=30`) were explicitly verified **`C1 = 0`** (strictly refuted by Cluster-1 at `cap=2M`).
  - Therefore **`TRIG_BEFORE_m02`** (`1,290/1,290`) and **`TRIG_AFTER_m02`** (`1,290/1,290`) are now **100.00% jointly refuted (0 SAT, 0 CAP)** across Cluster-1 + Cluster-3 (closing all `22` `m=2` CAPs from `N1510`)!
  - `TRIG_BEFORE_m03` and `TRIG_AFTER_m03` jump from ~50–55% (Cluster-1) to **86.51%** and **82.56%** exact NO on Cluster-3 alone (0 joint SAT).
  - Across all 20,640 rules, `N1510` Cluster-1 had `0 SAT` globally (every single local C3-SAT is either refuted `NO` or `CAP` on Cluster-1; zero joint C1+C3 SAT).

## Exact Exclusion Scope & Limitations
- **Excluded (Cluster-3, arbitrary $P_6 \in S_{83}$):** 7,605/20,640 rules (plus joint 100.00% exclusion of all 2,580 `m=2` rules with `N1510`).
- **UNKNOWN / Outside scope:** The `10,455` C3-CAP rules and `2,577` unverified `m>=4`/ASCII/CASE52 local C3-SAT rules (where `CASE52` covers `52/83 = 63%` of the deck so Cluster-3 alone is under-constrained) remain UNKNOWN unless also refuted in `N1510`; `max_trig > (3,4,4)` in `div2/div3/divE`, `max_adj_trig > 2`, and non-catalog $B$ are outside scope.

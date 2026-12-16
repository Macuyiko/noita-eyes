# N1522: Double-Space Core `cap=3M` Finisher (`99.9905%` Total) & `OMIT_PREV` `K=27` Sweep Across All `9,963` `swap(a,b)`, `std::reverse(a,b)`, and Solitaire Triple-Cut $B$ (`219,186` Arbitrary-$P_0$ Rules — `100.0000%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Part 1 (`N1499` Double-Space Core `40 CAP` Finisher at `cap = 3,000,000`):**
  - Re-tested all small-stride slices covering all `40` CAPs from `N1499` (`no_adj=False`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$, `cap = 3,000,000`):
    - `DS_PLAIN_K37` at $s \in \{1, 2, 81, 82\} \times 43 B = 172$ rules (covering `N1499`'s 2 CAPs).
    - `DS_OMIT_K27` at $s \in \{1..5, 78..82\} \times 43 B = 430$ rules (covering `N1499`'s 38 CAPs).
- **Part 2 (`OMIT_REV_SWAP_TCUT`, 0%-tested `OMIT_PREV K=27` across all `9,963` unique non-cyclic $B$):**
  - All `3,403` arbitrary single swaps $\operatorname{swap}(a, b)$ ($0 \le a < b < 83$)
  - All `3,403` C++ `std::reverse(a, b)` sub-range reversals ($0 \le a < b \le 83, b-a \ge 2$)
  - All `3,321` Solitaire triple-cuts `P[b:] + P[a:b] + P[:a]` ($1 \le a < b < 83$)
  - Deduplicated to `9,963` unique non-cyclic $B \times$ all `22` viable `OMIT_PREV K=27` strides (`9..19, 64..74`) = `219,186` arbitrary-$P_0$ rules (Cluster-1 exact 4-map solver, `no_adj=True`, `max_wlen=12`, `cap=150,000`).
- **Script:** `r3_omit_rev_swap_tcut_and_ds_finish.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$, `OMIT_PREV`)
All 3 planted arbitrary-$P_0$ `OMIT_PREV` calibrations passed before Part 2:
- `STD_REV_10_50` (`s=14`): `status=1`
- `SWAP_0_27` (`s=19`): `status=1`
- `TCUT_20_60` (`s=19`): `status=1`

## Results
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `DS_PLAIN_K37_s1..2` | `43 B × {1,2,81,82}`, `cap=3M` | 172 | **172 (100.00%)** | 0 | **0** | 34.3s |
| `DS_OMIT_K27_s1..5` | `43 B × {1..5,78..82}`, `cap=3M` | 430 | **429 (99.77%)** | 0 | 1 | 12.3s |
| `OMIT_REV_SWAP_TCUT` | `9,963 B × 22` `OMIT_PREV` strides | 219,186 | **219,186 (100.0000%)** | 0 | **0** | 196.2s |

## Exact Exclusion Scope & Limitations
- **Double-Space Core (`N1499` + `N1522`):** `DS_PLAIN_K27` (`3,526/3,526`), `DS_PLAIN_K37` (`3,526/3,526`), and `DS_OMIT_K27` (`3,525/3,526`, `1 CAP`) reach **`10,577/10,578 (99.9905%)` exact NO, `0 SAT`, `1 CAP`**!
- **`OMIT_REV_SWAP_TCUT`:** All `219,186/219,186 (100.0000%)` `OMIT_PREV K=27` rules across all `swap(a,b)`, `std::reverse(a,b)`, and Solitaire triple-cuts are strictly excluded with `0 CAP` for arbitrary $P_0 \in S_{83}$.
- **UNKNOWN / Outside scope:** `1` remaining `DS_OMIT_K27` CAP rule; `OMIT_PREV` strides outside the 22 lag-viable values, `K>27`, `no_adj=False` on `OMIT_REV_SWAP_TCUT`, and unstructured $B \in S_{83}$ outside scope.

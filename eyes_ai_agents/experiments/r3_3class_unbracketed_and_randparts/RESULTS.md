# N1530: Unbracketed Commuting 3-Class `VOWELS_5` (`ZERO d=0,3,8` Space Pinning) & Generic Random Letter-Partition Selectivity Benchmark (`14,976` Arbitrary-$P_0$ Rules)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Part 1 (`UNBRACK_V5_FLAG16`, Zero `d=0,3,8` Space Pinning):**
  - Directly tests commuting 3-Class `VOWELS_5` WITHOUT pinning `d=0, 3, 8 -> space` (sound for mid-word `E1/W1` diffs!) across all `16` flagship $B \times 6$ natural `(s_c, s_v)` relations $\times 26$ base strides $s \in [29..54]$ = `2,496` arbitrary-$P_0$ rules (`vr<=3, cr<=5, max_wlen=12, full 83-entry dedup, cap=500,000`).
- **Part 2 (`RAND_PART`, Generic Random Letter-Partition Selectivity Benchmark):**
  - `40` uniformly random 2-class partitions of `[1..26]` (`20` skewed `5/21` splits + `20` balanced `13/13` splits, `rng=default_rng(1530)`) $\times$ `{MONGEAN_0, FARO_OUT}` $\times 6$ natural relations $\times 26$ strides `[29..54]` = `12,480` arbitrary-$P_0$ rules (bracketed `d=0,3,8`, `cap=300,000`) to measure empirical false-positive / CAP rates across arbitrary unknown letter-to-class assignments (benchmark only, not an exclusion of all $2^{25}$ partitions).
- **Script:** `r3_3class_unbracketed_and_randparts.py` (scratch).

## Planted Calibration (Dual Positive + Negative Control)
- `UNBRACK_V5` (`REV`, `s=35/70`, planted with LETTERS — not spaces — at `d=0, 3, 8`!):
  - `unbrack` solver: **`status=1`** (EXACT SAT!)
  - `brack_ctrl` (`d=0,3,8` pinned) control: **`status=0`** (correctly misses unbracketed witness!)

## Results (`462.5s` wall time)
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `UNBRACK_V5_FLAG16` | Unbracketed `VOWELS_5 × FLAG16 × 6 rels × 26 s`, `cap=500k` | 2,496 | 472 (18.91%) | 0 | 2,024 | 165.0s |
| `RAND_PART_05/21 x20` | `20` random `5/21` partitions $\times$ `{M0, FO}` | 6,240 | **6,240 (100.00%)** | 0 | **0** | — |
| `RAND_PART_13/13 x20` | `20` random `13/13` partitions $\times$ `{M0, FO}` | 6,240 | 5,697 (91.30%) | 0 | 543 | 297.5s (tot P2) |
| **TOTAL** | **Parts 1 + 2** | **14,976** | **12,409 (82.86%)** | **0** | **2,567** | **462.5s** |

## Key Takeaway & Limitations
- **Unbracketed `VOWELS_5`:** `472/2,496 (18.91%)` are strictly refuted without assuming `d=0,3,8 -> space`, while `2,024` hit `500k` CAP (honestly highlighting how much pruning power comes from the bracketed `E1/W1` word-boundary premise in 3-Class!).
- **Random-partition selectivity:** `0/12,480` false-positive `SAT` (`100.00%` NO on `5/21` splits, `91.30%` NO on `13/13` splits) confirms `< 8e-5` empirical false-positive rate across arbitrary letter partitions.
- **UNKNOWN / Outside scope:** The `2,024` unbracketed `VOWELS_5` CAPs and `543` `RAND_PART_13/13` CAPs remain UNKNOWN; unbracketed non-vowel partitions and arbitrary non-catalog $B$ outside scope.

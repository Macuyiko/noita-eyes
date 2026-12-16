# Experiment Results: Universal Algebraic Obstruction Theorem Round 14A — Full Symmetric Johnson Pair Group `S_11` on `55` Unordered Pairs (`|G| = 39,916,800`, Exact `S3_TRANS = 0`!)

**Ledger ID:** `N1823`
**Script:** `r3_universal_groups_round14_s11_55_and_s7wr2_49.py` (Part 1 `S_11` on `55` pairs completed 100.00% through all `56/56` conjugacy reps; Part 2 `S_7 wr S_2` moved to upgraded Min-Bucket `csr2` Round 14B)
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model-Conditional Basis:** Conditional **ONLY** on exact constant-bijection Cluster-1 maps (`H5`, `W1S`, `H1`, `H6`). Zero assumptions on `K`, class count, readout window, prose formatting, headers, stutters, or arbitrary outer conjugation $S \in S_{83}$.

## Analytical Conjugacy-Class & Planted Controls (`3/3` PASS)

| Control | Degree | `|G|` | Conj Reps | `S1` | `S2` | `S3_TRANS` | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| `CALIB1_S4wr2_deg16` | `16` | `1,152` | `20` | `583` | `24` | `24` | **PASS** (planted recovered) |
| `CHK_S4wr2_ANALYTIC` vs `BFS` | `16` | `1,152` | `20` | `9,437` | `0` | `0` | **PASS** (bit-for-bit match) |
| `CHK_S5p_ANALYTIC` vs `BFS` | `10` | `120` | `7` | `340` | `0` | `0` | **PASS** (bit-for-bit match) |

## Exact Cluster-1 Result: Full Symmetric Johnson Pair Group `S_11` on `55` Unordered Pairs

| Group | Degree | `|G|` | 4-Tuple Space `|G|^4` | Conj Reps | CSR2 Entries | `S1` | `S2` | `S3_TRANS` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`S_11` on `55` unordered pairs $C(11, 2)$** | `55` | **`39,916,800`** | **`2.54e30`** | **`56 / 56`** | `2,077,125,120` | `727,246,506` | `21,183` | **`0`** | `10,565.82s` |

### Batch Progression (`56 / 56` Conjugacy Classes Complete)
- `reps  7/56`: `S1 =  22,718,604, S2 =  3,994, S3 = 0` (`1,318.8s`)
- `reps 14/56`: `S1 =  58,684,476, S2 =  7,721, S3 = 0` (`2,776.8s`)
- `reps 21/56`: `S1 = 113,555,160, S2 = 13,243, S3 = 0` (`4,409.9s`)
- `reps 28/56`: `S1 = 163,927,565, S2 = 18,063, S3 = 0` (`5,250.8s`)
- `reps 35/56`: `S1 = 222,131,889, S2 = 20,031, S3 = 0` (`6,229.0s`)
- `reps 42/56`: `S1 = 350,491,889, S2 = 21,183, S3 = 0` (`8,365.3s`)
- `reps 49/56`: `S1 = 486,239,405, S2 = 21,183, S3 = 0` (`10,465.4s`)
- `reps 56/56`: `S1 = 727,246,506, S2 = 21,183, S3 = 0` (`10,565.8s`)

## Milestone Completed
- Extends the full symmetric Johnson unordered-pair universal obstruction to **`S_11` on `55` pairs (`|G| = 39,916,800`, `2.54e30` 4-tuples)** — closing **ALL symmetric & alternating Johnson pair groups `S_5..S_{11}` (`deg 10, 15, 21, 28, 36, 45, 55`)**!
- **Scope Caveat:** Conditional strictly on exact constant-bijection Cluster-1 maps (`H5`, `W1S`, `H1`, `H6`). Does not exclude non-constant/drifting window maps, non-bijective mechanisms, or remaining higher-order primitive groups (`S_7 wr S_2(49)`, `2^6:Sp(6,2)`, `S_{12}/S_{13}` pairs, `M_24`, `AGL(5,2)`, `ASL/AGL(4,3)`).

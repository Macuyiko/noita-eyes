# N1055: Complete 9-Panel Isomorph Cluster, Triangle-Composition, and Indel-Timeline Map

Sole canonical corpus: `data/corpus.json` (`1,036` full / `1,027` body cells; zero-based, header-inclusive, half-open intervals; retrospective descriptive/structural analysis of exposed data; zero cipher, alphabet-cap, language, or plaintext claims). Independent auditor `check.py` (without importing `run.py`) verifies all 45 panel pairs on `data/corpus.json` and all 32 `N770` controls, every Cluster-1 and Cluster-2 triangle composition, and the `W4[67]` indel junction (`AuditSHA256=91f944f911b7d4dce0e3f8e9b39f1c82841f1dcddbce0c87f5807ae96730c6a0`).

## Part A: Complete 9×9 Panel-Pair Maximal Deranged Isomorph Matrix (`start >= 1`)

```text
      E1  W1  E2  W2  E3  W3  E4  W4  E5
 E1:   3   3   5   1   2   1   1   1   1
 W1:   .   6   7   1   2   1   1   1   1
 E2:   .   .   6   1   2   1   1   1   1
 W2:   .   .   .   1   2   2   2   2   1
 E3:   .   .   .   .   1   1   3   3   3
 W3:   .   .   .   .   .   1   1   1   1
 E4:   .   .   .   .   .   .   1   7   5
 W4:   .   .   .   .   .   .   .   1   6
 E5:   .   .   .   .   .   .   .   .   1
```

- **100% of all `11` distinct diagonals with `R >= 4` (all `11` have `R >= 5`!) lie strictly inside Cluster 1 (`{E1, W1, E2}`: `7` diagonals) and Cluster 2 (`{E4, W4, E5}`: `4` diagonals):**
  - `cluster1`: actual `max_R = 7`, `7` diagonals with `R >= 5` vs. 32 `N770` controls `max_R` in `[1, 4]` (`0/32 >= 7`, `0` with `R >= 5`).
  - `cluster2` (excl. anchored `E4/W4 d=3`): actual `max_R = 6`, `3` diagonals with `R >= 5` vs. controls `[1, 2]` (`0/32 >= 6`, `0` with `R >= 5`).
  - `middle` (`{W2, E3, W3}`): actual `max_R = 2` (`0` diagonals `>= 4`), matching controls `[1, 2]` (`18/32 >= 2`).
  - `cross_cluster`: actual `max_R = 3` (`0` diagonals `>= 4`, strictly on `E3` vs. `{E4, W4, E5}`, which also share `[1:10)` opening) vs. controls `[1, 2]`.

## Part B: Cluster 2 (`E4, W4, E5`) Commutative Triangle & `W4[67]` Single-Cell Indel Junction

1. **Exact late 3-way commutative triangle (`L = 30, D = 25, R = 5`):**
   - `E4[68:98) <-> W4[71:101) <-> E5[69:99)` satisfies shift sum `(+3) + (-2) = (+1)`: all three pairwise maps are valid deranged bijections and commute identically on every cell (`(W4->E5) o (E4->W4) == (E4->E5)`).
   - Beyond `98/101/99`, `E4` and `W4` remain locked for 4 more cells (`E4[98:102) ~ W4[101:105)`) while `E5` diverges at `E5[99]`.
2. **Continuous 66-cell `W4 / E5` alignment split by ONE single inserted cell `W4[67] = 21`:**
   - Before `W4[67]`: **`W4[34:67) ~ E5[33:66)`** (`shift -1`, `L = 33, D = 27, R = 6`).
   - At `W4[67] = 21`: `W4` has **1 extra cell**; `E5` has **`0` gap** (`E5[65]` immediately precedes `E5[66]`).
   - Immediately after `W4[67]`: **`W4[68:101) ~ E5[66:99)`** (`shift -2`, `L = 33, D = 28, R = 5`).
   - **Critical cipher-step observation:** Across the `9` domain labels shared by `W4[34:67)` and `W4[68:101)`, **`0 / 9` edges agree** (`agreeing_edges = 0`). Under any right-update or state-conjugate interpretation where `W4[67]` is a single extra step, that single step displaced all `9/9` observed shared labels (`0` fixed points), inconsistent with a tiny-support swap fixing most of the 83 symbols.
3. **Coincident `E4 / W4` shift jump at the exact same `W4[67]` boundary:**
   - `E4[46:65) ~ W4[48:67)` is a valid deranged bijection (`shift +2`, `L = 19`, ending right before `W4[67]`), while after `W4[67]` `E4[68:102) ~ W4[71:105)` resumes at **`shift +3`**, consistent with `E4[49:90) ~ E5[50:91)` remaining at `shift +1` (`(+2) + (-1) = +1` before `W4[67]`, `(+3) + (-2) = +1` after `W4[67]`).

## Part C: Cluster 1 (`E1, W1, E2`) Four-Copy (+ Partial 5th Copy) Block

- `{W1[34:57), W1[64:87), E2[39:62), E2[74:97)}` (`L = 23, D = 18, R = 5`) forms a **complete 4-copy deranged equivalence block**: all `6/6` pairwise maps are valid deranged bijections (`shifts +30, +5, +40, -25, +10, +35`) and all `4/4` triangles commute identically on all 23 cells.
- Right extensions: `W1` self-repeat extends `+7` cells (`W1[33:63)~W1[63:93)`, `L = 30`); `E2` self-repeat extends `+9` cells (`E2[39:71)~E2[74:106)`, `L = 32`).
- `E1[34:50)` (`16` cells) forms a 5th partial copy: deranged-valid (`R = 3`) against `W1_late`, `E2_early`, `E2_late`, and stutter-valid (`10` fixed points, `3` moved pairs) against `W1_early`.

## Part D: Per-Panel Coverage Timeline (`E1..E5`)

| Panel | Body len | Literal prefix | Literal re-sync | `R >= 5` iso | Union covered | Last covered pos (tail len) |
|---|---:|---:|---:|---:|---:|---|
| `E1` | `98` | `24` | `17` | `21` | `45` (`45.9%`) | `49` (`49`-cell tail) |
| `W1` | `102` | `24` | `17` | `64` | `88` (`86.3%`) | `92` (`10`-cell tail) |
| `E2` | `117` | `24` | `0` | `72` | `96` (`82.1%`) | `105` (`12`-cell tail) |
| `W2` | `101` | `5` | `0` | `0` | `5` (`5.0%`) | `5` |
| `E3` | `136` | `9` | `0` | `0` | `9` (`6.6%`) | `9` |
| `W3` | `123` | `5` | `0` | `0` | `5` (`4.1%`) | `5` |
| `E4` | `118` | `20` | `9` | `34` | `63` (`53.4%`) | `101` (`17`-cell tail) |
| `W4` | `119` | `20` | `0` | `70` | `90` (`75.6%`) | `104` (`15`-cell tail) |
| `E5` | `113` | `20` | `9` | `66` | `92` (`81.4%`) | `98` (`15`-cell tail) |

## Verification & Scope
- Commands:
  - `uv run --no-project python -B experiments/cluster_isomorph_map/run.py`
  - `uv run --no-project python -B experiments/cluster_isomorph_map/check.py`
- `ResultSHA256=116aa556dfa2c42738f9c097503d0d1250412e68f7eb2cac9a372b985fdd929d`
- `AuditSHA256=91f944f911b7d4dce0e3f8e9b39f1c82841f1dcddbce0c87f5807ae96730c6a0`
- Descriptive structural map only; no plaintext equality, key, language, or cipher mechanism is established by alignment consistency alone.

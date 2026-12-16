# Universal Algebraic Obstruction Theorem Round 7B — Final Semilinear `PGammaL(2, 81) = 0` & First Non-Zero Symmetric Threshold `S_10 = 42` on Cluster-1 (`N1795`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model-Conditional Basis:** Conditional **ONLY** on the four exact constant-bijection Cluster-1 maps (`H5 = W1[29:57) <-> E2[34:62)`, `W1S = W1[33:66) <-> W1[63:96)`, `H1 = E2[39:71) <-> E2[74:106)`, `H6 = W1[60:87) <-> E2[70:97)`). Invariant under arbitrary unknown outer substitution $S \in S_{83}$, with **ZERO** assumptions on alphabet size $K$, class count, readout window, formatting, headers, or stutters.
- **Solver:** Fast `uint8` exact conjugacy-BFS + `O(1)` Stabilizer-Coset CSR 4-map solver (`r3_universal_groups_round7b_pgammal281_and_s10.py`, exact $\mathbb{F}_{81} = \mathbb{F}_3[x]/(x^4 + x + 2)$).
- **Mandatory Direct Planted Transitive Control (`1/1` PASS):**
  - `CALIB_S10_TR` (`S_10`, `deg 10`, `|G|=3,628,800`, `42` conj classes): `S1 = 16`, `S2 = 16`, **`S3_TRANS = 16`** (`21.92s`).

## Results

| Group | Degree | `|G|` | Conj Classes | `S1` (`W1S+H6`) | `S2` (`+H1`) | `S3_TRANS` (`+H5`) | Wall Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`PGammaL(2, 81)`** (exact $\mathbb{F}_{81}$) | 82 | 2,125,440 | 44 | 9,532,163 | **0** | **0** | 105.95s |
| **Full Symmetric `S_10`** | 10 | 3,628,800 | 42 | 66,017,192 | 11,216 | **42** | 1,676.60s |

## Conclusions (Model-Conditional)
1. **Complete Semilinear Projective Closure (`ALL 10/10` `PGammaL(2, q)` for EVERY composite prime power $q \le 83$):** `PGammaL(2, 81)` (`|G| = 2,125,440`) gives exact **`0`** (`S2 = 0, S3_TRANS = 0`), completing `PGammaL(2, q)` for all $q \in \{4, 8, 9, 16, 25, 27, 32, 49, 64, 81\}$ alongside `N1781` and `N1790`.
2. **Exact Combinatorial Threshold on Cluster-1 (`S_2..S_9 = 0`, `S_10 = 42`):** Full symmetric `S_10` (`deg 10`, `|G| = 3,628,800`) is the **lowest degree** symmetric group admitting non-zero transitive 4-map colorings on Cluster-1 alone (`42` exact witnesses across `S1 = 66.02M`, `S2 = 11,216`). **A Cluster-1 witness proves Cluster-1 compatibility only** — these `42` `S_10` witnesses MUST be extracted and audited for Independent Cluster-2 (`H3, E4E5_MID, E4E5_LATE`) transfer, block-size balance, and random-4-map control baseline before drawing any structural inference.

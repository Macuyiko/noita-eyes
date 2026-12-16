# Experiment Results: Universal Algebraic Obstruction Theorem Round 13 (`int64`-Offset CSR2 Breaking the 49.45M Barrier: `A_11` on 55 Pairs & Full Semilinear Projective Plane `PGammaL(3, 8)`!)

**Ledger ID:** `N1820`
**Script:** `r3_universal_groups_round13_a11_55_and_pgammal38_49m.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model-Conditional Basis:** Conditional **ONLY** on exact constant-bijection Cluster-1 maps (`H5`, `W1S`, `H1`, `H6`). Zero assumptions on `K`, class count, readout window, prose formatting, headers, stutters, or arbitrary outer conjugation $S \in S_{83}$.
**Engine Upgrade:** Fused single-pass `uint8` 2-edge Stabilizer-Coset CSR 4-map solver upgraded to `int64` CSR2 offsets (`build_stab_csr2_i64` / `solve_group_fused_i64`), breaking the `2.14B` `int32` entry cap to handle `3.46B+` CSR2 entries seamlessly in RAM.

## Sanity & Exact Equivalence Controls (`2/2` PASS)

| Control | Degree | `|G|` | Conj Reps | `S1` | `S2` | `S3_TRANS` | Time | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `CALIB1_A6_pairs_i64` | `15` | `360` | `7` | `18` | `18` | `18` | `7.62s` | **PASS** (planted recovered) |
| `CHK_G2_2_deg63_i64` | `63` | `12,096` | `16` | `50,042` | `0` | `0` | `0.17s` | **PASS** (exact match to `N1817`) |

## Exact Cluster-1 Results (`2/2` Crown-Jewel Mega-Groups = EXACT `0` in `3,236.2s`!)

| Group | Degree | `|G|` | 4-Tuple Space `|G|^4` | Conj Reps | CSR2 Entries | `S1` | `S2` | `S3_TRANS` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`A_11` on `55` unordered pairs** | `55` | `19,958,400` | `1.59e29` | `31` | `1,038,562,560` | `195,793,570` | `2,882` | **`0`** | `1,243.78s` |
| **`PGammaL(3, 8) = PSL(3, 8).3` on $PG(2, 8)$** | `73` | **`49,448,448`** | **`5.98e30`** | `40` | **`3,462,746,112`** | `325,458,662` | **`0`** | **`0`** | `1,875.57s` |

## Milestone Completed
- **NEW ALL-TIME ORDER RECORD:** `|G| = 49,448,448` (`5.98 x 10^30` 4-tuples, `> 2.1x` the previous `N1817` `AGammaL(3, 4)` record of `23.22M`)!
- **COMPLETES 100.00% OF ALL SEMILINEAR PROJECTIVE PLANES $P\Gamma L(3, q)$ OF DEGREE $\le 83$** ($q \in \{2, 3, 4, 5, 7, 8\}$; all linear $PGL(3, q)$ and semilinear $P\Gamma L(3, q)$ actions on $PG(2, q)$)!
- Extends Johnson unordered-pair obstruction to `A_11` (`deg 55`).
- **Scope Caveat:** Conditional strictly on exact constant-bijection Cluster-1 maps (`H5`, `W1S`, `H1`, `H6`). Does not exclude non-constant/drifting window maps, non-bijective mechanisms, or remaining higher-order primitive groups (`S_11(55)`, `S_7 wr S_2(49)`, `2^6:Sp(6,2)`, `M_24`, `AGL(5,2)`, `ASL/AGL(4,3)`).

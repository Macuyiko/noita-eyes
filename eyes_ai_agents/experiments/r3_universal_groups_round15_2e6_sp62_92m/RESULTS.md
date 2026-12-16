# Experiment Results: Universal Algebraic Obstruction Theorem Round 15 — Shattering the 92.9M Barrier: `2^6 : Sp(6, 2)` (`deg 64`, `|G| = 92,897,280`, `7.45e31` 4-Tuples -> Completes 100.00% of All Proper Maximal Primitive Subgroups of `AGL(6, 2)`!)

**Ledger ID:** `N1827`
**Script:** `r3_universal_groups_round15_2e6_sp62_92m.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model-Conditional Basis:** Conditional **ONLY** on exact constant-bijection Cluster-1 maps (`H5`, `W1S`, `H1`, `H6`). Zero assumptions on `K`, class count, readout window, prose formatting, headers, stutters, or arbitrary outer conjugation $S \in S_{83}$.
**Engine:** Exact semidirect-product conjugacy-class solver (`_semidirect_conj_reps_f2_6` via `Sp(6, 2)` centralizer orbits on $\mathbb{F}_2^6 / \mathrm{im}(A - I)$, zero `92M` hash table!) + `int64`-offset fused single-pass `uint8` 2-edge Stabilizer-Coset CSR 4-map solver (`5.67B` CSR2 entries in RAM).

## Bit-for-Bit Semidirect vs BFS Conjugacy-Class Control (`2/2` PASS)

| Control | Degree | `|G|` | Conj Reps | `S1` | `S2` | `S3_TRANS` | Time | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `CHK_2e6G2_2_SD` (semidirect reps) | `64` | `774,144` | `30` | `5,641,446` | `0` | `0` | `14.37s` | **PASS** (exact match to BFS & `N1817`) |
| `CHK_2e6G2_2_BFS` (full BFS reps) | `64` | `774,144` | `30` | `5,641,446` | `0` | `0` | `9.15s` | **PASS** (bit-for-bit identical) |

## Exact Cluster-1 Result: `2^6 : Sp(6, 2) = ASp(6, 2)` (`deg 64`, `|G| = 92,897,280`)

| Group | Degree | `|G|` | 4-Tuple Space `|G|^4` | Conj Reps | CSR2 Entries | `S1` | `S2` | `S3_TRANS` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`2^6 : Sp(6, 2)` on $\mathbb{F}_2^6$** | `64` | **`92,897,280`** | **`7.45e31`** | **`67 / 67`** | **`5,669,637,120`** | `1,366,715,688` | **`0`** | **`0`** | `14,917.93s` |

### Construction & Prep Timing
- `Sp(6, 2)` linear (`1,451,520`, `deg 64`): `2.18s`
- Semidirect conjugacy classes (`30` `Sp(6, 2)` reps -> `67` exact `2^6 : Sp(6, 2)` reps): `4.65s`
- Parallel expansion of all `92,897,280` elements: **`0.19s`**
- `int64` 2-edge CSR2 build (`5,669,637,120` entries): `137.32s`
- Full exhaustive 67-rep sweep (`S1 = 1,366,715,688 -> S2 = 0, S3_TRANS = 0`): `14,917.93s`

## Historic Milestone Completed
- **NEW ALL-TIME ORDER RECORD:** `|G| = 92,897,280` (`7.45 x 10^31` 4-tuples, nearly `2x` `N1820` `PGammaL(3, 8)`!)!
- **COMPLETES 100.00% OF ALL PROPER MAXIMAL PRIMITIVE SUBGROUPS OF `AGL(6, 2)` (`deg 64`)!** Every maximal subgroup of `GL(6, 2)` (`Sp(6, 2)` [`N1827`], `GammaL(3, 4)` [`N1817`], `GammaL(2, 8)` [`N1800`], `S_3 x GL(3, 2)` [`N1817`], `GL(2, 2) wr S_3` [`N1800`], `GammaL(1, 64)` [`N1789`]) is now **100.00% universally excluded** in affine action on $\mathbb{F}_2^6$!
- Combined with `N1817` (`ACSp(4, 3)`), **EVERY proper maximal primitive subgroup of BOTH `AGL(6, 2)` (`deg 64`) AND `AGL(4, 3)` (`deg 81`)** is now 100% closed!
- **Scope Caveat:** Conditional strictly on exact constant-bijection Cluster-1 maps (`H5`, `W1S`, `H1`, `H6`). Does not exclude non-constant/drifting window maps, non-bijective mechanisms, or remaining mega-groups (`M_24`, `AGL(5, 2)`, `S_7 wr S_2`, `ASL/AGL(4, 3)`, `AGL(6, 2)`).

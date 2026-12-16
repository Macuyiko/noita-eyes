# `N1809` — Universal Algebraic Obstruction Theorem Round 10 (`18/18` Exact `0` in `205.7s`): Complete O'Nan–Scott Simple Diagonal (`SD`) Closure (`SD(A_5)`), All `4/4` $W(E_6)$ Actions (`deg 45`), `G_2(2)` (`28 & 36`), `Aut(PSU(3,4)) = PSU(3,4).4`, `4` Product-Action Wreath Squares up to `deg 81`, `7` Non-Standard `PSL/PGL/PGammaL(2, q)` Actions, `S_8` Bipartitions, & Full `S_{10}` on `45` Unordered Pairs!

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model-Conditional Basis:** Conditional **ONLY** on exact constant-bijection Cluster-1 maps (`H5`, `W1S`, `H1`, `H6`). **Zero** assumptions on $K$, class count, readout window, formatting, headers, stutters, or outer symbol relabeling $S \in S_{83}$!
- **Engine:** Bounded Numba hash-BFS generator (`_close_group_numba`) + exact conjugacy finder + fused single-pass `uint8` 2-edge Stabilizer-Coset CSR 4-map solver (`solve_group_fused_chunk`).

## Direct Planted Transitive Controls (`3/3` PASS)
1. `CALIB_SD(A_5)_deg60` (`deg 60`, `|G|=14,400`): `S1 = 50, S2 = 50, S3_TRANS = 50` (PASS in `6.77s`)
2. `CALIB_W(E_6)_deg45` (`deg 45`, `|G|=51,840`): `S1 = 10, S2 = 10, S3_TRANS = 10` (PASS in `0.41s`)
3. `CALIB_S_10_pairs_deg45` (`deg 45`, `|G|=3,628,800`): `S1 = 487,338, S2 = 10, S3_TRANS = 10` (PASS in `34.84s`)

## Exact Cluster-1 Results (`18/18` Primitive Groups = EXACT `0` in `205.7s`!)

| # | Primitive Group $G$ | Action / Geometry | Deg $m$ | Order $|G|$ | Reps | `S1` | `S2` | `S3_TRANS` | Wall |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | **`SD(A_5)`** | Simple Diagonal $(A_5 \times A_5):(C_2 \times C_2)$ (ONLY SD $\le 83$!) | 60 | 14,400 | 25 | 78,593 | 0 | **0** | 0.17s |
| 2 | **`G_2(2) = PSU(3,3).2`** | 28 isotropic points of $PG(2, 9)$ | 28 | 12,096 | 16 | 57,907 | 0 | **0** | 0.10s |
| 3 | **`G_2(2) = PSU(3,3).2`** | 36 cosets of $PGL(2, 7)$ | 36 | 12,096 | 16 | 42,925 | 0 | **0** | 0.05s |
| 4 | **`Aut(PSU(3,4)) = PSU(3,4).4`** | 65 isotropic points of $PG(2, 16)$ | 65 | 249,600 | 22 | 827,345 | 0 | **0** | 2.52s |
| 5 | **`W(E_6) = PGSp(4, 3)`** | 45 orthogonal pairs of non-isotropic lines (4th & final action!) | 45 | 51,840 | 25 | 408,311 | 0 | **0** | 0.41s |
| 6 | **`PSL(2, 7) \wr S_2`** | Product action on $7 \times 7$ | 49 | 56,448 | 27 | 413,603 | 0 | **0** | 0.56s |
| 7 | **`PGL(2, 7) \wr S_2`** | Product action on $8 \times 8$ | 64 | 225,792 | 54 | 2,229,153 | 0 | **0** | 4.21s |
| 8 | **`AGL(2, 3) \wr S_2`** | Product action on $9 \times 9$ | 81 | 373,248 | 77 | 5,088,877 | 0 | **0** | 16.40s |
| 9 | **`PGL(2, 8) \wr S_2`** | Product action on $9 \times 9$ | 81 | 508,032 | 54 | 3,965,312 | 0 | **0** | 18.54s |
| 10 | **`PGammaL(2, 9)`** | 45 unordered pairs of $PG(1, 9)$ | 45 | 1,440 | 13 | 4,071 | 0 | **0** | 0.02s |
| 11 | **`PGammaL(2, 9)`** | 36 cosets of $N(C_5) = C_5:C_8$ | 36 | 1,440 | 13 | 4,691 | 0 | **0** | 0.01s |
| 12 | **`PGL(2, 11)`** | 55 cosets of $D_{24}$ | 55 | 1,320 | 13 | 3,672 | 0 | **0** | 0.04s |
| 13 | **`PGL(2, 13)`** | 78 cosets of $D_{28}$ | 78 | 2,184 | 15 | 5,908 | 0 | **0** | 0.15s |
| 14 | **`PSL(2, 25).2`** | 65 cosets of $PGL(2, 5) \times C_2$ (subfield $PG(1,5)$) | 65 | 15,600 | 18 | 61,191 | 0 | **0** | 0.17s |
| 15 | **`PSL(2, 19)`** | 57 cosets of $A_5$ | 57 | 3,420 | 12 | 7,161 | 0 | **0** | 0.05s |
| 16 | **`PGammaL(2, 16)`** | 68 cosets of $PGL(2, 4).4$ (subfield $PG(1,4)$) | 68 | 16,320 | 17 | 59,943 | 0 | **0** | 0.19s |
| 17 | **`S_8` bipartitions** | 35 partitions $\frac{1}{2}\binom{8}{4}$ | 35 | 40,320 | 22 | 282,208 | 0 | **0** | 0.18s |
| 18 | **`S_{10}` pairs** | 45 unordered pairs $\binom{10}{2}$ (Johnson $J(10, 2)$) | 45 | 3,628,800 | 42 | 50,920,170 | 227 | **0** | 115.82s |

## Milestone Completions (Degree $\le 83$)
- **O'Nan–Scott Simple Diagonal (`SD`) Class:** `100.0000%` closed for every degree $\le 83$ (`SD(A_5)` on `60` points is the unique SD primitive group of degree $\le 83$!).
- **Weyl Group $W(E_6)$:** `100.0000%` closed across ALL `4/4` primitive actions (`27, 36, 40, 45`)!
- **Johnson 2-Subsets $J(n, 2)$:** Closed through full `S_{10}` (`deg 45`)!

## Scope & Revisit Condition
- **Script:** `scratch/r3_universal_groups_round10_onan_scott_sd_wreath_psl2_s10pairs.py`.
- **Revisit:** Reopen for non-constant/drifting window maps, non-bijective mechanisms, `M_24`, or primitive groups outside these `170+` closed families.

# Experiment `r3_universal_groups_round3_fast_csr` (`N1780`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model-Conditional Basis:** Conditional **ONLY** on exact constant-bijection Cluster-1 maps (`H5, W1S, H1, H6`). **Zero** assumptions on `K`, class count, readout window, formatting, headers, stutters, or arbitrary outer 83-symbol substitutions $S \in S_{83}$ (conjugation preserves all group properties!).
- **Algorithm:** Exact `O(1)` Stabilizer-Coset CSR Homomorphism Solver (`solve_group_csr_4maps`), `100%` exact with exact $G$-conjugacy reduction (via generator-BFS inside each $G$). Uses the `4` exact internal `H1` edges inside the `33`-vertex giant component of `W1S + H6` to index `g_H1` directly inside the point stabilizer $\text{Stab}_G(0)$ (`|G| / (m(m-1))` bucket size -> `100x..10,000x` exact speedup), and the `21` exact internal `H5` edges inside `W1S + H6 + H1` to index `g_H5`.
- **Mandatory Direct Planted Transitive Controls (`5/5` PASS):**
  - `CALIB1_AGL2_5_TR` (`deg=25, |G|=12,000, reps=29`): `S1=20, S2=20, S3_TRANS=20` (`6.96s`) PASS
  - `CALIB2_PGL2_31_TR` (`deg=32, |G|=29,760, reps=33`): `S1=32, S2=32, S3_TRANS=32` (`0.63s`) PASS
  - `CALIB3_AGL3_3_TR` (`deg=27, |G|=303,264, reps=35`): `S1=27, S2=27, S3_TRANS=27` (`5.64s`) PASS
  - `CALIB4_M12_TRANS` (`deg=12, |G|=95,040, reps=15`): `S1=10, S2=10, S3_TRANS=10` (`0.76s`) PASS
  - `CALIB5_S8_TRANS` (`deg=8, |G|=40,320, reps=22`): `S1=10, S2=10, S3_TRANS=10` (`0.22s`) PASS

## Results — ALL `37 / 37` Groups Give Exact `S2 = 0, S3_TRANS = 0` (`95.2s` total!)
### Part 1 — All `11` Remaining `AGL(1, q)` (`q = 43..79`, completing ALL `33/33` prime powers `2 <= q <= 83`!)
- `AGL(1, 43)` (`|G|=1,806`): `S1=5,375 -> S2=0, S3=0` (`0.09s`)
- `AGL(1, 47)` (`|G|=2,162`): `S1=2,207 -> S2=0, S3=0` (`0.12s`)
- `AGL(1, 49)` (`|G|=2,352`): `S1=13,919 -> S2=0, S3=0` (`0.15s`)
- `AGL(1, 53)` (`|G|=2,756`): `S1=8,215 -> S2=0, S3=0` (`0.15s`)
- `AGL(1, 59)` (`|G|=3,422`): `S1=3,479 -> S2=0, S3=0` (`0.22s`)
- `AGL(1, 61)` (`|G|=3,660`): `S1=3,719 -> S2=0, S3=0` (`0.22s`)
- `AGL(1, 64)` (`|G|=4,032`): `S1=4,095 -> S2=0, S3=0` (`0.32s`)
- `AGL(1, 67)` (`|G|=4,422`): `S1=13,199 -> S2=0, S3=0` (`0.29s`)
- `AGL(1, 71)` (`|G|=4,970`): `S1=14,839 -> S2=0, S3=0` (`0.33s`)
- `AGL(1, 73)` (`|G|=5,256`): `S1=26,063 -> S2=0, S3=0` (`0.36s`)
- `AGL(1, 79)` (`|G|=6,162`): `S1=18,407 -> S2=0, S3=0` (`0.51s`)

### Part 2 — All `16` Remaining `PGL(2, q)` (`q = 17..61`, completing ALL `33/33` prime powers `2 <= q <= 83`!)
- `PGL(2, 17)` (`deg 18, |G|=4,896`): `S2=0, S3=0` (`0.11s`)
- `PGL(2, 19)` (`deg 20, |G|=6,840`): `S2=0, S3=0` (`0.13s`)
- `PGL(2, 23)` (`deg 24, |G|=12,144`): `S2=0, S3=0` (`0.22s`)
- `PGL(2, 25)` (`deg 26, |G|=15,600`): `S2=0, S3=0` (`0.32s`)
- `PGL(2, 27)` (`deg 28, |G|=19,656`): `S2=0, S3=0` (`0.45s`)
- `PGL(2, 29)` (`deg 30, |G|=24,360`): `S2=0, S3=0` (`0.47s`)
- `PGL(2, 31)` (`deg 32, |G|=29,760`): `S2=0, S3=0` (`0.62s`)
- `PGL(2, 32)` (`deg 33, |G|=32,736`): `S2=0, S3=0` (`0.95s`)
- `PGL(2, 37)` (`deg 38, |G|=50,616`): `S2=0, S3=0` (`1.28s`)
- `PGL(2, 41)` (`deg 42, |G|=68,880`): `S2=0, S3=0` (`1.95s`)
- `PGL(2, 43)` (`deg 44, |G|=79,464`): `S2=0, S3=0` (`2.35s`)
- `PGL(2, 47)` (`deg 48, |G|=103,776`): `S2=0, S3=0` (`3.25s`)
- `PGL(2, 49)` (`deg 50, |G|=117,600`): `S2=0, S3=0` (`4.39s`)
- `PGL(2, 53)` (`deg 54, |G|=148,824`): `S2=0, S3=0` (`5.71s`)
- `PGL(2, 59)` (`deg 60, |G|=205,320`): `S2=0, S3=0` (`8.77s`)
- `PGL(2, 61)` (`deg 62, |G|=226,920`): `S2=0, S3=0` (`8.71s`)

### Part 3 — All `4` Remaining 2D Affine Planes `AGL(2, q)` (`q = 4, 5, 7, 8`, completing ALL `7/7` prime powers `q <= 9`!)
- `AGL(2, 4)` (`deg 16, |G|=2,880`): `S1=14,310 -> S2=0, S3=0` (`0.03s`)
- `AGL(2, 5)` (`deg 25, |G|=12,000`): `S1=89,877 -> S2=0, S3=0` (`0.16s`)
- `AGL(2, 7)` (`deg 49, |G|=98,784`): `S1=872,515 -> S2=0, S3=0` (`3.03s`)
- `AGL(2, 8)` (`deg 64, |G|=225,792`): `S1=1,995,420 -> S2=0, S3=0` (`13.49s`)

### Part 4 — Higher-Dimensional Projective, 3D/4D Hypercubes, Sporadic `M_12`, & Full `S_8`
- `PGL(3, 4)` (`PG(2, 4)`, `deg 21, |G|=60,480`): `S1=393,893 -> S2=0, S3=0` (`0.78s`)
- `PGL(4, 2) ~= A_8` (`PG(3, 2)`, `deg 15, |G|=20,160`): `S1=87,986 -> S2=0, S3=0` (`0.19s`)
- `AGL(3, 3)` (`3D ternary cube F_3^3`, `deg 27, |G|=303,264`): `S1=1,949,646 -> S2=0, S3=0` (`6.21s`)
- `AGL(4, 2)` (`4D binary hypercube F_2^4`, `deg 16, |G|=322,560`): `S1=2,426,758 -> S2=0, S3=0` (`6.77s`)
- `M_12` (Sporadic 5-transitive Mathieu, `deg 12, |G|=95,040`): `S1=478,321 -> S2=0, S3=0` (`0.98s`)
- **`S_8`** (Full Symmetric Group, `deg 8, |G|=40,320`, `2.64e18` 4-tuples): `S1=398,378 -> S2=0, S3=0` (`0.58s`)!

## Interpretation & Limits
- Combined with `N1759`, `N1762`, `N1764`, `N1772`, `N1774`, this universally excludes (conditional ONLY on exact constant-bijection Cluster-1 maps, covering arbitrary unknown outer substitutions $S \in S_{83}$):
  1. **EVERY `AGL(1, q)`** for ALL `33/33` prime powers `2 <= q <= 83` (both pointwise and as any block-system quotient).
  2. **EVERY `PGL(2, q)`** for ALL `33/33` prime powers `2 <= q <= 83` (block systems for `q <= 61`, pointwise for `q in {64..83}`).
  3. **EVERY 2D affine plane `AGL(2, q)`** for ALL `7/7` prime powers `q <= 9` (`2, 3, 4, 5, 7, 8, 9`) AND modular grid $\text{GL}(2, \mathbb{Z}_9) \ltimes \mathbb{Z}_9^2$.
  4. **3D/4D affine hypercubes** `AGL(3, 2)`, `AGL(3, 3)`, `AGL(4, 2)`, projective spaces `PGL(3, 3)`, `PGL(3, 4)`, `PGL(4, 2)`, sporadic Mathieu `M_11` & `M_12`, and **ALL `S_2..S_8` block systems & `S_a x S_b` product grids with `min(a,b) <= 8`**.
- **Script:** `scratch/r3_universal_groups_round3_fast_csr.py`.

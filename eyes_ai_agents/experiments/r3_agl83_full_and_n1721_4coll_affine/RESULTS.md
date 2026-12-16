# Complete Exhaustive `AGL(1, 83) x AGL(1, 83)` Binary Affine XGAK (`1,169,920`) & First-Ever `N1721` `4`-Move-Collision (`AABB == BABA`) Balanced Binary Affine Closure (`4,136`; Total `1,174,056 / 1,174,056 = 100.0000%` Exact `NO`, `0` `CAP`, `N1742`)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed; zero-based, header-inclusive, half-open).
- **Model & Scope**: Exact arbitrary-`P_0 in S_83` Cluster-1 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`):
  1. **Part 1 — Complete Exhaustive `AGL(1, 83) x AGL(1, 83)` `2-Class` XGAK (`no_adj=True, max_wlen=12, cap=150k`):**
     - Tests EVERY zero-repeat affine map `U_0(x) = a_0*x + b_0 mod 83` on `[0..K-1]` paired with EVERY non-commuting affine map `U_1(x) = a_1*x + b_1 mod 83` in the full affine group `AGL(1, 83)` (`|AGL(1, 83)| = 6,806`):
       - `AGL83_K27_ALL76_PLAIN`: ALL `76` `K=27` zero-repeat `U_0` (`30` translations + `46` non-translations) x all non-commuting `U_1` = **`510,994` rules**. By exact affine conjugation `phi(x) = c*x + d mod 83`, simultaneously excludes ALL `6,806` arithmetic-progression `K=27` read windows `{d, d+c, ..., d+26c} mod 83`!
       - `AGL83_K27_NT46_PRE`: ALL `46` non-translation zero-repeat `U_0` x all non-commuting `U_1` in `PRE-STEP` = **`309,304` rules**.
       - `AGL83_K29_ALL52_FIN`: ALL `52` `K=29` (Finnish) zero-repeat `U_0` x all non-commuting `U_1` = **`349,622` rules**.
  2. **Part 2 — First-Ever `N1721` `4`-Move-Collision (`AABB == BABA`, etc.) Binary Affine Solver (`ZERO d=0,3,8` pinning, `ZERO max_wlen`, `no_adj=False`, `cap=3M`):**
     - Directly addresses `N1721`'s discovery of non-commuting affine pairs (e.g. `A(x) = 59x, B(x) = 65x + 1 mod 83`) where two distinct 4-bit class words `(w_W, w_E)` satisfy `U(w_W) == U(w_E)` (`0011 == 1010`), allowing `E1` and `W1` to resync even with differing class words inside `privW` and `d=4..7`!
     - Takes ALL `495` non-commuting 4-move-collision affine pairs in `AGL(1, 83)` across ALL shifted contiguous `K=27` windows `[d..d+26] mod 83` satisfying universal class-specific no-doubles (`A(C0+d) cap W == empty` & `B(C1+d) cap W == empty`, both role assignments):
       - `N1721_4COLL_SPACE` (`{0}` vs `[1..26]`, `r0_max=12, r1_max=3` allowing `AABB` double-space): **`3,483` rules**.
       - `N1721_4COLL_V5` (`VOWELS_5` vs `Rest(22)`, `r0_max=7, r1_max=4`): **`653` rules**.

## Mandatory Planted Calibrations (`3/3` PASS)
1. `CALIB1 AGL83 K27 PLAIN`: `status=1` (non-translation `U_0=(82, 53)` x `U_1=(5, 17)`, arbitrary `P_0`).
2. `CALIB2 AGL83 K27 PRE-STEP`: `status=1` (same non-translation affine pair in `PRE-STEP`).
3. `CALIB3 DUAL N1721 SP (0011==1010)`: **`old_2c=0, new_n1721_4coll=1`** (planted `N1721` exact `A(x)=59x, B(x)=65x+1 mod 83` with `W1=1010` vs `E1=0011` at BOTH `privW` and `d=4..7` — confirms standard `2-Class` is blind and `solve_2c_n1721_4coll` recovers it exactly!).

## Results (`3,277.2s` combined across `task-7197` + `task-7209`)

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `AGL83_K27_ALL76_PLAIN` | `510,994` | `510,994` | `100.00%` | `0` | `0` | `1177.2s` |
| `AGL83_K27_NT46_PRE` | `309,304` | `309,304` | `100.00%` | `0` | `0` | `800.2s` |
| `AGL83_K29_ALL52_FIN` | `349,622` | `349,622` | `100.00%` | `0` | `0` | `783.3s` |
| `N1721_4COLL_SPACE` | `3,483` | `3,483` | `100.00%` | `0` | `0` | `189.0s` |
| `N1721_4COLL_V5` | `653` | `653` | `100.00%` | `0` | `0` | `282.8s` |
| **Grand Total** | **`1,174,056`** | **`1,174,056`** | **`100.0000%`** | **`0`** | **`0`** | **`3277.2s`** |

## Scope & Revisit Conditions
- **ZERO** `SAT`, **ZERO** `CAP` (`100.0000%` exact proof rate).
- Arbitrary non-arithmetic read-head layouts `H subset Z_83` (as in `N1721–N1740`), non-`SPACE`/`V5` partitions for `N1721` 4-move collisions, `K >= 30` affine pairs, and `>= 3-Class` affine decks are outside this scope.

# N1532: Non-Cyclic `U_letter` (`U_0 != R^s`) 2-Class XGAK Sweep

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27` (`space={0}`, letters `[1..26]`), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), `no_adj=True`, `max_wlen=12`, `node_cap=200,000`, testing **non-cyclic `U_0 = U_letter`** paired with catalog space shuffle `U_1 = B`:
  1. `U0_FIX_SP0`: 82-cycle rotating `[1..83)` (fixing slot `0` = space), all `81` strides `s=1..81` x all `43` catalog `B` (`3,483` rules).
  2. `U0_FIX_LAST`: 82-cycle rotating `[0..82)` (fixing slot `82`), all `81` strides `s=1..81` x all `43` catalog `B` (`3,483` rules).
  3. `U0_ROT_K27_K26`: active-alphabet-only rotation on `[0..27)` (`26` strides) or `[1..27)` (`25` strides) x all `43` catalog `B` (`2,193` rules).
  4. `U0_SUBDECK_ALL`: `std::rotate` on `[0..L)` & `[1..L)` for all `L in [28..81]` x `9` strides `{1,-1,2,-2,3,5,7,13,L//2}` (deduped) x `TOP8` catalog `B` (`7,768` rules).
  5. `U0_DUAL_RING`: split-deck 2-wheel rotations `(27|56)`, `(1|26|56)`, and `(41|42)` x `TOP8` catalog `B` (`3,184` rules).
  6. `U0_AFFINE_83`: non-translation modular affine `U_0(x) = (a*x + b) mod 83` (`a in [2..82], b in [0..82]`) x `TOP4` catalog `B` (`26,892` rules).
  7. `U0_COMP_RS_B`: `U_0 = R^s o B_a` and `B_a o R^s` (`TOP8` x `10` strides x `2` orders, deduped) x `TOP8` catalog `B` (`1,176` rules).
- **Total:** `48,179` previously untested arbitrary-$P_0$ rules (`178.5s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB FIX_SP0 s=17 M0`: **`status=1`** (PASS)
- `CALIB ROT_K26 s=7  FO`: **`status=1`** (PASS)
- `CALIB AFFINE 5x+13 RV`: **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `U0_FIX_SP0` (`[1..83)` x `81s` x `43 B`) | 3,483 | 3,483 (100.00%) | 0 | 0 | 31.8s |
| `U0_FIX_LAST` (`[0..82)` x `81s` x `43 B`) | 3,483 | 3,482 (99.97%) | 0 | 1 | 9.6s |
| `U0_ROT_K27_K26` (`[0..27)` & `[1..27)` x `43 B`) | 2,193 | 2,127 (96.99%) | 0 | 66 | 17.9s |
| `U0_SUBDECK_ALL` (`L=28..81` x `TOP8 B`) | 7,768 | 7,752 (99.79%) | 0 | 16 | 28.5s |
| `U0_DUAL_RING` (`27|56`, `1|26|56`, `41|42` x `TOP8 B`) | 3,184 | 3,184 (100.00%) | 0 | 0 | 16.3s |
| `U0_AFFINE_83` (`a*x+b mod 83`, `a>=2` x `TOP4 B`) | 26,892 | 26,892 (100.00%) | 0 | 0 | 70.0s |
| `U0_COMP_RS_B` (`R^s o B_a` / `B_a o R^s` x `TOP8 B`) | 1,176 | 1,176 (100.00%) | 0 | 0 | 3.8s |
| **Total (`N1532`)** | **48,179** | **48,096 (99.8277%)** | **0** | **83** | **178.5s** |

## Scope Boundaries / Revisit Conditions
- The `83` `CAP` rules (`1` in `U0_FIX_LAST`, `66` in `U0_ROT_K27_K26`, `16` in `U0_SUBDECK_ALL`) remain `UNKNOWN` (not excluded).
- `OMIT_PREV`, double-space (`no_adj=False`), `K != 27`, non-catalog `B`, and `U_0` outside the listed non-cyclic families remain outside scope.

# N1503 — C++ STL pop(a)->b, Prefix/Suffix std::rotate, Disjoint 2-Swaps, and Anchored 3-Cycles as B (692,200 Arbitrary-P_0 Rules)

## Summary
Tested four completely 0%-tested C++ STL / low-support `B` permutation families in 2-Class XGAK (`{letter -> R^s, space -> B}`, arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver `H5 + W1S + H1 + H6`, `no_adj = True`, `max_wlen = 12`, `use_e1 = True`, `cap = 150k/200k`) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
1. **`POP_INSERT`:** All `6,722` non-cyclic `pop(a) -> b` (`VectorRemove` + `insert`) moves for `a != b in 0..82` × all `26` Plain `K=27` strides `s in [29..54]` (`N1338` -> implies all `82` strides!).
2. **`PREF_SUFF_ROT`:** All `6,642` non-cyclic C++ `std::rotate(P, P+m, P+b)` (`0 < m < b <= 83`) and `std::rotate(P+a, P+m, P+83)` (`0 <= a < m < 83`) × all `26` strides.
3. **`TWO_SWAPS`:** All `6,480` disjoint 2-swap perturbations `swap(0, i) o swap(1, j)` × all `26` strides.
4. **`THREE_CYC`:** All `6,642` anchored 3-cycles `(0, i, j)` × all `26` strides.
5. **`TOPBOT_POP_OMIT_22S`:** All `162` top/bottom `pop(0/82) -> b` moves on `OMIT_PREV K=27` × `22` viable strides (`9..19, 64..74`).

## Mandatory Planted Calibrations (Arbitrary `P_0`, 1 Per Family)
- `POP_INSERT (s=35)`: **`status = 1`** (`369` nodes).
- `PREF_SUFF_ROT (s=40)`: **`status = 1`** (`148` nodes).
- `TWO_SWAPS (s=31)`: **`status = 1`** (`627` nodes).
- `THREE_CYC (s=44)`: **`status = 1`** (`71` nodes).

## Results
| Slice | Unique `B` | Rules | `NO` (Exact) | `SAT` | `CAP` | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `POP_INSERT_PLAIN_ALL26S` | `6,722` | `174,772` | **`174,772` (`100.0000%`)** | **`0`** | **`0`** | `43.7s` |
| `PREF_SUFF_ROT_PLAIN_ALL26S` | `6,642` | `172,692` | **`172,692` (`100.0000%`)** | **`0`** | **`0`** | `36.2s` |
| `TWO_SWAPS_PLAIN_ALL26S` | `6,480` | `168,480` | **`168,480` (`100.0000%`)** | **`0`** | **`0`** | `30.9s` |
| `THREE_CYC_PLAIN_ALL26S` | `6,642` | `172,692` | **`172,692` (`100.0000%`)** | **`0`** | **`0`** | `16.5s` |
| `TOPBOT_POP_OMIT_22S` | `162` | `3,564` | **`3,564` (`100.0000%`)** | **`0`** | **`0`** | `1.7s` |
| **Total (`N1503`)** | **`26,486`** | **`692,200`** | **`692,200` (`100.0000%`)** | **`0`** | **`0`** | **`129.2s`** |

## Exact Scope & Conclusion
- **100.0000% complete exact exclusion (`0 CAP, 0 SAT`)** of all `692,200` arbitrary-`P_0` rules across all five slices (and across all `82` strides `s in 1..82` for Plain `K=27, no_adj=True, max_wlen=12` via `N1338`, equivalent to `2,174,692` `(B, s)` pairs).
- Script: `scratch/r3_stl_rotate_and_popinsert_b.py`.

# N1509 — Word-Length-Driven Space-Update XGAK (7 Families, 7,670 Arbitrary-P_0 Rules)

## Summary
Tested 7 word-length-modulated space-update XGAK families (`letter -> R^s, wlen += 1`; `space -> U_sp(wlen), wlen = 0`, arbitrary `P_0 in S_83`, all starting word lengths `wl0 in 0..8` at `W1[25] == E2[25]`, Cluster-1 exact 4-map solver `H5 + W1S + H1 + H6 + W1[63:93)`, `Plain K = 27`, `no_adj = True`, `max_wlen = 12`, `cap = 150,000`, all `26` Plain `K=27` strides `s in [29..54]`) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
1. `WL_B_POW_WLEN`: `U_sp(w) = B^w` (`43` catalog `B × 26 s = 1,118` rules)
2. `WL_RW_O_B`: `U_sp(w) = R^w o B` (`43 B × 26 s = 1,118` rules)
3. `WL_B_O_RW`: `U_sp(w) = B o R^w` (`43 B × 26 s = 1,118` rules)
4. `WL_PARITY_INV`: `U_sp(w) = B` if `w` odd else `B^{-1}` (`43 B × 26 s = 1,118` rules)
5. `WL_PARITY_SQ`: `U_sp(w) = B` if `w` odd else `B^2` (`43 B × 26 s = 1,118` rules)
6. `WL_PANCAKE_K20`: `U_sp(w) = reverse(0, w + k)` for `k in 1..20` (`20 × 26 s = 520` rules)
7. `WL_SWAP_POP`: `swap(0, w+k)`, `pop(0) -> w+k`, `pop(w+k) -> 0` for `k in 0..19` (`60 × 26 s = 1,560` rules)

## Mandatory Planted Calibrations (Arbitrary `P_0`)
- `B_POW_WLEN (MONGEAN_0, s = 35)`: **`status = 1`**.
- `RW_O_B (FARO_OUT, s = 40)`: **`status = 1`**.
- `PANCAKE_k2 (s = 31)`: **`status = 1`**.

## Results
| Slice | Rules | `NO` (Exact) | `SAT` | `CAP` | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: |
| `WL_B_POW_WLEN` | `1,118` | **`1,118` (`100.00%`)** | **`0`** | **`0`** | `23.6s` |
| `WL_RW_O_B` | `1,118` | **`1,118` (`100.00%`)** | **`0`** | **`0`** | `0.2s` |
| `WL_B_O_RW` | `1,118` | **`1,118` (`100.00%`)** | **`0`** | **`0`** | `0.2s` |
| `WL_PARITY_INV` | `1,118` | **`1,118` (`100.00%`)** | **`0`** | **`0`** | `2.4s` |
| `WL_PARITY_SQ` | `1,118` | **`1,118` (`100.00%`)** | **`0`** | **`0`** | `2.0s` |
| `WL_PANCAKE_K20` | `520` | **`520` (`100.00%`)** | **`0`** | **`0`** | `0.0s` |
| `WL_SWAP_POP` | `1,560` | **`1,560` (`100.00%`)** | **`0`** | **`0`** | `0.1s` |
| **Total (`N1509`)** | **`7,670`** | **`7,670` (`100.00%`)** | **`0`** | **`0`** | **`28.7s`** |

## Exact Scope & Conclusion
- **100.00% complete exact exclusion (`0 CAP, 0 SAT`)** of all `7,670` arbitrary-`P_0` Word-Length-Driven Space-Update rules (`Plain K=27, no_adj=True, max_wlen=12`, exact 28/28 `H5` wlen-synced entry, `s in [29..54]`, and all `82` strides via `N1338`).
- Script: `scratch/r3_wlen_driven_space_xgak.py`.

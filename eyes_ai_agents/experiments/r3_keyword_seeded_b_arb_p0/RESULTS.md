# N1501 — Arbitrary-P_0 Keyword-Seeded B Sweep (28,476 Unique Noita/Finnish/Hermetic/Alchemy PRNG B × All 26 Viable Strides = 740,376 Rules)

## Summary
Tested 2-Class XGAK (`{letter -> R^s, space -> B}`) with **completely arbitrary `P_0 in S_83`** (NOT seeded!) where the space shuffle `B` is generated from `1,356` case-expanded Noita / Finnish / Kalevala / Hermetic / Alchemy / Petri Purho / common-English keywords & phrases via:
- `Python 3 random.Random(word).shuffle(range(83))`
- `PM_FLR` (forward & backward), `MSVC(h^12)`, `C++11 std::mt19937`, and `Python random.Random(h)` seeded by `djb2(word)`, `fnv1a_32(word)`, `crc32(word)`, and `sdbm(word)` (`28,476` unique non-cyclic `B` permutations).
Tested across **ALL `26` mathematically possible Plain `K=27` strides `s in [29..54]`** (`N1338` exact bound -> implies all `82` strides!), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6`, `no_adj = True`, `max_wlen = 12`, `use_e1 = True`, `cap = 150,000`), on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).

## Mandatory Planted Calibrations (Arbitrary `P_0` + Keyword-Seeded `B`)
- `PY_NOITA` (`Python random.Random("noita").shuffle`, `s = 37`): **`status = 1`** (`527` nodes).
- `PM_FNV_SAMPO` (`PM_FLR(fnv1a("sampo"))`, `s = 42`): **`status = 1`** (`72` nodes).

## Results
| Chunk (`B` Index) | Rules (`× 26 strides`) | `NO` (Exact) | `SAT` | `CAP` | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: |
| `0..4,000` | `104,000` | `104,000` | `0` | `0` | `65.0s` |
| `4,000..8,000` | `104,000` | `104,000` | `0` | `0` | `44.3s` |
| `8,000..12,000` | `104,000` | `104,000` | `0` | `0` | `43.9s` |
| `12,000..16,000` | `104,000` | `104,000` | `0` | `0` | `43.9s` |
| `16,000..20,000` | `104,000` | `104,000` | `0` | `0` | `44.8s` |
| `20,000..24,000` | `104,000` | `104,000` | `0` | `0` | `45.7s` |
| `24,000..28,000` | `104,000` | `104,000` | `0` | `0` | `46.0s` |
| `28,000..28,476` | `12,376` | `12,376` | `0` | `0` | `5.7s` |
| **Total (`N1501`)** | **`740,376`** | **`740,376` (`100.0000%`)** | **`0`** | **`0`** | **`339.4s`** |

## Exact Scope & Conclusion
- **100.0000% complete exact exclusion (`0 CAP, 0 SAT`)** of all `740,376` arbitrary-`P_0` keyword-seeded `B` rules for `Plain K=27, no_adj=True, max_wlen=12` across `s in [29..54]` (and across all `82` strides `s in 1..82` via `N1338`, equivalent to `2,335,032` `(B, s)` pairs).
- Script: `scratch/r3_keyword_seeded_b_arb_p0.py`.

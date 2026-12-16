# N1337 — Petri-Idiomatic `B` Permutation Families: `SWAP_CUT`, `XOR64`, `OVERHAND`, and Small-Seed `PETRI_PRNG` (`1,732,912` Arbitrary-Deck Rules)

## Motivation
Tests four 0%-tested, Petri-Purho-idiomatic `B` permutation families derived from [RS02_creator_code_poro.md](../../docs/RS02_creator_code_poro.md) and [RS02_creator_code_other.md](../../docs/RS02_creator_code_other.md) across arbitrary initial decks `P_0 in S_83`:
1. **`SWAP_CUT` (`6,724` perms):** `R^c o swap(0, j)` (`c in 1..82, j in 1..82`) — Petri `D3` swap-with-end + cut & `E1` MemoBinTester single-swap perturbation.
2. **`XOR64` (`1,260` perms):** `i -> off + ((i - off) ^ mask)` on `[off, off+64)` (`mask in 1..63, off in 0..19`) — Petri `F6`/`E4` power-of-two bitmask bijections.
3. **`OVERHAND` (`81` perms):** `k`-card packet Overhand shuffles (`k=2..41`, preserving & reversing packets + inverses) — Petri `D9` block deals.
4. **`PETRI_PRNG` (`10,020` perms):** `PM_FLR_BWD`, `PM_RND_BWD`, `MSVC_BWD` (literal `seed ^ 12`), and `GLIBC_BWD` shuffles for Petri's human-typed small seeds `1..2,500` + `{4141, 52149, 123456, 1234567, 23456789}` (`RS02` P4/F17).

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Solver:** `solve_single_rule` (`c1_omit_wide_numba.py`, `K=27`, `no_adj=True`, `max_wlen=12`, `cap=150,000`) + strict 4-map + `W1[63:93)` replay verification (`verify_strict_omit`) on any loose hit.
- **Mandatory Planted Arbitrary-Deck Calibration:** `PM_RND_s1234`, Plain `K=27`, `s=14` -> **`status=1`**.

## Real-Corpus Results (`1,732,912` arbitrary-deck rules, `1,413.02s`, 24-thread Numba)
| Family | Mode | Rules | `NO` | Loose Hits | `STRICT_SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `OVERHAND` (`81` B × `82` s) | Plain `K=27` | `6,642` | `6,642` | `0` | `0` | `0` | `21.19s` |
| `XOR64` (`1,260` B × `82` s) | Plain `K=27` | `103,320` | `103,278` | `0` | `0` | `42` | `56.05s` |
| `SWAP_CUT` (`6,724` B × `82` s) | Plain `K=27` | `551,368` | `551,332` | `0` | `0` | `36` | `109.63s` |
| `PETRI_PRNG` (`10,020` B × `82` s) | Plain `K=27` | `821,640` | `821,640` | `0` | `0` | `0` | `350.89s` |
| `OVERHAND` (`81` B × `22` s) | `OMIT K=27` | `1,782` | `1,782` | `0` | `0` | `0` | `1.11s` |
| `XOR64` (`1,260` B × `22` s) | `OMIT K=27` | `27,720` | `27,720` | `0` | `0` | `0` | `38.16s` |
| `PETRI_PRNG` (`10,020` B × `22` s) | `OMIT K=27` | `220,440` | `220,440` | `0` | `0` | `0` | `835.99s` |
| **Total** | | **`1,732,912`** | **`1,732,834` (`99.9955%`)** | **`0`** | **`0`** | **`78`** | **`1,413.02s`** |

## Scope Boundary
Excludes all `1,732,834` proven-`NO` arbitrary-deck (`P_0 in S_83`) `SWAP_CUT`, `XOR64`, `OVERHAND`, and small-seed `PETRI_PRNG` `B` rules under `K=27`, `no_adj=True`, `max_wlen=12`, and Cluster-1 `H5`/`W1S`/`H1`/`H6`/`E1` alignment. Does not exclude the `78` `CAP` rules, `K > 27`, PRNG seeds outside `1..2,500`, or arbitrary non-catalog `B in S_83`.
